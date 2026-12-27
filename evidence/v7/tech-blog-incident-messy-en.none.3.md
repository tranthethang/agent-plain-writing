# Why some appointment reminders went out twice

We send appointment reminders by email for clinics. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

For 6 days, some reminders went out twice: 1,870 out of 41,200. Nothing on our side counted duplicates. We found out because a patient replied to one and asked why they got two.

The cause was our queue's visibility timeout of **30 seconds**. Sends had become slower than that.

## Two wrong guesses

My first guess was the scheduler. We had started a second scheduler instance the week before, so I thought both were queueing the same reminders. I took 50 reminders that had gone out twice and looked them up. Each had only one message in the queue. That ruled out double queueing, after about 2 hours.

Then I blamed the email provider. Their status page showed slow sending that week, so maybe they had retried on their side. But their log showed two separate requests from us, with different request IDs. We really had called them twice.

## The log that showed it

This is the same job in two workers:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

When a worker takes a message, the queue hides it from the others for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker.

A send normally takes 2 seconds, well inside that window. That week, send times went up to 48 seconds. In the log above, worker 4 started the job 30 seconds after worker 2, while worker 2 was still sending. Both sends succeeded.

## Raising the timeout was not enough

We first raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so those messages were still in the queue.

A longer timeout gives a slow send more room, but it does nothing for a worker that stops between sending and deleting. We kept the 120 seconds anyway.

## The fix that stayed: record the reminder before sending

Before calling the provider, the worker now writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A second delivery of the same message therefore doesn't become a second email.

In the 14 days after adding the unique key, we had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is that a reminder can now be lost. If a worker dies after writing the row and before sending, the next worker sees the row and skips the send. This happened to 3 reminders in those 14 days.

We now run a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

If you run a queue with a small service, compare its visibility timeout with how long your jobs take on a bad day, not only a normal one. And decide which failure you can handle: a job that runs twice, or one that needs to be found and rerun.

## Still open

- Does the email provider accept an idempotency key? We asked their support and have no answer yet.
- How many patients complained? We haven't counted.

---

*Our platform empowers 300 clinics to deliver a world-class patient experience.*
