# Why some of our appointment reminders went out twice

We send appointment reminders by email for clinics. For 6 days, some of those reminders went out twice: 1,870 out of 41,200. The cause was a 30-second queue timeout combined with sends that had become slower than that.

Nothing on our side counted duplicates. We found out because a patient replied to a reminder and asked why they got two.

## The setup

A scheduler puts one message per reminder in a queue. 4 workers read the queue and call the email provider.

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker.

## Two wrong guesses

**The scheduler.** We had started a second scheduler instance the week before, so our first guess was that both were queueing the same reminders. We took 50 reminders that had gone out twice and looked them up. Each had one message in the queue. Ruling this out took about 2 hours.

**The email provider.** Their status page showed slow sending that week, so maybe they had retried on their side. But their log showed two separate requests from us, with different request IDs. We really did call them twice.

## What showed the cause

This log has the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started the job exactly 30 seconds after worker 2 did, while worker 2 was still sending. The message had become visible again, so the queue handed it out a second time. Both sends succeeded.

A send normally takes 2 seconds. That week, it went up to 48.

## First attempt: a longer timeout

We raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so those messages were still in the queue to be picked up again.

A longer timeout gives slow sends more room, but it can't help when a worker stops between sending and deleting. We kept the 120 seconds anyway.

## The fix that stayed: record the send first

Before calling the provider, the worker now writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the insert does nothing and the worker skips the send. This covers both a message that reappears during a slow send and one that survives a worker restart.

In the 14 days after adding the unique key, we had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is that a reminder can now be lost. If a worker dies after writing the row and before sending, any later attempt sees the row and skips the send. That happened to 3 reminders in those 14 days.

We now have a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

## If you run a queue like this

- Compare your queue's timeout with how long the job takes on a bad day, not only on a normal one.
- Assume a message can be delivered more than once, including when a worker restarts before deleting it.
- If you record the send before making it, plan how you'll find the records where the send never happened.
- Count duplicates yourself, so that a recipient isn't the one who tells you.

## Still open

- Does the provider accept an idempotency key? We've asked their support and don't have an answer yet.
- How many patients complained? We haven't counted.

---

*Our platform empowers 300 clinics to deliver a world-class patient experience.*
