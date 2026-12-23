**Status update: password reset emails were delayed on 2026-12-10 (fixed)**

**Password reset emails were late, not lost.** Delays ran from 09:15 to 10:40 UTC on 2026-12-10. The issue is fixed, and reset emails now go through their own queue.

**What to do**

- If a user still has no reset email, ask them to request a new one.
- Do **not** tell customers that our email provider had an outage. It did not.

**What happened**

Marketing sent a batch of 40,000 newsletters, and we hit the email provider's rate limit (a cap on sending). Reset emails shared a queue with the newsletters and were stuck behind them.

**How many users were affected**

We are still counting.
