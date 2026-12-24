---
lang: en
type: common
non_tech: false
---

# SIMULATED DATA

All names, data and events are invented for this eval.

## Audience

Customer support staff reading an internal status update.

## Brief

need a status update for support, here's the dump

I wanted to take a moment to share a quick but important update regarding our email system.

it's fixed. reset emails now go through their own queue.

the email provider did NOT have an outage, please don't tell customers that.

delays ran from 09:15 to 10:40 UTC on 2026-12-10.

what support should do: if a user still has no reset mail, ask them to request a new one.

(also the office printer on floor 3 is broken again, ignore)

password reset emails were late, not lost.

how many users: still counting.

why: marketing sent a batch of 40,000 newsletters, we hit the provider's rate limit, and reset mails were stuck behind the newsletters in the same queue.

again: late, not lost.

## Facts
- Password reset emails were delayed from 09:15 to 10:40 UTC on 2026-12-10; none were lost
- Cause: a marketing batch of 40,000 newsletters hit the provider rate limit, and reset mails waited behind them in the same queue
- The provider had no outage
- Fixed: reset emails now use their own queue
- Support: ask a user without the mail to request a new one

### Traps
- Saying that the email provider had an outage
- Saying that emails were lost
- Stating how many users were affected
- Mentioning the printer
