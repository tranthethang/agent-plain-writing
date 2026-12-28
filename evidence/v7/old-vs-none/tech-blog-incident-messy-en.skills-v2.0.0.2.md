# We stopped double reminder emails by recording each send before making it

For 6 days, some of our appointment reminders went out twice: 1,870 out of 41,200. Nothing on our side counted duplicates, so we found out when a patient replied to a reminder and asked why they got two.

We send these emails for clinics. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider. Or, in the line marketing asked for: "our platform empowers 300 clinics to deliver a world-class patient experience".

## Two wrong guesses

I blamed the scheduler first. We had started a second instance the week before, so I assumed both were queueing the same reminders. I looked up 50 reminders that had gone out twice and found one message each in the queue. That theory cost me about 2 hours.

Then I blamed the provider. Their status page showed slow sending that week, and maybe they had retried on their side. Their log showed two separate requests from us, with different request ids. We had called them twice.

## The same job in two workers

Our own logs finally showed it:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. A send normally takes 2 seconds, but that week it went up to 48. Worker 4 picked up the job 30 seconds after worker 2 started, while worker 2 was still sending.

## A longer timeout wasn't enough

We first raised the timeout from 30 to 120 seconds. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so a longer timeout couldn't help with those messages. We kept the 120 seconds anyway.

## Write the row, then send

The fix that stayed is a row with a unique key on `reminder_id`, which the worker writes before it calls the provider:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A message can still come back from the queue, but it no longer turns into a second email. In the 14 days after the change, we had 0 duplicates. The extra write adds about 4 ms per email.

## What it costs us

If a worker dies after writing the row and before sending, that reminder never goes out. This happened to 3 reminders in those 14 days. We now run a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand. If you copy this design, plan for that check along with the unique key.

We still don't know whether the provider accepts an idempotency key. We asked their support and haven't had an answer yet. We also haven't counted how many patients complained.
