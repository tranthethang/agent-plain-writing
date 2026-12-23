# The Failed Uploads That Filled Our Disk

Uploads were down for 3 hours on a Saturday. The cause was a full 200 GB disk, filled by temp files that our resize worker never deleted when a resize failed. If you run a small web service that processes uploads, check how your own code cleans up after errors.

## What happened

A customer support person noticed the problem. We had no disk alert at all, so nothing warned us that the disk was filling or that it was full.

My first guess was a traffic spike. I looked at the graphs, and traffic was totally normal. I spent about 40 minutes on that theory.

The actual problem was that the disk was completely full.

We haven't yet counted how many users were affected.

## The cause

For each upload, the resize worker writes a temp file and then makes the thumbnails. It deleted that temp file only when the resize succeeded.

Corrupt images made the resize fail, so their temp files stayed on disk forever. The worker had behaved this way for 5 months.

## What we changed

**The temp file is now deleted in a `finally` block.** Cleanup now runs whether the resize succeeds or fails. In Python-style pseudocode, the pattern looks like this:

```python
temp_path = write_temp_file(upload)
try:
    make_thumbnails(temp_path)
finally:
    delete(temp_path)
```

**We added a disk alert that fires at 80%.** Not having one was a big part of this story. The `finally` block fixes this particular leak, and the alert is there to warn us about rising disk usage, whatever causes it.

## What to check in your own service

- Find where your code creates temp files, and confirm they are deleted on the failure path as well as the success path.
- Test your upload processing with a corrupt file, then check what is left on disk.
- Make sure you have a disk usage alert.
