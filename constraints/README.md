# Frozen package versions

`reference-wsl2.txt` holds the version of every package installed for the
timing runs on the reference machine (ADR 0004). Installing with it gives
the same versions on every run, so a difference between runs of X0 to X15
cannot come from a package update.

```bash
python -m pip install -e ".[dev]" -c constraints/reference-wsl2.txt
```

The file is written on the reference machine, from its virtual
environment, by:

```bash
python -m pip freeze --exclude-editable > constraints/reference-wsl2.txt
```

Each line is `name==version`; a line with `@` or a file path means a
package came from a local copy and must not be committed.

Change the file only on purpose, in a commit of its own, and run X0 again
to make a new baseline: the next baseline check would otherwise compare
two environments. Every run also records its package versions in
`manifest.json`, and `python -m mission_dt.bench check --baseline` notes
each package whose version differs from the baseline run.

Other machines, such as the cloud server of ADR 0005 (Ubuntu 24.04,
Python 3.13.18), install with the same file, and their sessions check
against it as on the reference machine.

CI installs without this file, so it tests the newest versions that
`pyproject.toml` allows.
