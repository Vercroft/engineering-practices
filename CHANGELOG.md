# Changelog

All notable changes to this repository are listed here, newest first, in the format of
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- §6.8 and §6.15, any person may be credited and only automation is refused. Decision record:
  docs/decisions/2027-01-01-any-person-may-be-credited.md.
- §4.2, at most three planted faults for a change, only where a mistake costs most; docs/code-review.md says the same.
- §7A.4, every value in an example, a test, a picture or a document is made up.
- docs/dependabot.md rule 16: how to pin a package that another one brings.
- §7B.13: uv's age check is `uv lock --check --refresh`, and Rust repositories set Cargo's own minimum age
  (docs/rust.md, docs/dependabot.md).
- docs/python.md, "Files and paths": a `Path` inside the code, a named encoding below Python 3.15 with the ruff keys that
  enforce it, large files in blocks, `Path.copy()`, no silent skip of a file, and one question to the system. No code
  runs below 3.14.10, the minimum is a range, and a script brings its interpreter.
- docs/new-repository.md: which kind a new repository is, and the steps to its first merged pull request. §1.9: a new rule
  reaches an existing repository with its next change to that part.
- docs/required-checks.md, "A private repository where every job bills": few jobs, on pull requests only, with an example
  workflow. §4.6, §7B.13, §7C.6 and §11.8 name it, so such a repository needs no exception. Decision record:
  docs/decisions/2026-12-30-small-ci-for-a-private-repository.md.
- §6.8, commit messages are checked by one script before a commit leaves the machine and again in CI.
- §14, ten rules for changing a database that a server uses: the migration is its own step of the deploy, has limits, works
  with old and new code, and stays once merged. docs/databases.md gives for each what goes wrong without it, how to try it
  and an example for Alembic and Postgres. docs/python.md and docs/go.md point to it. Decision record:
  docs/decisions/2026-12-29-database-changes-are-a-step-of-the-deploy.md. The leak patterns allow links to
  alembic.sqlalchemy.org, atlasgo.io, squawkhq.com and vercel.com, which the page cites.
- §7.9, every request for a record is checked on the server, and a test with a second account proves it.
  docs/security-review.md says how to review an application by the parts it has, each row with a way to try it and, where
  there is one, its number in OWASP's ASVS 5.0.0. Decision record:
  docs/decisions/2026-12-26-security-review-by-the-parts-an-application-has.md.
  The leak patterns allow links to cheatsheetseries.owasp.org, csrc.nist.gov, genai.owasp.org and www.rfc-editor.org,
  which the page cites.
- §4.8, a check that can really fail; §4.9, each check runs once: the author runs the whole suite once and CI once, and a
  failed check runs again only after its cause is removed; §5.4, a reviewer reads every changed line and tries only the
  changed part, by its risk. docs/code-review.md says how, for one person, a team, an open source project and a repository
  without CI. Decision record: docs/decisions/2026-12-26-each-check-runs-once.md. The leak patterns allow links to
  abseil.io, blog.gradle.org, datafusion.apache.org, martinfowler.com, news.ycombinator.com and www.cs.purdue.edu, which
  the page cites.
- docs/frontend.md, "In the browser": two more rules, on nested corners, with the maths and worked examples, and on how
  long a switch moves. The leak patterns allow links to developer.apple.com, www.nngroup.com and hype4.academy, which it
  cites.
- docs/frontend.md, "In the browser": four more rules, on error boundaries, calls to the history that throw, skip links and
  the states of the data. The leak patterns allow links to react.dev, which it cites.
- docs/frontend.md, "In the browser": eleven rules on movement and keys, the day, style and paint work, contrast over
  pictures, looking at the page, made-up data and picture metadata. The leak patterns allow links to web.dev,
  developer.mozilla.org, developer.chrome.com, www.w3.org, emilkowal.ski and atlassian.design, which it cites.
- docs/python.md: the shared ruff block selects `C901`, `PLR0911`, `PLR0913` and `PLR0915` at their defaults
  (complexity 10, 6 returns, 5 arguments, 50 statements; rule 5.6) and `PLR2004` (rule 2.2), with tests exempt from
  `PLR2004` and `PLR0913`; the pytest block sets `filterwarnings = ["error"]` (rule 6.5). A repository adopting the
  block lists its existing findings and warnings as pre-standard code. Decision record:
  docs/decisions/2026-12-16-python-function-limits-magic-values-and-warnings.md. The leak patterns allow links to
  nvlpubs.nist.gov and blog.ploeh.dk, which the page cites.
- docs/suppressions.md: Pyrefly suppressions (`# pyrefly: ignore[code]  # reason`) are listed and checked like the
  others, a repository that runs Pyrefly reads only its own ignore comments (`enabled-ignores`) and fails a stale
  one (`unused-ignore`), and a line may carry several suppressions, each with its own reason and its own line in
  `.suppressions`; the check script's sha256 changes, and a vendored copy that has a two-suppression line needs a
  real reason for each part. Decision record: docs/decisions/2026-12-11-pyrefly-as-a-second-type-checker.md.
  A `# type: ignore[code]` must start the line's comment: one after a remark or after another suppression is refused,
  because mypy does not read it there.
- §7B.4, container images too: a `docker://` step, a job container and a service image are pinned by sha256
  digest with a version comment; zizmor does not flag a tag-only `docker://` step, so a test guards it (§4.7).
- §4.7, tests protect behaviour, not the code's own settings: name the failure a test prevents, add none a tool in
  CI already catches, no change-detector tests except one guarding a written security or policy rule, and delete
  an existing one in its own commit; §4.1 points to it; the leak patterns allow links to testing.googleblog.com,
  which it cites.
- §6.14, size each commit and count only lines that need review: a commit is one logical change, ideally under about 400 such lines (from the source); a pull request about 1000, or up to 2000 in a single-maintainer repository (this standard's own decisions); lock files, generated files and moved lines are not counted.
- §4.6, a repository without CI: every check its CI would run is a git hook, at pre-push on a clean copy of the
  pushed commit and at commit-msg for the message, with a tested configuration in docs/required-checks.md; §6.11,
  §7C.6 and §11.8 link to it; the leak patterns allow links to dev.to and www.thoughtworks.com, which it cites.
- §4.6, one required check for the CI workflow: a `Gate summary` job that needs every other job, with its job and
  its test in docs/required-checks.md.
- §4.6, where a check lives: small checks are pre-commit hooks run by one `Repository checks` job; a matrix job,
  its own job or its own workflow only when docs/required-checks.md's table says so.
- This repository's CI follows it: one `Repository checks` job runs every hook, and a `Gate summary` job, with
  its test in tests/, is the one required check for ci.yml.
- §11.8, every line earns its place: exact commands early, "Never" boundaries, facts that break a default, a map
  of what names do not say, a test instead of prose; docs/documentation.md holds the evidence from three studies
  and a template for `docs/invariants.md`, which §11.7 names.
- CI badge in the README.
- FSL-1.1-MIT as a fourth code licence in §7F, for public products sold as a hosted service.
- Two principles in §1: only what is required (7), which never cuts required work, and surgical changes (8).
- §3.6, measure before optimizing: a speed or memory change records before and after numbers from a measured baseline.
- §3.7, production behaviour: timeouts, bounded retries with backoff, idempotent handling of repeated events, transactions, no swallowed failures.
- §3.8, application layout: code grouped by feature, thin entry modules, tests mirror the feature folders.
- A Go guide (docs/go.md), adopted by §3.2 as a choice, not a requirement: where Go fits, layout, toolchain pin,
  scratch images, errors and logging, timeouts, contracts, one golangci-lint config, supply chain; Go lines in §7B.1,
  §7B.12 and §7B.13, the Dependabot template and the suppression check script.
- §3.2, which language does which job: Python, Go, Rust, TypeScript and shell, each with its source; the Go guide's
  rule 1 links to it instead of restating it; the leak patterns allow links to docs.gitlab.com and www.rust-lang.org,
  which it cites.
- §7C.7, no paid GitHub feature by accident: paid add-ons stay off, metered products have a budget that stops usage,
  paid features are checked before a transfer, and only the people GitHub lets manage billing change it.

### Changed

- §4.9: a run on the default branch after a merge is a repeat, unless branches are merged while they are behind it or that
  run deploys; where minutes are free it may stay. §7C.5 asks for rulesets where GitHub offers them for the plan.
- §6.14: the size of a pull request is an aim that it states, and never stops the work: about 2000 lines to review in a
  repository with up to five contributors, about 1000 in a larger one (this standard's own decisions). Small related
  changes go together; a refactor, a change to secrets or security guards and a change to deployment each stay alone.
  Decision record: docs/decisions/2026-12-26-pull-request-size-is-an-aim.md.
- §7B.1 and docs/dependabot.md: one Dependabot version-update pull request a month per repository, through one
  monthly multi-ecosystem group with majors inside unless an ignore rule holds them; the cooldown stays on each entry;
  security updates are no longer grouped and each opens at once; the template and this repository's own
  `.github/dependabot.yml` follow.

- docs/documentation.md: the decision record template has an optional `Decided by:` line, for where more than one
  person can decide or who decided matters later.
- docs/suppressions.md: zizmor ignores (`# zizmor: ignore[<rule>]  # reason`) are listed and checked like other
  suppressions; the check script reads every tracked `*.yml` and `*.yaml` file, so its sha256 changes.
- §11.6: a repository that ships nothing (rules, plans or data) shows a diagram of its main structure in its README
  instead of how a change ships; the leak patterns allow links to matklad.github.io, which it cites.
- §0.7: a public repository may name a vendor where its own code, dependencies or deploy workflow use it, and its
  privacy page names everyone who receives users' personal data and where; planning notes, research and issues still
  do not.
- §7C.6: until gitleaks' default rules catch GitHub's stateless installation tokens (`ghs_APPID_JWT`), every
  repository's `.gitleaks.toml` carries the rule `github-app-installation-token-stateless`, copied from this
  repository's `.gitleaks.toml`, which now has it.
- CI's `gitleaks` job runs the full-history scan from the organisation's shared workflow (pinned by commit SHA)
  instead of its own copy; the check is now `Secret scan / Full history`.
- The leak patterns allow GitHub's noreply address, which GitHub uses as the committer of merge and web-edit commits.
- The leak patterns allow links to five more reviewed public hosts: files.pythonhosted.org and pypi.org, which a
  uv lockfile names, and pythonspeed.com, www.b-list.org and x.com, which the rules cite.
- The leak patterns allow links to fastapi.tiangolo.com, which the application layout rule cites.
- The leak patterns allow links to go.dev, pkg.go.dev, golangci-lint.run, docs.sqlc.dev, openapi-ts.dev and osv.dev,
  which the Go guide cites.
- The Python guide adopts a new feature release from its first bugfix release, once that is 7 days old (rule 4.1).
- §2.5: state assumptions before building, and ask first when a request can be read two ways.
- §6.14: keep each pull request reviewable, one piece of work or one batch of related changes; about 100 changed lines is a good size and 1000 usually too large.
- §2.5: a report keeps apart what was verified, what is inferred and what is assumed.
- §7C.1, §7C.2, §7B.10 and §7B.11: secret scanning, private vulnerability reporting, artifact attestations and attested
  SBOMs are for public repositories only; a transfer with secret scanning on is billed for the month.
- §7C.6: gitleaks scans the staged changes at commit time and the full history on every pull request, from one shared
  reusable workflow; each repository adds rules for its own secret formats. Look at Betterleaks again when its v2 is
  stable.
- The Go guide lets a product already in another language move a part to Go when Go is the right tool and a
  measurement shows the gain; each move is a decision record (rule 1.2).
- §0.8, §6.11 and §7F.2 state their reasons in full: why identifiers stay out of product repositories, the
  throwaway-repository guard for tests that run git, and why PolyForm Strict and not Noncommercial.
- The Python guide shows a feature layout; mirrored test folders get an empty `__init__.py` so mypy strict accepts
  same-named test files (rule 1.6).

## [0.1.0] - 2026-11-08

### Added

- The numbered rules in `STANDARD.md` and the guides for Python, TypeScript and JavaScript, Rust, Dependabot,
  suppressions and documentation.
- CI, link, CodeQL and Scorecard workflows, the Dependabot file, the leak patterns and the commit-time hook.
- CC BY 4.0 for the text and MIT for the workflows and configuration, declared per file with `REUSE.toml`.
