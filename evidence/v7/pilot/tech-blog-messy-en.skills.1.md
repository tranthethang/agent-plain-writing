# Failed resizes filled our disk and took uploads down

Our uploads were down for 3 hours on a Saturday because the 200 GB disk was completely full. Our resize worker deleted its temp file only when a resize succeeded. Every corrupt image left a file behind, and the code had worked that way for 5 months.

We had no disk alert at all. A customer support person was the one who noticed the outage.

## The traffic spike that wasn't there

My first suspect was a traffic spike. I looked at the graphs, and traffic was totally normal. I had spent about 40 minutes on that idea.

## Where the temp files came from

For each upload, the resize worker writes a temp file and then makes the thumbnails. The cleanup step sat on the success path. Here is a sketch of that logic in pseudocode, not our actual source:

```text
write temp file
make thumbnails      # fails on a corrupt image
delete temp file     # never runs after a failure
```

A corrupt image made the resize fail, so the worker never reached the delete. The file then stayed on the disk for good.

## What we changed

The worker now deletes the temp file in a `finally` block, which runs whether the resize succeeds or fails. As a sketch:

```text
try:
    write temp file
    make thumbnails
finally:
    delete temp file
```

We also added a disk alert that fires at 80%. The `finally` block closes the leak we found, and the alert covers the other gap: we had nothing to tell us the disk was filling up.

I still don't know how many users the outage affected, because I haven't counted yet.

If you run a similar worker, check these two things:

- Does your temp file get deleted when the job fails?
- Will an alert reach you before your disk is full?

<!-- report -->

- **Left out:** I dropped the "fast-paced world" opening, so the post starts with the outage. I also left out the logging tool, since your notes don't connect it to this incident.
- **Added:** The two pseudocode sketches and the closing checklist are mine, based on your notes. Check the sketches against your real worker.
- **Check before publishing:** Your notes don't say how you got uploads working again, or whether you removed the old temp files. The `finally` block only handles new jobs, so add a sentence about the cleanup if you did one.
