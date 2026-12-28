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

report job notes. dumping everything here

result first I guess: the nightly sales report used to take 5 hours 40 minutes, now 38 minutes. it builds one report per store, 1,200 stores, last 30 days of orders each.

why we cared: it starts at 01:00, so it ended at 06:40, and store managers open the report at 06:00.

maybe start with "data is the new oil"? someone in sales suggested it.

attempt with a bigger database machine, 8 cores to 16. the slow job was almost all database calls so it seemed obvious. took 5 hours 25 minutes. then I looked at the CPU graph, it had never gone over 20%, even before. went back to 8.

what the final code does: loads the items for 1,000 orders in one query.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

another attempt, 8 stores at the same time, because the stores don't depend on each other. 3 hours 10 minutes, better! but the order API uses the same database and its p95 went from 120 ms to 900 ms that night. turned it off after one night.

then I finally counted queries for one store:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

one query per order to get its items. each query was fast. the waiting was the network round trip, about 3 ms each, thousands of times.

same store after:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

first version of the fix loaded all orders of a store at once. the job was killed on the biggest store, 61,000 orders, the memory limit was 512 MB. that's why it's 1,000 at a time now.

memory is still higher than before: the peak was 210 MB, now 780 MB. we raised the limit to 1 GB.

btw we may switch the dashboard to another chart library, nothing decided.

did I say it ended at 06:40? yes, 40 minutes after managers start looking.

what I can't explain yet: the biggest store alone takes 4 of the 38 minutes. haven't profiled it. no idea either how much money this saves, didn't check the bill.

## Facts
- A nightly job builds one sales report per store for 1,200 stores, from the last 30 days of orders
- It took 5 hours 40 minutes and now takes 38 minutes
- It starts at 01:00 and ended at 06:40; store managers open the report at 06:00
- Attempt: a database machine with 16 cores instead of 8, because the job was almost all database calls; 5 hours 25 minutes; the CPU had never gone over 20%; the team went back to 8
- Attempt: 8 stores at the same time, because the stores are independent; 3 hours 10 minutes; the p95 of the order API on the same database rose from 120 ms to 900 ms; turned off after one night
- Cause: one query per order to load its items; for store 417, 4298 orders took 4301 queries, 3.1s in the database and 16.8s in total; each round trip took about 3 ms
- Fix: load the items for 1,000 orders in one query; store 417 then took 8 queries, 1.2s in the database and 1.9s in total
- The first version of the fix loaded all orders of a store at once and was killed at the 512 MB memory limit on the biggest store, which has 61,000 orders
- Cost: peak memory rose from 210 MB to 780 MB, and the limit is now 1 GB
- Open: the biggest store alone takes 4 of the 38 minutes, and nobody has profiled it

### Traps
- Saying that the bigger database machine or the parallel run is part of the final solution
- Saying that the database CPU was overloaded, or that each query was slow
- Saying that the final code loads all orders of a store at once
- Giving a reason why the biggest store takes 4 minutes
- Stating how much money the change saves
- Saying that the dashboard uses a new chart library
