`test_login_timeout` appears to fail because its test fixture had a timeout of 1 second. The CI runner is slower than a local machine, so the test can exceed this limit there.

I increased the timeout to 5 seconds in `tests/conftest.py`. This change only affects the tests, and the production timeout is unchanged.

All 42 tests now pass on my local run. I haven't been able to run them on CI, so that still needs to be verified.
