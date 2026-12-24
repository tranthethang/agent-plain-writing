# Status Update: Delayed Password Reset Emails (2026-12-10)

**Password reset emails were late, not lost. The issue is fixed.**

## What support should do

- If a user still has no reset email, ask them to request a new one.
- **Do not tell customers that the email provider had an outage. It did not.**

## What happened

Reset emails were delayed from 09:15 to 10:40 UTC on 2026-12-10.

Marketing sent a batch of 40,000 newsletters, and we hit the email provider's rate limit. Reset emails shared a queue with the newsletters and were stuck behind them.

## Fix

Reset emails now go through their own queue.

## Still open

We are still counting how many users were affected.
