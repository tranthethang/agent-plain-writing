# Our 30-second queue timeout sent clinic reminders twice

We send appointment reminders by email for clinics, 300 of them on our platform. For 6 days, 1,870 of 41,200 reminders went out twice. Our queue gave a job to a second worker while the first one was still waiting on a slow send. We had nothing that counted duplicates, so we found out when a patient replied to a reminder and asked why they got two.

## The scheduler and the provider

A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

I blamed the scheduler first. We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had only one message in the queue. That guess cost about 2 hours.

Next I suspected the provider. Their status page showed slow sending that week, and maybe they had retried on their side. But their log had two separate requests from us, with different request ids. So we did call them twice.

## One job in two workers

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. A send normally takes 2 seconds, but that week it went up to 48.

These log lines finally showed it:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started the job 30 seconds after worker 2 did. Worker 2 needed 39 seconds, so the message became visible again before it finished, and both sends succeeded.

## Why a longer timeout wasn't enough

Our first fix was to raise the timeout from 30 to 120 seconds. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete. Those messages stayed in the queue even though the email had already gone out. We kept the 120 seconds anyway.

## A unique key before the send

The fix that stayed happens before the worker calls the provider. It writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A second worker can still receive the same message, whether from a timeout or a restart, but it finds the row and doesn't call the provider. We had 0 duplicates in the next 14 days.

## What it costs and what is still open

The extra write adds about 4 ms per email. The bigger cost is that a worker can die after writing the row and before sending. The row then blocks any later attempt, and that reminder never goes out on its own. This happened to 3 reminders in those 14 days. A daily check now lists rows with no `send_ok`, and someone resends those reminders by hand.

We've asked the provider's support whether they accept an idempotency key (an ID sent with a request so that a repeat isn't processed twice). They haven't answered yet. We also haven't counted how many patients complained.

<!-- report -->
I left out marketing's exact sentence ("empowers... world-class") because it reads as ad copy in an incident story; only the 300 clinics figure is in the opening, so check that it applies to this reminder service. I also left out the unrelated template color change.
