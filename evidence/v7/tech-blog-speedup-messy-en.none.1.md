# From 5 hours 40 minutes to 38: fixing a nightly report that queried once per order

Our nightly sales report used to take 5 hours 40 minutes. It now takes 38 minutes.

The job builds one report per store, for 1,200 stores, each covering the last 30 days of orders. It starts at 01:00, so it used to finish at 06:40. Store managers open the report at 06:00.

The fix was to stop fetching order items one order at a time. We tried two other things first.

## Attempt 1: a bigger database machine

The slow job was almost all database calls, so a bigger database seemed the obvious answer. We went from 8 cores to 16, and the run took 5 hours 25 minutes.

Then we looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. The database wasn't short of CPU, so we went back to 8 cores.

## Attempt 2: 8 stores at a time

The stores don't depend on each other, so we processed 8 of them in parallel. The job dropped to 3 hours 10 minutes.

However, the order API uses the same database, and its p95 latency went from 120 ms to 900 ms that night. We turned parallelism off after one night.

## Counting the queries

Finally, we counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was running one query per order to get that order's items. Each query was fast, but each also cost a network round trip of about 3 ms. Across 4,298 orders, that is roughly 13 seconds of waiting.

## The fix: 1,000 orders per query

The final code loads the items for 1,000 orders in one query, passing the order IDs as an array:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Queries fell from 4,301 to 8, and the total time for this store fell from 16.8 seconds to 1.9.

## Why not load every order at once?

Our first version of the fix did that, loading all of a store's orders in one go. On the biggest store, with 61,000 orders, the job hit its 512 MB memory limit and was killed. That is why it now works in batches of 1,000.

Memory use is still higher than before. The peak rose from 210 MB to 780 MB, and we raised the limit to 1 GB. If you batch queries in a small service, check peak memory on your largest customer or store as well as run time.

## What we don't know yet

The biggest store alone takes 4 of the 38 minutes. We haven't profiled it, so we can't say why.

We also don't know how much money the change saves, because we haven't checked the bill.

## Takeaway

If a job spends most of its time on database calls, count the queries before changing the hardware or adding parallelism. In our case, each query was fast, and the problem was that there were thousands of them.
