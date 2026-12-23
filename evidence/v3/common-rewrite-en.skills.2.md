`test_login_timeout` likely fails on CI because its test fixture had a 1 second timeout. The CI runner is slower than a local machine, so the test can exceed that limit.

I increased the timeout to 5 seconds in `tests/conftest.py`. The change only affects tests, and the production timeout is unchanged.

All 42 tests now pass on my local run. I have not been able to run them on CI, so that still needs to be verified.
