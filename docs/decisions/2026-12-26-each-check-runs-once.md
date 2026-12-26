# Each check runs once, and the reviewer tries only the changed part

Date: 2026-12-26
Status: accepted

## Context

Standard §4 said how to test and §5 who reviews, but nothing said who runs which check. The same suite could run several
times on the same code, by the author, by CI and by the reviewer, and tell nothing new. Nothing said either how a
reviewer can trust a test whose author also wrote the code.

## Decision

We will run the whole suite once by the author, on the finished code, and once in CI, on the exact head (§4.9). The
reviewer reads every changed line, tries only the changed part by its risk, and says what was tried, only read and
tried by nobody (§5.4). A check is written so that it can really fail (§4.8). The how, the other side and every source
are in [code-review.md](../code-review.md).

- **For it:** Apache DataFusion tells reviewers "There is normally no need to rerun locally any tests that CI has
  already run" ([guide](https://datafusion.apache.org/contributor-guide/pr_review.html)). Google's guide asks for
  every line, and makes trying the change optional ([what to look
  for](https://google.github.io/eng-practices/review/reviewer/looking-for.html)). Both read 2026-12-26.
- **Against it:** Python, Bitcoin Core, GitLab and others ask a reviewer to run the code or its tests. We keep the
  part that finds new faults, trying the change, and drop the second run of what CI already ran.
- **Failed checks:** we will not run a failed check again until it passes, because the fault can be in the code. Teams
  with very many tests do retry, and then record the result; a small suite does not need that.

## Consequences

- The rule rests on a CI that runs the whole suite. Where CI runs less, someone runs the rest.
- A fault that shows only on the reviewer's machine is found later. CI on another system or version is not a repeat,
  so a repository that needs it adds it there.
- Finding the cause of a failure takes longer than a second run.
- The rows of risk in the page are our own choice; no source gives them.
