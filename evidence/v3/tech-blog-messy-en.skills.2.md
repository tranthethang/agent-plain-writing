# Failed resizes left temp files behind and filled our disk

Our uploads were down for 3 hours on a Saturday, and the person who noticed worked in customer support. We had no disk alert at all. The 200 GB disk was completely full.

## I blamed traffic first

My first guess was a traffic spike. I looked at the graphs, and traffic was totally normal. That wrong guess cost me about 40 minutes.

If you run a small service, check the graphs against your first theory early. Mine didn't support it at all.

## Cleanup only ran on success

Our resize worker writes a temp file for each upload and then makes the thumbnails. The worker deleted that temp file only when the resize succeeded.

Corrupt images made the resize fail. The delete step never ran for them, so their temp files stayed on the disk forever. The code had worked this way for 5 months.

## A `finally` block and an alert

We moved the temp file deletion into a `finally` block. The worker now removes the file after a failed resize too, so a corrupt image no longer leaves its temp file behind.

We also added a disk alert that fires at 80%. The `finally` block fixes the leak we found, while the alert is there to warn us about a filling disk before it has no space left.

I don't know yet how many users the outage affected, because I haven't counted.

If your worker writes temp files, open the code and check what happens to them when the job fails.

<!-- report -->

---

- **Left out:** the "today's fast-paced world" opening, because the outage itself is a stronger start. I also left out the logging tool, since your notes don't connect it to the outage.
- **Added advice:** the lines telling readers to check graphs early and to inspect their temp file handling are my suggestions based on your story. Cut them if you'd rather not advise.
- **Length:** the post is short (236 words by the checker) because your notes hold few facts. The style check passed, with two warnings about slightly long sentences.
- **Before publishing:** a `finally` block doesn't run if the process is killed or the machine crashes, so temp files can still be left behind then. If your worker can die that way, consider a periodic cleanup of old temp files. Also check whether the files that had already piled up were removed, which your notes don't say.
