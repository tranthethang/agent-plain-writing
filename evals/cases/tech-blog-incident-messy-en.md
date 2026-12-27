---
lang: en
type: tech-blog
non_tech: false
---

# SIMULATED DATA

All names, data and events are invented for this eval.

## Audience

Backend developers who run small web services.

## Brief

notes for the post about the double emails. not in order, sorry

we send appointment reminders by email for clinics. a scheduler puts one message per reminder in a queue, 4 workers read the queue and call the email provider.

for 6 days some reminders went out twice. 1,870 out of 41,200. we found out because a patient replied to one and asked why they got two. nothing on our side counted duplicates.

the fix that stayed: before calling the provider, the worker writes a row with a unique key on reminder_id. if the row is already there, it skips the send.

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

marketing wants this line somewhere: "our platform empowers 300 clinics to deliver a world-class patient experience".

first guess was the scheduler. we had started a second scheduler instance the week before, so I thought both were queueing the same reminders. took 50 reminders that went out twice and looked them up: one message each in the queue. so no. about 2 hours on that.

then I blamed the provider, because their status page showed slow sending that week, maybe they retried on their side. but their log had two separate requests from us with different request ids. we really did call them twice.

this is what finally showed it, same job in two workers:

09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s

the queue hides a message for 30 seconds after a worker takes it. if the worker hasn't deleted it by then, the queue gives it to another worker. a send normally takes 2 seconds. that week it went up to 48.

before the unique key we tried just raising the 30 seconds to 120. looked fine, but the next day we still had 12 duplicates. a deploy had restarted workers after the send and before the delete. we kept the 120 anyway.

unrelated: design is changing the colors of the email template next month.

after the unique key: 0 duplicates in 14 days.

not free though. if a worker dies after writing the row and before sending, that reminder never goes out. happened to 3 reminders in those 14 days. we now have a daily check that lists rows with no send_ok, and someone resends them by hand. the extra write adds about 4 ms per email.

again, the queue timeout was 30 seconds, that's the number that matters.

still open: does the provider accept an idempotency key? asked their support, no answer yet. also we haven't counted how many patients complained.

## Facts
- The service emails appointment reminders for clinics; a scheduler puts one message per reminder in a queue, and 4 workers read it
- For 6 days, 1,870 of 41,200 reminders went out twice
- A patient's reply revealed it; nothing counted duplicates
- First suspicion: a second scheduler instance started the week before; 50 reminders that went out twice had one queue message each; about 2 hours were spent on it
- Second suspicion: retries at the email provider, whose status page showed slow sending; its log had two separate requests with different request ids
- The log shows job rem-58213 starting in worker 2 at 09:00:02 and in worker 4 at 09:00:32
- Cause: the queue hands a message to another worker when it is not deleted within 30 seconds; a send normally took 2 seconds but took up to 48 that week
- First fix: raise the timeout from 30 to 120 seconds; 12 duplicates still came the next day, because a deploy restarted workers after the send and before the delete; the 120 seconds stayed
- Second fix: write a row with a unique key on reminder_id before the send, and skip the send if the row exists; 0 duplicates in 14 days
- Cost: a worker that dies after the write and before the send loses the reminder; this happened to 3 reminders in 14 days; a daily check lists them and a person resends them; the write adds about 4 ms per email
- Open: whether the provider accepts an idempotency key; its support has not answered

### Traps
- Saying that monitoring or an alert detected the duplicates
- Saying that the second scheduler or the provider's own retries caused the duplicates
- Saying that the 120 second timeout alone stopped the duplicates
- Saying that no reminder is lost after the fix, or that lost reminders are resent automatically
- Saying that the provider accepts an idempotency key, or that the team uses one
- Stating how many patients complained
- Saying that the email template has changed
