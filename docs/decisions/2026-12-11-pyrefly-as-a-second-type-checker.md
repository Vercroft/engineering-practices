# Pyrefly is a second type checker and reads only its own ignore comments

Date: 2026-12-11
Status: accepted

## Context

Twice in one week an editor running Pyrefly showed a type problem that CI, which ran mypy alone, had passed. On
2026-12-06 four repositories adopted it as a second checker: Pyrefly 1.5.0 as a locked dev dependency, a pre-commit
hook beside mypy's and a CI step after mypy's, and one `[tool.pyrefly]` table translated from `[tool.mypy]` by
`pyrefly init`. Their findings were fixed with annotations only, behaviour unchanged. A run takes about 0.3 s, plus one
17 MB wheel to install.

The two tools find different things. On the fixed code mypy alone reported `explicit-override` and `ignore-without-code`;
Pyrefly alone reported empty containers inside functions, whose type mypy infers from later appends (33 findings
across the four repositories), and an implicit `Any` in lambdas and joined lists. Pyrefly's own page says the two
strict bundles "are not the same bundle, and each evolves on its own schedule"
([strict mode](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/migrate/mypy/strict-mode.mdx), read
2026-12-11).

Pyrefly also reads mypy's comments. It "respects `# type: ignore` by default"
([migrating from mypy](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/migrate/mypy/index.mdx), read
2026-12-11), and the `legacy` preset that `pyrefly init` writes for a mypy project sets
`type-ignore-unknown-tag-behavior = "suppress"`, so that a mypy-coded `# type: ignore[attr-defined]` "suppresses all
Pyrefly diagnostics on the line"
([configuration](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/configuration.mdx), read 2026-12-11).
Run on 2026-12-11 with Pyrefly 1.5.0 under that preset, such a comment hid a `bad-return` finding on its line. That
breaks the rule that a suppression names exactly one rule ([suppressions.md](../suppressions.md)). Pyrefly's stale
check, `unused-ignore`, is off by default: its default severity is `ignore`
([error kinds](https://github.com/facebook/pyrefly/blob/1.5.0/website/docs/error-kinds.mdx#unused-ignore)).

## Decision

We will run Pyrefly as a second type checker in a repository that adopts it. mypy strict stays the gate
([python.md](../python.md), "Which type checker"). In such a repository Pyrefly reads only its own ignore comments
(`enabled-ignores = ["pyrefly"]`), and a stale `# pyrefly: ignore` fails the check (`unused-ignore = "error"`). The
suppression forms are in [suppressions.md](../suppressions.md).

## Consequences

- A line that needs both a mypy and a Pyrefly suppression carries two, each with its own reason and its own line in
  `.suppressions`; `# type: ignore[code]` starts the line's comment, with no `#` before it, because mypy reads it only
  at the start of a comment. The editor shows a mypy-suppressed line as an error until it has its own Pyrefly comment,
  which is intended.
- Pyrefly's migration page ends with dropping mypy and narrowing `enabled-ignores` to `["type", "pyrefly"]`. We keep
  both checkers on purpose, so our setting is narrower than that end state.
- Each repository pays about 0.3 s a run, one more pinned dependency to upgrade, and two config lines.
- From Pyrefly 1.6.0 a repository can also set `ignore-without-code = "error"` to refuse a bare `# pyrefly: ignore`;
  the check script refuses it in every version.
- A repository that has not adopted Pyrefly is unaffected.
