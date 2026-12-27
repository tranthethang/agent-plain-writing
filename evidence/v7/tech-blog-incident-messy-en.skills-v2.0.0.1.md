# We stopped duplicate reminder emails by recording each send first

For 6 days, some of our appointment reminders went out twice: 1,870 out of 41,200. We found out because a patient replied to one and asked why they got two. Nothing on our side counted duplicates.

We send these emails for clinics. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

## Two wrong guesses

I blamed the scheduler first. We had started a second scheduler instance the week before, so I thought both were queueing the same reminders. I took 50 reminders that had gone out twice and looked them up. Each had one message in the queue, so I was wrong, and I'd spent about 2 hours on it.

Then I blamed the email provider. Their status page showed slow sending that week, and maybe they had retried on their side. But their log had two separate requests from us with different request ids. We did call them twice.

## One job in two workers

These log lines finally showed what was going on:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Our queue hides a message for 30 seconds after a worker takes it. If the worker hasn't deleted the message by then, the queue gives it to another worker.

A send normally takes 2 seconds, but that week it went up to 48. Above, worker 4 picked up the job 30 seconds after worker 2 started sending it. Both sends succeeded.

## A longer timeout wasn't enough

We first raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so a sent message was still in the queue. We kept the 120 anyway.

## Write the row, then send

The fix that stayed is a unique key on `reminder_id`. Before calling the provider, the worker writes a row:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A second worker can get the same message, whether after a timeout or a restart, and it still finds the row. We had 0 duplicates in the 14 days after adding the key.

## What the fix costs

If a worker dies after writing the row and before sending, that reminder never goes out. This happened to 3 reminders in those 14 days. We now have a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand. The extra write also adds about 4 ms per email.

We still don't know whether the provider accepts an idempotency key. We asked their support and have no answer yet. We also haven't counted how many patients complained.

<!-- report -->
I left out marketing's line ("our platform empowers 300 clinics to deliver a world-class patient experience") because it reads as ad copy in a debugging post. If it has to go in, a plain version is "We send these emails for 300 clinics." The checker's only error was the word "really", which I removed; I couldn't re-run it after that edit.
