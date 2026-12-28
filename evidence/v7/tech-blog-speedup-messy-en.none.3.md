# How our nightly sales report went from 5 hours 40 minutes to 38 minutes

Our nightly sales report builds one report per store, for 1,200 stores, each covering the last 30 days of orders. It now takes 38 minutes instead of 5 hours 40 minutes.

This mattered because the job starts at 01:00 and store managers open the report at 06:00. It was finishing at 06:40, 40 minutes after they started looking.

## A bigger database machine barely helped

The slow job was almost all database calls, so a bigger database machine seemed the obvious fix. We went from 8 cores to 16, and the job took 5 hours 25 minutes.

Then we looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. We went back to 8 cores.

## Running stores in parallel hurt the order API

The stores don't depend on each other, so we ran 8 of them at the same time. The job dropped to 3 hours 10 minutes.

The order API uses the same database, however, and its p95 latency went from 120 ms to 900 ms that night. We turned parallel processing off after one night.

## Counting the queries

We then counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was running one query per order to fetch that order's items. Each query was fast, but each also needed a network round trip of about 3 ms, thousands of times over. The time was going into waiting.

## The fix: fetch items for 1,000 orders at once

The final code loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterwards:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

The query count fell from 4,301 to 8, and the total time for this store fell from 16.8 s to 1.9 s.

## Why batches of 1,000

Our first version of the fix loaded all of a store's orders at once. The job was killed on the biggest store, which has 61,000 orders, under a 512 MB memory limit. Loading 1,000 orders at a time is the answer to that.

Batching still costs more memory than the old code did. Peak usage rose from 210 MB to 780 MB, and we raised the limit to 1 GB. If you make a similar change, check your job's memory limit against your largest customer or store.

## What we still don't know

The biggest store alone takes 4 of the 38 minutes, and we haven't profiled it yet. We also haven't checked the bill, so we don't know how much money this change saves.

## Takeaway for small services

If a job spends its time on database calls, count the queries for one unit of work before changing hardware or adding concurrency. In our case, that count pointed to the problem: one query per order.
