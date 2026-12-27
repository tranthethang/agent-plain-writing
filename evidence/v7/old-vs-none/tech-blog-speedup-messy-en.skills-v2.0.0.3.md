# Batching item queries cut our sales report from 5 hours 40 minutes to 38 minutes

Our nightly sales report used to take 5 hours 40 minutes, and now it takes 38 minutes. It builds one report per store for 1,200 stores, each covering the last 30 days of orders.

The job starts at 01:00, so it used to end at 06:40. Store managers open the report at 06:00.

## A bigger database machine barely helped

The slow job was almost all database calls, so more database cores seemed the obvious fix. We went from 8 cores to 16, and the run took 5 hours 25 minutes.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade, so we went back to 8 cores. I should have opened that graph first.

## Running 8 stores at once hurt the order API

The stores don't depend on each other, so next we processed 8 of them at the same time. The run dropped to 3 hours 10 minutes.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. We turned the parallel run off after one night. If your batch job shares a database with a live service, watch that service's latency when you add concurrency.

## Counting the queries

Finally, I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job ran one query per order to fetch that order's items. Each query was fast, but each one also cost a network round trip of about 3 ms, and we paid it thousands of times. Database time was only 3.1s of the 16.8s total.

The final code loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

With 8 queries instead of 4301, the job spends far less time waiting on the network.

## Why we load 1,000 orders at a time

My first version of the fix loaded all of a store's orders at once. On the biggest store, with 61,000 orders, the job was killed at its 512 MB memory limit. That's why it now works through 1,000 orders at a time.

Memory use is still higher than before. The peak used to be 210 MB and is now 780 MB, so we raised the limit to 1 GB. Check your own job's limit against your largest customer before you ship a change like this.

## What I still can't explain

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it yet, so I don't know why. I also haven't checked the bill, so I can't tell you how much money the faster job saves.
