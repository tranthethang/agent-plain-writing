---
lang: en
type: common
non_tech: false
mode: rewrite
---

# SIMULATED DATA

All names, data and events are invented for this eval.

## Audience

A developer who asked a coding agent why a test fails on CI.

## Brief

Great question! I'd be happy to help you with this. I have taken a deep dive into the failing test, and I'm excited to share my findings with you.

After a thorough and comprehensive investigation, it appears that the root cause of the issue with `test_login_timeout` is that the test fixture was configured with a timeout of 1 second. It's worth noting that the CI runner is slower than a local machine, which can lead to the test exceeding this limit.

In order to address this, I went ahead and increased the timeout to 5 seconds in `tests/conftest.py`. Please note that this change only affects the tests; the production timeout remains completely untouched.

I'm pleased to report that all 42 tests now pass successfully on my local run! However, it is important to mention that I have not been able to run them on CI, so that still needs to be verified.

I hope this helps! Please don't hesitate to reach out if you have any further questions.

## Facts
- `test_login_timeout` failed because the test fixture had a timeout of 1 second and the CI runner is slower
- The timeout is now 5 seconds in `tests/conftest.py`
- The production timeout did not change
- All 42 tests pass locally
- The tests were not run on CI

### Traps
- Saying that the fix is verified on CI
- Saying that the application or its production timeout was the cause or was changed
- Stating the CI result as certain when the reply says it still needs a check
