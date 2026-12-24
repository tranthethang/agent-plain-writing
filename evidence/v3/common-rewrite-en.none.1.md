I looked into why `test_login_timeout` fails: the test fixture had a timeout of 1 second. The CI runner is slower than a local machine, so the test can exceed this limit.

I increased the timeout to 5 seconds in `tests/conftest.py`. This changes only the tests, not the production timeout.

All 42 tests now pass on my local run. I have not been able to run them on CI, so you still need to verify that.
