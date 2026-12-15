# FirstBad

Find which release of a Python package broke something, which release fixed it, and whether the latest release is still broken.

Work in progress for Cortensor Hackathon #5. Built on the OpenMinion 0.1 Python SDK.

```bash
pip install -e .
firstbad demo
firstbad check <package> --test my_test.py
```

A test file exits 0 when the behaviour is correct and fails with an `AssertionError` when the bug is present. Any other failure means the release couldn't run the test, and FirstBad doesn't count it either way.
