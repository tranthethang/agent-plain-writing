# Batching item queries cut our nightly report from 5 hours 40 minutes to 38 minutes

Our nightly sales report builds one report for each of 1,200 stores, covering the last 30 days of orders. It starts at 01:00 and used to finish at 06:40. Store managers open it at 06:00, so it was arriving 40 minutes after they started looking. The cause was that we ran one query per order to fetch its items. With the items loaded in batches, the job now takes 38 minutes.

## A bigger database machine

The slow job was almost all database calls, so more database hardware seemed the obvious fix. I moved the machine from 8 cores to 16, and the job took 5 hours 25 minutes.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. I should have checked that first. We went back to 8 cores.

## Running 8 stores at once

Stores don't depend on each other, so I ran 8 of them at the same time. The job dropped to 3 hours 10 minutes, which was a real improvement.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. I turned the parallel run off after that one night.

## Counting the queries

I finally counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

There it was: one query per order to get that order's items. Each query was fast, but each one also paid a network round trip of about 3 ms, and we paid it thousands of times. If your job is slow and every query looks fast, count the queries.

The final code loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store after the change:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

## Why the batches stop at 1,000 orders

My first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. That is why it now works through 1,000 orders at a time.

## What it cost and what is still open

Batching still uses more memory than the old code did. Peak usage went from 210 MB to 780 MB, and we raised the limit to 1 GB.

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it, so I can't explain that yet. I also don't know how much money the change saves, because I haven't checked the bill.
