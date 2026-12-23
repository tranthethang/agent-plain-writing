# Failed resizes filled our disk, so we now delete temp files in `finally`

Uploads on our service were down for 3 hours on a Saturday. A customer support person noticed it. We had no disk alert at all, so nothing had told us that our 200 GB disk was completely full.

## I chased a traffic spike first

My first guess was that a burst of traffic had caused the outage. I opened the graphs, and traffic was totally normal. That wrong guess cost me about 40 minutes.

## The cleanup only ran on success

Our resize worker writes a temp file for each upload and then makes the thumbnails. It deleted that temp file only when the resize succeeded.

A corrupt image made the resize fail, so the worker never deleted its temp file. Those files stayed on disk forever. The worker had behaved this way for 5 months, and that is why the disk filled.

If your worker creates temp files, check what happens to them when a job fails. We moved the delete into a `finally` block, so it now runs even when the resize throws an error.

## We added a disk alert

The missing alert was a big part of this outage. We now have one that fires when the disk reaches 80%.

I don't know yet how many users the outage affected, because I haven't counted.
