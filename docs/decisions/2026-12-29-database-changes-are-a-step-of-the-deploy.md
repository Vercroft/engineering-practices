# Database changes are a step of the deploy

Date: 2026-12-29
Status: accepted

## Context

The standard said nothing about database changes; only docs/go.md had a line on migrations. The same faults stood in
three products: a server that migrated when it started, migrations without a limit on waiting for a lock, and nothing
that kept a merged migration from being deleted or edited.

## Decision

We will follow the ten rules of standard §14. [databases.md](../databases.md) shows for each what goes wrong without it,
how to try it, and an example. Each was tried on a throwaway database before it was written.

- **For it:** Atlas asks for a step of its own before the new version, and for a halt when it fails
  ([deploying migrations](https://atlasgo.io/guides/deploying/intro), read 2026-12-29). In our trial, a failed migration
  at server start left nothing serving; as its own step, the old version went on.
- **Against it:** a rename takes two releases, and a deploy has one more step. For a small project that can stop for a
  minute, migrating at start is simpler.
- **Not taken:** migrating at start under a lock, which prevents two runs but not an outage; a waiting advisory lock,
  which can deadlock with a concurrent index build; a new tool of our own, since Squawk reads the SQL.

## Consequences

- The rules cover a database that a deployed server uses. An application that keeps a file on its user's computer has no
  deploy, and upgrades that file when it starts.
- A repository with such a database needs a migrate step, limits, a check at start and two checks in CI.
- The limits (5 and 30 seconds, 5 attempts) are our own numbers. A repository may choose others and says why.
