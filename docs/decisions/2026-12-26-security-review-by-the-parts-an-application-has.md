# A security review follows the parts an application has

Date: 2026-12-26
Status: accepted

## Context

Standard §7 covers secrets, headers, packages and builds. It said nothing about who may see which record, about opening
an address that came from outside, about signed webhooks or about uploads. In a study of 200 public applications made
with AI tools, faults in who may see and do what were the largest group, 36% of 1,471
([arXiv:2606.23130](https://arxiv.org/abs/2606.23130), read 2026-12-26).

## Decision

We will review an application by the parts it has, with [security-review.md](../security-review.md), before it goes live
and when one of those parts changes (§7.9). Each row says what must hold and how to try it and, where there is one,
names its requirement in OWASP's [ASVS 5.0.0](https://github.com/OWASP/ASVS). One check is always asked for: a second
account that is refused.

- **For it:** ASVS has 345 requirements. A small team reads the rows that fit and does them.
- **Against it:** a shorter list can miss something. The numbers lead to the full text, and an application with a high
  risk uses ASVS itself.
- **Not taken:** a test for every row, which would give many tests that protect nothing (§4.7); and ready-made prompts
  for an AI tool, since in the same study asking for safer code did not end the faults.

## Consequences

- "Not there" and "not checked" are written as two different answers, so a gap stays visible.
- The page follows version 5.0.0. A new version can change the numbers, and then the page is read against it.
- The choice of rows is our own.
