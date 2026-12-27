# A 30-second queue timeout made us email some reminders twice

For 6 days, 1,870 of our 41,200 appointment reminders went out twice. Sends to our email provider had slowed down past the 30 seconds our queue waits before it hands a message to another worker. We learned about it when a patient replied to a reminder and asked why they got two. Nothing on our side counted duplicates.

We send these reminders for clinics. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

## The scheduler was my first suspect

We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had only one message in the queue. That ruled out my theory, after about 2 hours.

Then I blamed the provider. Their status page showed slow sending that week, so maybe they had retried on their side. But their log had two separate requests from us, with different request ids. We had called them twice.

## Two workers, one job

These log lines showed what happened:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. Worker 4 started the same job 30 seconds after worker 2, while worker 2 was still sending. Both sends succeeded.

A send normally takes 2 seconds. That week it went up to 48.

## A longer timeout wasn't enough

Our first change was to raise the timeout from 30 to 120 seconds. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so those messages were never removed from the queue. A longer timeout can't cover that gap. We kept the 120 seconds anyway.

## Writing a row before the send

The fix that stayed works like this. Before calling the provider, the worker writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A message can still reach a second worker, but that worker finds the row and doesn't call the provider. In the 14 days after this change, we had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is a lost reminder. If a worker dies after writing the row and before sending, the row blocks any later attempt, and that reminder never goes out. This happened to 3 reminders in those 14 days. We now have a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

## Still open

We don't know yet whether the provider accepts an idempotency key (an id sent with a request so the receiver can drop repeats). I asked their support and haven't had an answer. We also haven't counted how many patients complained.

<!-- report -->
I left out the marketing line about "300 clinics" because it reads as ad copy in a post for developers. If it has to go in, I suggest a separate blurb outside the post. I also left out the email template color change, which is unrelated.
