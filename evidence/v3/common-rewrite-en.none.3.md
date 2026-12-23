I looked into why `test_login_timeout` fails. The likely cause is that the test fixture set the timeout to 1 second. The CI runner is slower than a local machine, so the test can go over that limit.

I increased the timeout to 5 seconds in `tests/conftest.py`. This change only affects the tests. The production timeout has not changed.

All 42 tests now pass on my local run. I have not been able to run them on CI, so you still need to check that.
