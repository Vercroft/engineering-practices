# The size of a pull request is an aim, and a small team aims at about 2000 lines

Date: 2026-12-26
Status: accepted

## Context

Standard §6.14 allowed a pull request about 1000 lines to review "at most", and about 2000 only in a repository with a
single maintainer ([the record of 2026-11-25](2026-11-25-size-each-commit.md), which this one replaces). Both numbers were
our own. Read as a limit, such a number stops finished work, and splitting that work runs every check again for each
part.

## Decision

We will treat the size as an aim: the pull request states it, and it never stops the work. In a repository with up to five
contributors the aim is up to about 2000 lines to review, in a larger one about 1000. Small related changes go together,
since every pull request costs CI time.

What stays: only lines that need review count (not lock files, other generated files or moved lines); one purpose for each
pull request; each commit is one logical change that reverts cleanly on its own, ideally under about 400 such lines, and is
read on its own; a refactor, a change to secrets or security guards and a change to deployment each stay alone; a reviewer
may ask for a split, with the reason.

Sources, read 2026-12-26:

- Kudrjavets, Nagappan and Rastogi, [arXiv:2203.05045](https://arxiv.org/abs/2203.05045), on 845,316 pull requests: "pull
  request size and composition do not relate to time-to-merge". It measured time, not the faults found.
- Google, [small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html): "There are no hard and fast
  rules about how large is 'too large.'" The reviewer decides, and refactorings go apart.
- SmartBear, [best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/),
  on a Cisco team: "developers should review no more than 200 to 400 lines of code (LOC) at a time". This is about one
  reading, so it sizes the commit, not the pull request.

## Consequences

- Against us: the same Google page calls 100 lines usually reasonable and 1000 usually too large, and warns that authors
  underestimate how large a change looks to a reviewer. Reading commit by commit is our answer, so a large pull request made
  of one huge commit is still wrong.
- A large pull request is harder to take back as a whole. That is why the risky kinds stay alone.
- The 1000, the 2000 and the five contributors are our own decisions; no source gives them.
