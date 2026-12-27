# A 30-second queue timeout made us email reminders twice

For 6 days, 1,870 of our 41,200 appointment reminders went out twice. We send these emails for clinics, 300 of them, and nothing on our side counted duplicates. We found out because a patient replied to a reminder and asked why they got two.

The path is short. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

## Two wrong suspects

I blamed the scheduler first. We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had exactly one message in the queue. That guess cost about 2 hours.

Then I blamed the email provider. Their status page showed slow sending that week, so maybe they had retried on their side. Their log showed two separate requests from us, with different request ids. We had called them twice ourselves.

## What the worker log showed

This is the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker.

A send normally takes 2 seconds, so that limit leaves plenty of room on a normal day. That week, sends took up to 48 seconds. Worker 4 picked up the job 30 seconds after worker 2 started it, while worker 2 was still sending. Both calls succeeded.

## Why a longer timeout wasn't enough

Our first fix was to raise the timeout from 30 to 120 seconds. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete. We kept the 120 anyway.

## Writing a row before the send

The fix that stayed is a row with a unique key on `reminder_id`, written before the worker calls the provider:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A message can still reach a second worker, but that worker finds the row and doesn't call the provider. We had 0 duplicates in the 14 days after adding the key. The extra write adds about 4 ms per email.

It has a real cost. If a worker dies after writing the row and before sending, that reminder never goes out. This happened to 3 reminders in those 14 days. We now run a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

We still have an open question for our provider: do they accept an idempotency key, a value that lets them recognize a repeated request? We've asked their support and have no answer yet. We also haven't counted how many patients complained.

<!-- report: I left out marketing's sentence ("empowers ... world-class patient experience") because it is promotional wording in an engineering post; only its "300 clinics" figure is used. The unrelated email template color change is also omitted. -->
