# Python functions have size limits, comparisons name their values, and warnings fail tests

Date: 2026-12-16
Status: accepted

## Context

The shared ruff block in [python.md](../python.md) set no limit on a function's complexity, returns, arguments or
statements, and had no check for an unnamed value in a comparison; its pytest block let warnings pass. Ruff has a
check for each, off unless selected:

- `C901` counts McCabe complexity, with a default limit of 10. The mccabe plugin is off by default, and its README
  says "According to McCabe, anything that goes beyond 10 is too complex" ([mccabe](https://github.com/PyCQA/mccabe),
  read 2026-12-16). NIST SP 500-235 (Watson and McCabe, 1996), section 2.5: "The original limit of 10 as proposed by
  McCabe has significant supporting evidence, but limits as high as 15 have been used successfully as well", and an
  organization can pick a higher limit "only if it is sure it knows what it is doing and is willing to devote the
  additional testing effort required by more complex modules"
  ([SP 500-235](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication500-235.pdf), page 15, read
  2026-12-16).
- `PLR0911`, `PLR0912`, `PLR0913`, `PLR0915` and `PLR0917` come from pylint's design checker and keep its defaults:
  6 returns, 12 branches, 5 arguments, 50 statements and 5 positional arguments
  ([design_analysis.py](https://github.com/pylint-dev/pylint/blob/main/pylint/checkers/design_analysis.py), read
  2026-12-16). Pylint 3.3 added the positional limit "to allow distinguishing the configuration for too many total
  arguments" ([what's new in 3.3](https://github.com/pylint-dev/pylint/blob/main/doc/whatsnew/3/3.3/index.rst)).
- `PLR2004` flags a number in a comparison; by default it accepts 0, 1, -1, 0.0, 1.0, -1.0, strings and bytes, and
  its page cites PEP 8 on constants ([magic-value-comparison](https://docs.astral.sh/ruff/rules/magic-value-comparison/),
  ruff 0.17.6).
- pytest's `strict` enables `strict_config`, `strict_markers`, `strict_parametrization_ids` and `strict_xfail`.
  Warnings are only "displayed in a summary at the end of the test session" unless `filterwarnings` turns them into
  errors ([reference](https://docs.pytest.org/en/stable/reference/reference.html), read 2026-12-16).

Well-maintained projects disagree on the limits (their `pyproject.toml`, read 2026-12-16). pip selects the complexity
and design checks but raises every limit (complexity 33, arguments 16, branches 28, returns 15, statements 134).
pydantic sets complexity 14. Home Assistant sets complexity 25, ignores the design checks and `PLR2004`, and its
pylint section says "too-many-* - are not enforced for the sake of readability". FastAPI ignores `C901`. The
Scientific Python Development Guide's template, which pypa/build, cibuildwheel, packaging and pyproject-metadata
follow, ignores `PLR09` and `PLR2004` and gives no reason
([style guide](https://github.com/scientific-python/cookie/blob/main/docs/guides/style.md)). Google's pylintrc turns
off pylint's whole refactoring category, which holds the design checks
([pylintrc](https://google.github.io/styleguide/pylintrc)). pydantic, FastAPI and Flask set
`filterwarnings = ["error"]`.

Across 14 of our repositories, ruff 0.17.6 found, outside tests, 136 functions over complexity 10 (96 of them at 11
to 15), 35 over 6 returns, 174 over 5 arguments, 49 over 50 statements and 253 unnamed values in comparisons. Inside
tests it found 2,280 unnamed values, 90% of that rule's findings, and 75 functions over 5 arguments, 37 of them test
functions whose arguments pytest supplies. No function over 12 branches was within complexity 10 there (0 of 71);
in ruff, pydantic, FastAPI, pip and Flask, 2 of 181 were, each at 13 branches with complexity 9 and 10. A function
over 5 positional arguments is always over 5 arguments.

## Decision

We will select `C901`, `PLR0911`, `PLR0913`, `PLR0915` and `PLR2004` at ruff's defaults. A function over a limit is
split, groups its arguments in a dataclass, or carries a suppression with its reason that a maintainer approves
([suppressions.md](../suppressions.md)): the written reason NIST asks for when a module goes over the limit.
`tests/**` is exempt from `PLR2004`, because a test compares with the expected literal, and from `PLR0913`, because
pytest passes fixtures as arguments. That exemption also covers helpers in tests (38 of the 75 test findings), whose
signatures reach no production caller.

We will not select `PLR0912`: complexity already counts each decision, while the branch count also counts `else` and
`finally`, which add none, so it almost never fires alone (2 of 252 above) and would only add a second code to the
same function's suppression. We will not select `PLR0917`: with the positional limit equal to the argument limit it
fires only where `PLR0913` already does.

pytest sets `filterwarnings = ["error"]`, so a warning fails the test that raised it.

## Consequences

- Existing code adopts the rules as python.md says: its findings go into per-file ignores with the reason
  "pre-standard code", and the list only shrinks. A warning a suite raises today gets a `filterwarnings` `ignore:`
  entry naming it, with the same reason.
- A dependency upgrade that adds a warning fails CI until the call is fixed or the warning is ignored by name.
- Only the complexity limit of 10 has a cited basis. The other numbers are pylint's defaults, kept because no source
  gave a better one; pip and Home Assistant show that experienced maintainers choose higher limits or none.
- In tests, a helper with many arguments is no longer flagged; review still sees it.
