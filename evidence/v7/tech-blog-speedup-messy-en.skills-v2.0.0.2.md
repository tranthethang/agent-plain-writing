# Batching item queries cut our nightly report from 5 hours 40 minutes to 38 minutes

Our nightly sales report now finishes in 38 minutes instead of 5 hours 40 minutes. It builds one report for each of 1,200 stores, covering the last 30 days of orders. The job starts at 01:00, so it used to end at 06:40. Store managers open the report at 06:00, which means we were 40 minutes late.

## Two fixes I tried first

The job spent almost all its time on database calls, so a bigger database machine seemed obvious. I went from 8 cores to 16, and the run took 5 hours 25 minutes. Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade, so I went back to 8 cores.

Next, I processed 8 stores at the same time, since no store depends on another. The run dropped to 3 hours 10 minutes. But our order API uses the same database, and its p95 latency went from 120 ms to 900 ms that night. I turned the change off after one night.

## Counting the queries

Finally, I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was sending one query per order to fetch that order's items. Each query was fast, but each one also cost a network round trip of about 3 ms, and we paid it thousands of times. If your job loops over rows and queries inside the loop, count the queries before you buy hardware.

The fix loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

The round trips dropped with the query count, and the store went from 16.8s to 1.9s.

## Why the batch size is 1,000

My first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. That's why it now works through 1,000 orders at a time.

Batching still costs memory. The job's peak rose from 210 MB to 780 MB, and we raised the limit to 1 GB. Check your own limit against your largest customer before you ship a change like this.

## What I can't explain yet

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it, so I don't know why. I also can't tell you how much money the faster job saves, because I haven't checked the bill.
