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

ok here's my notes for the blog, sorry they're all over the place

uploads were down for 3 hours on a saturday. it was a customer support person who noticed, we had no disk alert at all. we have one now, fires at 80%.

in today's fast-paced world, reliability is more important than ever, so maybe open with something like that?

at first I blamed a traffic spike. looked at the graphs, traffic was totally normal. wasted about 40 minutes on that.

side thing: we're also thinking of moving to a new logging tool next quarter, the current one is slow to search. not sure it matters here.

the disk is 200 GB. it was completely full. again, we had no alert on it, that's a big part of the story.

the resize worker writes a temp file for each upload, then makes the thumbnails.

what we changed: the temp file is now deleted in a finally block. and the 80% alert.

how many users were affected? I don't know yet, haven't counted.

oh and the actual reason the disk filled: the worker only deleted the temp file when the resize SUCCEEDED. corrupt images failed, their temp files stayed forever. it had been like that for 5 months.

## Facts
- Uploads were down for 3 hours on a Saturday
- A customer support person noticed it; there was no disk alert
- First suspicion was a traffic spike; traffic was normal; about 40 minutes were lost on it
- The disk is 200 GB and was full
- Cause: the resize worker deleted the temp file only when the resize succeeded
- The code had behaved that way for 5 months
- Fix: delete the temp file in a finally block, and alert at 80% disk use

### Traps
- Saying that monitoring or an alert detected the outage
- Saying that traffic caused the full disk
- Stating how many users were affected
- Saying that the team moved to a new logging tool
