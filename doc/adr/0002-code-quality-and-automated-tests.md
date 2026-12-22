# 0002. Code quality and automated tests

- Status: Accepted
- Date: 2026-12-19
- Package: P0

## Context

Mission-DT is research software whose results must be reproducible and
whose code grows over many packages. All Python code must follow best
practices and PEP 8, with automated unit, integration and other tests.

## Decision

- **Configuration** in `pyproject.toml` (project metadata, dependencies
  and tool settings). `requirements.txt` stays for existing instructions.
- **Formatting:** Ruff formatter, PEP 8, maximum line length 79.
- **Linting:** Ruff with the pycodestyle, pyflakes, import-order, PEP 8
  naming, bugbear, pyupgrade, simplification, comprehension, pytest-style
  and PEP 257 docstring rules.
- **Types:** mypy in strict mode for new code. The code of Paper 1 is
  listed as an explicit exception in `pyproject.toml`; each exception is
  removed when a package next changes that file.
- **Tests** with pytest, in three groups selected by folder:
  `unit` (`tests/unit` and the Paper 1 tests in `tests/`), `property`
  (`tests/property`, Hypothesis) and `integration` (`tests/integration`,
  needs Mosquitto on 127.0.0.1:1883). Coverage with pytest-cov.
- **Continuous integration** with GitHub Actions on every pull request
  and every push to `main` (until Dec 22, 2026, on every push): formatting, lint and types; unit and property tests on Linux,
  Windows and macOS; integration tests on Linux with Mosquitto.

## Alternatives considered

- Black plus Flake8 plus isort: three tools for what Ruff does alone.
- Line length 88 (Black's default): PEP 8 recommends 79.
- Strict typing of the Paper 1 code now: a large change to frozen code
  with no new behavior; it is typed when a package changes it.

## Consequences

- The Paper 1 code was reformatted once, in a commit with no behavior
  change; the Paper 1 tests passed before and after.
- Contributors run `ruff format`, `ruff check`, `mypy` and `pytest`
  before opening a pull request (see `doc/development.md`).
- Pull requests are merged only with green CI; the ruleset of `main` can
  enforce it by requiring the CI checks.
