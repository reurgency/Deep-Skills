# Situational check - live-data mutation

Fired because the diff adds or changes a schema migration, a backfill, or code that bulk-mutates persisted data. These changes fail in ways no test suite against an empty fixture database shows: the migration that can't be rolled back, the one that dies halfway and can't be re-run, the destructive drop with no way back, the backfill that locks a hot table for an hour - and the job that rewrites real rows on its first run with nobody having looked at what it would do. Run every hunt below; each finding needs evidence (path:line, the statement, the call).

## The chain to trace

```
migration / job entry point → the statements or ORM calls it issues
  → the rows/columns they touch on a real store (existing data, not the fixture)
  → the rollback path (down migration, backup, expand-contract step)
  → the enable path (flag, schedule, boot hook) that makes it run against live data
```

## Hunts

- **Up without down.** A migration that defines the forward change and no reverse - an empty or missing `down`, a `down` that throws "irreversible" with no stated reason, or a framework that needs an explicit reverse for this operation (a raw-SQL `migrate` block, a data migration) and gets none. Cite the migration file and the missing or no-op reverse. A deliberately irreversible migration is acceptable only when the diff says so **and** names its backup or forward-fix path.
- **Non-idempotent / non-resumable migration.** Would a second run - after a crash halfway, a retried deploy, or a re-run on a store where it partly applied - fail or double-apply? Look for `ADD COLUMN` / `CREATE INDEX` / `CREATE TABLE` without an existence guard where the framework doesn't track it, `INSERT` of seed rows with no conflict handling, `UPDATE ... SET x = x + 1`-style increments, and multi-statement data migrations with no transaction or checkpoint. Name the statement and what a second run does to it.
- **Destructive change with no way back.** `DROP TABLE` / `DROP COLUMN` / `TRUNCATE`, a column type narrowing, or a rename that breaks the running code's reads - in the same release as the code that stops using it. Look for an expand-contract path (add new → dual-write/backfill → switch reads → drop old in a later release) or a stated backup. A drop shipped together with the code change that makes it safe is a finding: during a rolling deploy the old code still reads the dropped column.
- **Unbounded backfill in one transaction.** An `UPDATE` / `DELETE` / ORM bulk call with no `WHERE` bound, batch size, or pagination over a table of real size - one long transaction holds locks, bloats the log, and can't be resumed when it times out. Cite the call and the absent batching; check whether the job records progress so a restart continues rather than starts over.
- **Existing data the code doesn't expect.** NOT NULL added to a column that already holds nulls, a unique constraint over existing duplicates, an enum narrowed below values already stored, a default that applies to new rows only while the code assumes it for old ones. Pin the concrete existing value and what the migration or the new reader does with it (the `frozen-state-probe` method).
- **No dark launch, no dry-run.** A handler, job, or script that mutates a live store must ship **behind an off-by-default flag** with a **dry-run mode that logs what it would change** (which rows, which values, how many) without writing - and reading that dry-run output on real data is the go/no-go for enabling it. Flag its absence as a finding with evidence: the mutating call (path:line), the enable path that runs it unconditionally (a boot hook, an unguarded schedule, a default-on flag), and the missing dry-run branch. A dry-run that writes anyway, or logs only a count without what would change, does not satisfy the rule - say which. Schema migrations run by the framework's own migrate step are exempt from the flag rule (the hunts above cover them); data-mutating jobs and handlers are not.

## Escalate to a live check

Static review cannot see the real store. When the diff ships a dry-run mode, the strongest evidence is its output on real (or production-shaped) data - name it in the finding's recommendation as the go/no-go, and do not run any mutating path yourself. When the migration or job can be exercised against a disposable copy, recommend running it twice (idempotency) and running its `down` (reversibility).
