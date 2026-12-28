# A failed resize, a full disk, and three hours without uploads

Uploads on our service were down for three hours on a Saturday. The cause was a temp file that our resize worker deleted only when a resize succeeded. We had no disk alert, so a customer support person was the one who noticed the problem.

## The wrong lead

My first suspect was a traffic spike. I looked at the graphs, and traffic was completely normal. I spent about 40 minutes on that theory.

The actual problem was the disk: all 200 GB of it were full.

## The bug

For each upload, the resize worker writes a temp file and then makes the thumbnails. It deleted that temp file only if the resize succeeded.

Corrupt images made the resize fail, so their temp files were never deleted. The worker had behaved this way for five months, and the leftover files stayed on the disk the whole time.

## The missing alert

The bug filled the disk, but the lack of a disk alert is a big part of this story too. Nothing told us that space was running out. We found out after uploads had stopped working and someone in customer support noticed.

## What we changed

We made two changes:

1. **The temp file is now deleted in a `finally` block.** Cleanup no longer depends on the resize succeeding.
2. **We added a disk alert that fires at 80%.** We now get a warning while there is still free space.

We don't yet know how many users were affected, because we haven't counted.

## What to check in your own service

- **Failure paths:** Find the places where your code creates temporary files, and check what happens to each file when the next step raises an error.
- **Disk alerts:** Confirm that you have one, so that a person on your support team isn't your first signal.
- **Disk usage:** When something stops working and the traffic graphs look normal, check free space early.
