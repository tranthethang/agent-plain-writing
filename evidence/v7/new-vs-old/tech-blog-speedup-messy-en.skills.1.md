# Batching item queries cut our nightly sales report from 5 hours 40 minutes to 38 minutes

Our nightly sales report starts at 01:00, and store managers open it at 06:00. It took 5 hours 40 minutes, so it ended at 06:40, 40 minutes after they started looking. The job builds one report for each of 1,200 stores from the last 30 days of orders. It was slow because it ran one query per order to fetch that order's items. It now loads the items for 1,000 orders in one query and finishes in 38 minutes.

## A bigger database barely helped

The slow job was almost all database calls, so a bigger database machine seemed the obvious fix. I went from 8 cores to 16, and the job took 5 hours 25 minutes.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. The database wasn't short of CPU, so I went back to 8 cores.

## Running stores in parallel hurt the order API

The stores don't depend on each other, so next I ran 8 of them at the same time. The job dropped to 3 hours 10 minutes, which was much better.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. I turned the parallel run off after one night.

## Counting the queries for one store

Finally I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was making one query per order to get its items. Each query was fast, but each also waited on a network round trip of about 3 ms, thousands of times over. The database accounted for only 3.1s of the 16.8s.

The fix passes a batch of order IDs to a single query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterwards:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

With far fewer round trips, the store went from 16.8s to 1.9s.

## Why the batches stop at 1,000 orders

My first version of the fix loaded all of a store's orders at once. On our biggest store, with 61,000 orders, the job hit the 512 MB memory limit and was killed. That's why it now works through 1,000 orders at a time.

Batching still costs memory. The job's peak was 210 MB before the change and is 780 MB now, so we raised the limit to 1 GB.

## What I can't explain yet

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it, so I don't know why. I also don't know how much money the change saves, because I haven't checked the bill.
