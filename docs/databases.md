# Changing a database that a server uses

How to do what standard §14 asks: change the schema without stopping the product or losing the way back. The rules fit
any language and any database; the examples are for Alembic and Postgres. "Our own" marks what no source gives.

Everything under "Without it" and every example was tried on 2026-12-29 with Postgres 18.6, Alembic 1.20.1, SQLAlchemy
2.1.9, psycopg 3.3.9, Squawk 2.76.0, Docker Compose 2.40.3 and a reverse proxy that reads container labels. Try
yours on a throwaway database.

## In short

- The deploy migrates first, as its own step. Only when that worked does it replace the server.
- The old code meets the new schema at every deploy and at every rollback. Write each migration for both.
- A migration gives up quickly when a table is busy, and is tried again.
- A merged migration file stays, also when its code is reverted.

## A step of its own, which can fail (§14.1, §14.2)

**Why.** Atlas asks for "a discrete step in the deployment pipeline, preceding application version changes", and: "If a
migration fails, the whole deployment pipeline should halt" [ATLAS]. A server that migrates at start also does so at
every restart, and in every copy at once [PYSPEED].

**Without it.** The migration ran when the server started, and failed. The old container was already gone, the new one
restarted without end, and `docker compose up -d` still ended with exit 0.

**Try it.** Deploy a migration that fails: the deploy ends with an error, and the old version still answers.

```sh
set -eu
docker compose build api migrate
docker rm app-migrate 2>/dev/null || true  # an ended one only: without -f a running one stays
docker compose run --rm -T --no-deps --name app-migrate migrate
docker compose up -d api
```

**Trap: the labels.** `docker compose run` gives its container the labels of the service. Run as
`docker compose run api ...`, the migration got the labels for the reverse proxy too, and the proxy sent it every
second request: 10 of 20 answered 502. Give the migration a service of its own, without those labels:

```yaml
  migrate:
    build: .
    profiles: [migrate]  # "up" does not start it
    init: true           # passes on the signal of "docker stop"
    command: ["alembic", "upgrade", "head"]
```

## Old and new code on one schema (§14.3)

**Why.** The old version serves while the migration runs and until it is replaced, and again after a rollback. The
pattern is called expand and contract [PARALLEL]. GitLab: "Removing columns is tricky because running GitLab processes
expect these columns to exist" [GITLAB].

**Without it.** After a rename, the old code's next insert failed: `column "old_name" of relation "job" does not exist`.

**Try it.** Run the old version's tests on the migrated database.

| Change | This release | A later release |
|---|---|---|
| Drop a column | The code stops using it. If it is `NOT NULL` without a default, drop the `NOT NULL` first, or the new code cannot insert | Drop it |
| Rename a column | Add the new one, write both, copy the old rows in small parts, then read the new one | Drop the old one |
| Add a required column | Give it a constant default, or the old code cannot insert | |

## Limits and retries (§14.4, §14.5)

**Why.** Postgres waits for a lock without end by default [LIMITS], and while an `ALTER TABLE` waits, later queries on
the table wait behind it. With one transaction for each migration, those before a failed one stay applied.

**Without it.** One open transaction had read the table. An `ALTER TABLE` waited for it, and a plain `SELECT` that came
after was stopped too.

**Try it.** Hold a lock in a second session (`BEGIN; SELECT * FROM job;`) and migrate. It must say that a lock was busy
and finish once you commit. Then try a migration with a wrong table name: it must stop at once.

This `env.py` holds the limits, the retries and the lock for one run at a time (§14.9):

```python
"""Alembic's environment: one run at a time, short limits, a busy lock tried again."""

import os
import time

from alembic import context
from sqlalchemy import create_engine, pool, text
from sqlalchemy.exc import OperationalError

# The last one ends a statement within 5 seconds after its client is gone.
LIMITS = "-c lock_timeout=5s -c statement_timeout=30s -c client_connection_check_interval=5s"
PAUSES = (5, 10, 20, 40)  # seconds between the attempts
LAST_START = 120  # seconds: no attempt starts later
RUN_LOCK = 140009  # any fixed number that nothing else in this database uses


def migrate() -> None:
    engine = create_engine(
        os.environ["DATABASE_URL"],
        poolclass=pool.NullPool,
        connect_args={"connect_timeout": 5, "options": LIMITS},
    )
    with engine.connect() as connection:
        alone = connection.scalar(text(f"SELECT pg_try_advisory_lock({RUN_LOCK})"))
        connection.commit()  # or Alembic finds an open transaction and commits nothing
        if not alone:
            raise SystemExit("Another migration run is still going. Nothing was changed.")
        context.configure(connection=connection, transaction_per_migration=True)
        with context.begin_transaction():
            context.run_migrations()


started = time.monotonic()
for pause in (*PAUSES, None):
    try:
        migrate()
        break
    except OperationalError as error:
        busy = getattr(error.orig, "sqlstate", None) == "55P03"  # lock_not_available
        if not busy or pause is None or time.monotonic() - started + pause > LAST_START:
            raise
        print(f"A lock was busy. Next attempt in {pause} seconds.", flush=True)
        time.sleep(pause)
```

The numbers are our own; Squawk's guide suggests 1 second for the lock and 5 for the statement [SQUAWK]. Connect to
Postgres itself: a pooler between them may drop the options and the lock.

**Trap: any statement before Alembic's own transaction opens one.** Without the `connection.commit()` above, or with a
`SET lock_timeout` in its place, `upgrade head` ended with exit 0, and no table was there: everything was rolled back.

**Trap: a concurrent index build fails under the short limit although nothing is wrong.** It waits for every older
transaction that could use the index [INDEX]. An insert not yet committed in a small table was enough: `canceling
statement due to lock timeout`. The failed build leaves an invalid index, and `IF NOT EXISTS` then reports success and
keeps it invalid. So give the build longer limits, and drop first:

```python
"""The longer limits of a concurrent index build."""

from collections.abc import Generator
from contextlib import contextmanager

from alembic import op


@contextmanager
def concurrent_index() -> Generator[None]:
    with op.get_context().autocommit_block():  # commits what the migration did before
        op.execute("SET lock_timeout = '5min'")
        op.execute("SET statement_timeout = '30min'")
        yield
        op.execute("RESET lock_timeout")  # back to the connection's own limits
        op.execute("RESET statement_timeout")
```

```python
def upgrade() -> None:
    with concurrent_index():
        op.drop_index("ix_job_run_id", "job", if_exists=True, postgresql_concurrently=True)
        op.create_index("ix_job_run_id", "job", ["run_id"], postgresql_concurrently=True)
```

Such a migration holds its index and nothing else: the block commits what came before it [ALEMBIC].

**Trap: `VALIDATE` in the transaction of `NOT VALID` keeps the lock.** A lock is held until the transaction ends
[LOCKS]. With both in one transaction, no row could be written in either table until the commit; with a `CHECK`, not even
read. In two migrations, writes went on during the validation:

```python
op.create_foreign_key("fk_job_x", "job", "account", ["x"], ["id"], postgresql_not_valid=True)
```

```python
op.execute("ALTER TABLE job VALIDATE CONSTRAINT fk_job_x")  # in the next migration
```

## A merged migration stays (§14.6)

**Why.** The database records only the number of its last migration, not its content.

**Without it.** A database had run 045, and its file was deleted.

- A new 045 was skipped in silence, with exit 0. Its table never came.
- An 046 on top of 044 stopped every deploy: `Can't locate revision identified by '045'`.

**Try it.** On a branch, rename, delete and edit a merged migration: CI refuses each.

Revert a merge, but keep its migration files:

```sh
git revert --no-commit -m 1 <merge>
git checkout <merge> -- versions
git commit
```

The check, for a checkout with full history (`fetch-depth: 0`):

```python
"""Refuse a change to a migration that the main branch already has."""

import hashlib
import subprocess
import sys

FOLDER = "versions"
# file: (SHA-256 of the exact new content, why). Only for one that never completed in production.
REVIEWED: dict[str, tuple[str, str]] = {}


def git(*arguments: str) -> bytes:
    return subprocess.run(["git", *arguments], check=True, capture_output=True).stdout


changed = git(
    "diff", "--no-renames", "--diff-filter=DMT", "--name-status", "origin/main...HEAD", "--", FOLDER
)
refused = []
for line in changed.decode().splitlines():
    status, path = line.split("\t", 1)
    allowed, _ = REVIEWED.get(path, ("", ""))
    if status != "M" or hashlib.sha256(git("show", f"HEAD:{path}")).hexdigest() != allowed:
        refused.append(line)
if refused:
    sys.exit("The main branch already has these migrations. Add a new one:\n" + "\n".join(refused))
```

Before you list an edit, look in production: its number is below this migration, and nothing the migration makes is
there. One that failed inside a concurrent block can be half done.

## A rollback, and a server that starts (§14.7, §14.8)

**Why.** A rollback takes back the code and not the schema, so the older code meets a newer database.

**Without it.** With the older code, `alembic upgrade head` failed: `Can't locate revision identified by '003'`. So an
old image that migrates at start does not come up after a later migration.

**Try it.** Migrate, then start the version before: it serves. Start the new version on a database that was not
migrated: it stops and says why. Stop the database: the message is another one.

Roll back with the revert above, whose code still knows the newest migration, or start the old image without the
migration step. The server runs this before it starts:

```python
"""Stop the start of the server when the database is behind this code."""

import os

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine


def check_schema() -> None:
    script = ScriptDirectory.from_config(Config("alembic.ini"))
    code = script.get_current_head()
    engine = create_engine(os.environ["DATABASE_URL"], connect_args={"connect_timeout": 5})
    with engine.connect() as connection:  # unreachable: this raises, with its own message
        database = MigrationContext.configure(connection).get_current_revision()
    if database == code:
        return
    if database is None or database in {known.revision for known in script.walk_revisions()}:
        raise SystemExit(f"The database ({database}) is behind this code ({code}). Migrate first.")
    print(f"The database ({database}) is not known to this code ({code}): it should be newer.")


if __name__ == "__main__":
    check_schema()
```

Older code cannot tell a newer database from a foreign one. With numbers that only go up (045, 046) it can compare them.

## One run at a time (§14.9)

**Why.** A concurrency group in CI ends with the job. The container that the job started does not.

**Without it.** A job was cancelled as GitHub does it: SIGINT, SIGTERM, then a kill [CANCEL]. The container of
`docker compose run` went on, also when Compose itself got one of these signals.

**Try it.** Start a slow migration, kill the job, and deploy again at once. The second run must refuse.

Two locks, because each covers a gap of the other:

- The fixed `--name` in the deploy step: Docker refuses a second container with that name.
- `pg_try_advisory_lock` in `env.py`: it also stops a run by hand or from another machine, and Postgres frees it when
  the connection ends. After a kill, Postgres first finished the running statement;
  `client_connection_check_interval` in `LIMITS` ends it within seconds.

Never the waiting form, `pg_advisory_lock`: a second run that waited there and a concurrent index build waited for each
other, and Postgres stopped one with `deadlock detected`. Flyway had the same fault [FLYWAY].

## A check that reads the SQL (§14.10)

**Why.** The test database is almost empty, so a migration that locks a large table for minutes in production passes
there.

**Without it.** Only a reviewer would see a plain `CREATE INDEX`, which stops every write to its table until it is built.

**Try it.** Plant each of these in a migration. Squawk [SQUAWK] reported the first five and passed the safe forms on this
page:

| Planted | Rule that reports it |
|---|---|
| `CREATE INDEX` without `CONCURRENTLY` | `require-concurrent-index-creation` |
| A foreign key without `NOT VALID` | `adding-foreign-key-constraint` |
| Another column type | `changing-column-type` |
| A dropped or renamed column | `ban-drop-column`, `renaming-column` |
| A required column without a default | `adding-required-field` |
| `UPDATE` of a whole table | none: a reviewer looks for it |

A working example is Burnbird's
[test](https://github.com/Vercroft/burnbird/blob/main/tests/test_migration_safety.py) with its
[page](https://github.com/Vercroft/burnbird/blob/main/docs/write-a-migration.md). It renders each new migration to SQL
without a database, reads it with a fixed list of Squawk's rules, and wants a reason for each exception. Squawk says
itself: "A migration that passes Squawk's lint is not automatically safe to run." The limits stay.

## When it goes wrong

| What you see | What to do |
|---|---|
| The lock was busy at every attempt | Nothing is broken. Find the long transaction in `pg_stat_activity`, then deploy again |
| A migration is wrong and never completed | Edit its file, with a listed exception (§14.6). A new migration cannot help: the wrong one runs first |
| A migration completed and was wrong | A new migration that corrects it |
| "Another migration run is still going" | Wait for it, or `docker stop` its container: its open transaction is rolled back |

## What is not settled

- **Migrating at start.** Vercel's guide calls it acceptable "in a controlled setting", and prefers "a controlled
  migration step" for production [VERCEL]. Atlas: it "may work for simple use-cases" [ATLAS]. We allow it in
  development only.
- **The last attempt.** GitLab tries 50 times and then once without a lock limit [GITLAB-STYLE]. We stop instead, because
  the old version still serves.

## Sources (read 2026-12-29)

- PostgreSQL: [LIMITS] [lock_timeout, statement_timeout](https://www.postgresql.org/docs/current/runtime-config-client.html),
  [client_connection_check_interval](https://www.postgresql.org/docs/current/runtime-config-connection.html), [LOCKS]
  [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html), [INDEX]
  [building indexes concurrently](https://www.postgresql.org/docs/current/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY),
  [ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html),
  [error codes](https://www.postgresql.org/docs/current/errcodes-appendix.html)
- [ALEMBIC] Alembic, [autocommit_block and transaction_per_migration](https://alembic.sqlalchemy.org/en/latest/api/runtime.html):
  "the database transaction preceding the block is unconditionally committed"
- Docker, [compose run](https://docs.docker.com/reference/cli/docker/compose/run/), which does not say that the service's
  labels are copied; the trial showed it
- [CANCEL] GitHub, [workflow cancellation](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation)
- Projects and tools: [GITLAB] [avoiding downtime](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/),
  [GITLAB-STYLE] [migration style guide](https://docs.gitlab.com/development/migration_style_guide/), [SQUAWK]
  [safe migrations](https://squawkhq.com/docs/safe_migrations), [ATLAS]
  [deploying migrations](https://atlasgo.io/guides/deploying/intro), [FLYWAY]
  [issue 1654](https://github.com/flyway/flyway/issues/1654) (2017)
- Articles: [PARALLEL] [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html), [PYSPEED]
  [migrations at server start](https://pythonspeed.com/articles/schema-migrations-server-startup/),
  [VERCEL] [migrations when a container starts](https://vercel.com/i/database-migrations-container-startup)
