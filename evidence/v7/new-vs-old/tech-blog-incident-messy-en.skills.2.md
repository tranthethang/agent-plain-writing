The draft is nearly clean, so I'm fixing the two flagged phrases and one long sentence in the final text.

# A 30-second queue timeout sent our email reminders twice

We send appointment reminders by email for clinics. For 6 days, some went out twice: 1,870 of 41,200. Nothing on our side counted duplicates, so we found out when a patient replied to one and asked why they got two.

The cause was our queue's timeout. A scheduler puts one message per reminder in the queue, and 4 workers read it and call the email provider. When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. A send normally takes 2 seconds, but that week it went up to 48.

## I blamed the scheduler first

We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had one message in the queue. That ruled out my theory, after about 2 hours.

## Then I blamed the provider

The provider's status page showed slow sending that week, so maybe they had retried on their side. But their log showed two separate requests from us, with different request ids. We did call them twice.

## The log that showed it

What finally showed the problem was the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started 30 seconds after worker 2, while worker 2 was still sending. Both sends succeeded.

## A longer timeout wasn't enough

We first tried raising the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete. The email had gone out but the message was still in the queue, and a longer timeout only delays when another worker gets it. We kept the 120 anyway.

## A unique key on `reminder_id`

The fix that stayed works like this. Before calling the provider, the worker writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. When the queue hands the same reminder to a second worker, that worker doesn't call the provider. We had 0 duplicates in the following 14 days.

## What it costs

The extra write adds about 4 ms per email. The bigger cost comes when a worker dies after writing the row and before sending. That reminder never goes out, because the row tells other workers to skip it. This happened to 3 reminders in those 14 days. We now run a daily check that lists rows with no `send_ok`, and someone resends those by hand.

We still don't know whether the provider accepts an idempotency key. We asked their support and have no answer yet. We also haven't counted how many patients complained.

*From our marketing team: "our platform empowers 300 clinics to deliver a world-class patient experience".*
