# Three Hours Without Uploads: A Full Disk and a Missing `finally`

Uploads on our service were down for 3 hours on a Saturday. The cause was a full 200 GB disk, filled by temp files that our resize worker never cleaned up when a resize failed.

## How we found out

A customer support person noticed the problem. No alert told us, because we had no disk alert at all. A completely full disk had nothing watching it, and that is a big part of this story.

## The wrong turn

My first guess was a traffic spike. I looked at the graphs and traffic was totally normal. I spent about 40 minutes on that theory before moving on.

## The cause

For each upload, the resize worker writes a temp file and then makes the thumbnails. It deleted the temp file only when the resize **succeeded**.

Corrupt images failed to resize, so their temp files stayed on disk forever. The worker had behaved this way for 5 months, until the disk was completely full.

## What we changed

**1. The temp file is now deleted in a `finally` block.** Cleanup no longer depends on the resize succeeding. In Python-style pseudocode, the pattern looks like this:

```python
temp_path = write_temp_file(upload)
try:
    make_thumbnails(temp_path)
finally:
    delete(temp_path)
```

**2. We added a disk alert that fires at 80%.**

We don't yet know how many users were affected, because we haven't counted.

## What to check in your own service

- Find the places where your code writes temp files, and check what happens to each file when the next step fails.
- Check that you have a disk usage alert.
