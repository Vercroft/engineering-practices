# A small CI for a private repository, and one page for a new one

Date: 2026-12-30
Status: accepted

## Context

The rules described CI for a public repository, where minutes are free and GitHub can require a check: many jobs, a gate,
a run after each merge, a daily re-run. On a private repository each job bills, and "GitHub rounds the minutes and partial
minutes each job uses up to the nearest whole minute" [1].

A private repository of ours copied that CI. One merged pull request billed 17 minutes: 10 before the merge and 7 after
it. The run after the merge found nothing new, because all 39 merges of a month put exactly the branch's files on the
default branch. A smaller CI there bills 4 minutes, or 5 when the slower of its two jobs passes two minutes, but it needed
six exceptions to these rules. No page told the next repository what to do.

## Decision

- We will give such a repository [its own CI](../required-checks.md#a-private-repository-where-every-job-bills): as few jobs
  as bill the least, on pull requests only, and no gate: each job is required by its name where GitHub can require
  checks (standard §4.6).
- We will start every repository from [one page](../new-repository.md) that first asks which kind it is.
- We will bring a new rule to an existing repository with its next change to that part, not with a pull request of its
  own (standard §1.9). So a new rule puts no old repository at fault.
- We will check messages by one script before a commit leaves the machine and again in CI (standard §6.8).

## Options left out

| Option | Why not |
|---|---|
| Make the repository public to save minutes | Its history would show every old secret and name (standard §0.6) |
| One job for everything, always | No cheaper once the sum passes the next minute, and slower to answer |
| A shorter run after an edit of the title | Under the same name, its green result could cover a red test |
| `paths` on a required check | A workflow skipped by its paths stays "Pending" and blocks the pull request [2] |
| A gate that nobody enforces | It bills a minute and stops no merge |
| A runner of our own | One more machine to keep safe, for minutes that now fit |

## The other side: keep the run after the merge

- A cache made by a pull request can be restored only by that pull request [3]. Without a run on the default branch, no
  pull request finds a warm cache there. A repository whose installs are slow should measure this first.
- One project's maintainer wanted the "admittedly slightly redundant" check, to see that the main branch passes [4]. Another
  project dropped it, since its pull requests had run the same checks [5]. Both are single projects, not common practice.

Where minutes are free, we therefore let the run stay (standard §4.9).

## Consequences

- **Two green branches can clash together.** Where GitHub cannot require an up-to-date branch, only the maintainer's look
  prevents it. With "Always suggest updating pull request branches" on, the pull request page offers the update when the
  branch is behind [6]. It offers it and does not force it.
- Where GitHub can require nothing, a red pull request can be merged.
- Each edit of a title or text bills the whole run again, where a check reads them. A project that had this problem
  proposed to drop `edited` [7]; that is right where no check reads the text.
- A broken local link gets in when somebody edits on GitHub or skips the hook.
- A young security fix stays red until a maintainer runs its check again.
- The default branch has no result of its own, so the README has no CI badge.
- pre-commit checks only one branch of a push, and a newer tool has the same limit [8]. CI reads the others.

## Sources (read 2026-12-30)

- [1] GitHub, [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing)
- [2] GitHub, [required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
- [3] GitHub, [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)
- [4] Community, [frontscope, discussion 213](https://github.com/numberscope/frontscope/discussions/213) (2022)
- [5] Community, [command_line_boss, pull request 21](https://github.com/main-branch/command_line_boss/pull/21) (2025)
- [6] GitHub, [suggestions to update a branch](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-suggestions-to-update-pull-request-branches);
  it names no plan
- [7] Community, [test-python-project, issue 472](https://github.com/lfreleng-actions/test-python-project/issues/472) (2026)
- [8] pre-commit 4.7.0, [`hook_impl.py`](https://github.com/pre-commit/pre-commit/blob/v4.7.0/pre_commit/commands/hook_impl.py);
  community, [prek, issue 2842](https://github.com/j178/prek/issues/2842) (2026)
- The minutes and the merges: our own count
