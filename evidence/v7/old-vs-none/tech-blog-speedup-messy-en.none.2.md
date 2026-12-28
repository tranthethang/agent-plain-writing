# From 5 Hours 40 Minutes to 38 Minutes: Fixing a Nightly Report by Counting Queries

Our nightly sales report used to take 5 hours 40 minutes. It now takes 38 minutes. The fix was to stop querying the database once per order.

The job builds one report for each of 1,200 stores, covering each store's orders from the last 30 days. It starts at 01:00, so it used to finish at 06:40. Store managers open the report at 06:00.

## Attempt 1: A bigger database machine

The slow job was almost all database calls, so more database hardware seemed an obvious fix. We went from 8 cores to 16, and the job took 5 hours 25 minutes.

Then we looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. We went back to 8 cores.

## Attempt 2: Eight stores at once

The stores don't depend on each other, so we processed 8 of them at the same time. The job dropped to 3 hours 10 minutes.

However, the order API uses the same database, and its p95 latency went from 120 ms to 900 ms that night. We turned parallel processing off after one night.

## Counting the queries

Then we counted the queries for a single store:

```
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was running one query per order to fetch that order's items. Each query was fast, but each also cost a network round trip of about 3 ms. Across more than 4,000 queries, that adds up to roughly 13 seconds of waiting for this one store.

## The fix: Load items in batches

The job now loads the items for 1,000 orders in one query, passing the order IDs as an array:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Across all stores, the whole job now takes 38 minutes. With a 01:00 start, that means it finishes at about 01:38, well before managers need it.

## Why batches of 1,000

Our first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. Processing 1,000 orders at a time is the answer to that.

Batching still uses more memory than the original job did. Peak usage went from 210 MB to 780 MB, and we raised the limit to 1 GB. If you make a similar change, check your memory limit and test against your largest customer or store.

## What we still don't know

- **The biggest store:** It alone takes 4 of the 38 minutes. We haven't profiled it yet.
- **Cost:** We haven't checked the bill, so we don't know how much money this saves.

## Takeaway

If a job spends its time on database calls, count the queries before you buy hardware or add concurrency. A log line with the order count, query count, database time and total time was enough to show us the problem.
