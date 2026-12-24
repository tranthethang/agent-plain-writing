# Our uploads went down because failed resizes never deleted their temp files

Uploads were down for 3 hours on a Saturday. Someone in customer support noticed it. We had no disk alert at all, so nothing on our side told us that the disk was filling up.

## I chased a traffic spike first

My first guess was a traffic spike, and I blamed it before I had checked. Then I looked at the graphs. Traffic was totally normal.

That wrong guess cost me about 40 minutes while uploads were still down. The actual problem was the disk. All 200 GB of it was in use.

## Corrupt images left files behind

Our resize worker writes a temp file for each upload and then makes the thumbnails. It did delete that temp file, but only when the resize succeeded.

A corrupt image made the resize fail. The worker never reached the delete, and the temp file stayed on disk forever. The code had behaved this way for 5 months. Each failed resize added another file that nothing would ever remove.

If you run a worker like this, read its failure path. Ask what happens to every file it creates when the step in the middle breaks. Our success path cleaned up after itself, and that was the only path where the cleanup existed.

## What we changed

The worker now deletes the temp file in a `finally` block. The delete runs whether the resize succeeds or fails, so a corrupt image no longer leaves its temp file behind.

We also added a disk alert that fires at 80%. The cleanup fix covers the leak we found. The alert is there to tell us the disk is filling up, whatever the cause, before a customer support person has to.

I don't know yet how many users the outage affected. I haven't counted.
