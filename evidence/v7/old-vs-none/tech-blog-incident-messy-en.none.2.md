# Why some of our appointment reminders went out twice

We send appointment reminders by email for clinics. For 6 days, some of them went out twice: 1,870 out of 41,200. The cause was a 30-second queue timeout combined with sends that had become slow.

We found out because a patient replied to a reminder and asked why they got two. Nothing on our side counted duplicates.

## The setup

A scheduler puts one message per reminder in a queue. 4 workers read the queue and call the email provider.

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted the message by then, the queue gives it to another worker.

## Two wrong guesses

**The scheduler.** We had started a second scheduler instance the week before, so my first guess was that both were queueing the same reminders. I took 50 reminders that had gone out twice and looked them up. Each had one message in the queue. That ruled out double queueing, after about 2 hours.

**The provider.** Their status page showed slow sending that week, so I thought they might have retried on their side. But their log had two separate requests from us, with different request IDs. We really did call them twice.

## The log that showed it

This is the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started the job exactly 30 seconds after worker 2 did, while worker 2 was still sending. Worker 2 needed 39 seconds, so the message became visible again and the queue handed it out a second time. Both sends succeeded.

A send normally takes 2 seconds. That week it went up to 48, well past the 30-second timeout.

## First fix: a longer timeout

We raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so messages for emails already sent were never removed from the queue.

A longer timeout gives slow sends more room, but it can't cover a worker that stops between sending and deleting. We kept the 120 seconds anyway.

## The fix that stayed: record before sending

Before calling the provider, the worker now writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A redelivered message can no longer trigger a second email, whether it came back because of a slow send or a restart.

In the 14 days since, we have had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is that a reminder can now be lost. If a worker dies after writing the row and before sending, the row says the reminder is taken, and it never goes out. That happened to 3 reminders in those 14 days.

We now run a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

## If you run a queue like this

- Compare your queue's timeout with how long your slowest jobs take, not only the typical ones.
- Assume a message can be delivered more than once, and decide what stops the second side effect.
- Decide which failure you can handle. Recording before sending stopped our duplicates, but it meant we had to find and resend missed reminders.
- Count duplicates yourself, so that a patient isn't the one who tells you.

## Still open

- Does the provider accept an idempotency key? We asked their support and have no answer yet.
- We haven't counted how many patients complained.

---

*Our platform empowers 300 clinics to deliver a world-class patient experience.*
