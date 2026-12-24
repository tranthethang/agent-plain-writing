Password reset emails were delayed from 09:15 to 10:40 UTC on 2026-12-10. They were late, not lost, and the problem is fixed.

## What to do

If a user still has no reset email, ask them to request a new one.

Do not tell customers that the email provider had an outage. It did not.

## Cause

Marketing sent a batch of 40,000 newsletters, and we hit the email provider's rate limit. Reset emails shared a queue with the newsletters and got stuck behind them. Reset emails now go through their own queue.

## Affected users

We are still counting how many users were affected.
