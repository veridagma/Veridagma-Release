# Verify a downloaded release

1. Obtain the expected revision or archive digest from a trusted source. Record the revision you tested.
2. Run `sha256sum -c SHA256SUMS.txt` at the root of the extracted archive. Every file should match. A manifest supplied in the same archive cannot authenticate its own origin.
3. For a full Git checkout, run `python release-controls/check_tree.py`. This scans tracked paths and reachable history for common secret patterns. It cannot establish ownership or detect every secret.
4. Follow [the test instructions](VALIDATION.md) and [the offline language checks](I18N-VALIDATION-REPORT.md).
5. Run all three [public data examples](studies/README.md). Check the scope of each result before relying on it.

Keep sensitive findings out of public issues. See [the security policy](SECURITY.md).
