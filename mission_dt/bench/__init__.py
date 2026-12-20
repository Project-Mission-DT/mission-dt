"""Experiment base of Mission-DT (package P0).

The package runs experiments declared in TOML files and analyses them at
the level of the trial, the unit of analysis of every Mission-DT
experiment: one complete mission run with one seed.

Modules:

* ``spec``: experiment specifications (factors, methods, seeds, metrics,
  comparisons and the analysis rules declared before running).
* ``records``: trial outputs and records, stored as JSON lines.
* ``runner``: plans and runs the trials of a specification.
* ``stats``: trial-level statistics (paired per-seed differences and
  bootstrap confidence intervals over whole trials).
* ``report``: Markdown and JSON reports, limit checks and baseline checks.
* ``machine``: description of the machine that ran an experiment.
* ``traces``: channel models (random loss, Gilbert-Elliott bursts, delay,
  duplication) shared by the tests and the link emulator of P1.

Command line: ``python -m mission_dt.bench --help``.
"""

__all__ = [
    "machine",
    "records",
    "report",
    "runner",
    "spec",
    "stats",
    "traces",
]
