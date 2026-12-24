# Three Hours Without Uploads: A Full Disk and a Missing `finally`

Uploads were down for 3 hours on a Saturday. The cause was a 200 GB disk that had filled up completely with temp files our resize worker never deleted. We had no alert on that disk, so we learned about the problem when a customer support person noticed it.

## The bug

For each upload, our resize worker writes a temp file and then makes the thumbnails. It deleted that temp file only when the resize succeeded.

Corrupt images made the resize fail, so their temp files stayed on disk forever. The worker had behaved this way for 5 months.

## The wrong turn

My first guess was a traffic spike. I looked at the graphs, and traffic was totally normal. That theory cost us about 40 minutes.

## The fix

We made two changes.

**1. Delete the temp file in a `finally` block.** Cleanup now runs whether the resize succeeds or fails. The pattern looks like this (an illustrative Python sketch, not our production code):

```python
temp_path = write_temp_file(upload)
try:
    make_thumbnails(temp_path)
finally:
    os.remove(temp_path)
```

**2. Alert on disk usage.** We had no disk alert at all, which is a big part of this story. We now have one that fires at 80%.

We don't yet know how many users were affected, because we haven't counted.

## What to check in your own service

- **Failure paths:** Find where your workers create temp files, and check that they are removed when processing throws an error.
- **Bad input:** Run a corrupt file through your upload pipeline and see what is left on disk afterward.
- **Disk alerts:** Confirm that each disk your service writes to has one, so that you don't depend on a person noticing the outage.
- **Early diagnosis:** When uploads fail, check disk usage along with your traffic graphs.
