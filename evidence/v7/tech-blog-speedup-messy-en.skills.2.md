# Batching item queries cut our nightly report from 5 hours 40 minutes to 38 minutes

Our nightly sales report starts at 01:00 and used to finish at 06:40. Store managers open it at 06:00, so it was still running 40 minutes after they started looking. The job builds one report for each of 1,200 stores from the last 30 days of orders. It was slow because it sent one query per order to fetch that order's items. It now fetches items for 1,000 orders per query and takes 38 minutes.

## A bigger database machine

The slow job was almost all database calls, so giving the database more hardware seemed obvious. We went from 8 cores to 16, and the run took 5 hours 25 minutes, only slightly less than before.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. The database wasn't short of CPU, and we went back to 8 cores.

## Eight stores at once

The stores don't depend on each other, so we also tried processing 8 of them at the same time. The run dropped to 3 hours 10 minutes, which was real progress.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. We turned the parallel run off after one night.

## Counting the queries

Finally I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The store had 4298 orders and the job sent 4301 queries. Each query was fast. The waiting was the network round trip, about 3 ms each, thousands of times. That explains why `total` was so far above `db_time`.

## Fetching items in batches

The job now passes a batch of order IDs to one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

The loop around it looks roughly like this (a sketch in pseudocode):

```text
for batch in chunks(order_ids, 1000):
    items = query(sql, batch)
    add_to_report(items)
```

Here is the same store after the change:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

With only 8 queries, the job waits on the network far less often, and the store went from 16.8s to 1.9s.

## Why the batch stops at 1,000 orders

My first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. That is why it now works on 1,000 orders at a time.

Memory use is still higher than before. The job's peak went from 210 MB to 780 MB, and we raised the limit to 1 GB.

## What I still can't explain

The biggest store alone takes 4 of the 38 minutes, and I haven't profiled it yet. I also don't know how much money the change saves, because I haven't checked the bill.
