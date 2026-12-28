# Batching item queries cut our nightly report to 38 minutes

Our nightly sales report took 5 hours 40 minutes, and it now takes 38 minutes. It starts at 01:00, so it used to end at 06:40. Store managers open it at 06:00.

The job builds one report for each of 1,200 stores, from that store's last 30 days of orders.

## A bigger database was the wrong fix

The slow job was almost all database calls, so more database hardware seemed obvious to me. I went from 8 cores to 16, and the run took 5 hours 25 minutes. Then I looked at the CPU graph. It had never gone over 20%, even before the upgrade. We went back to 8 cores.

Next I ran 8 stores at the same time, since the stores don't depend on each other. The job dropped to 3 hours 10 minutes. But our order API uses the same database, and its p95 latency went from 120 ms to 900 ms that night. I turned parallel runs off after that one night.

## Counting the queries

Finally, I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The code sent one query per order to get its items. Each query was fast, but each one also paid a network round trip of about 3 ms, thousands of times over.

The final code loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

With far fewer queries, the job spends much less time waiting on the network.

## Why the batches stop at 1,000

My first version of the fix loaded all of a store's orders at once. On our biggest store, with 61,000 orders, the job was killed at its 512 MB memory limit. That's why it now takes 1,000 orders at a time.

Batching still costs memory. The job's peak went from 210 MB to 780 MB, and we raised the limit to 1 GB. If you batch your own queries, check your job's memory limit against your largest customer or store.

## What I can't explain yet

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it, so I don't know why. I also haven't checked the bill, so I can't tell you how much money this saves.
