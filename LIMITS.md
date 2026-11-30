# Limits — read before quoting any number

1. **The claims were produced by this tool's own phase A**, not by an agent transcript. Phase A runs
   first and its output is frozen and hashed before phase B starts, so the verifier cannot see the
   truth, but a hostile reader is right to say "you generated the claims too". The next step is to
   take claims from a real tool-call log (see ROADMAP).
2. **The falsification test is controlled.** Lies are a relative error (±0.5%, minimum 1, never on
   zero), planted at random seed. This measures **detection**, not a field false-success rate.
3. **25 tasks, one database, one day.** No held-out set, no per-category breakdown, no confidence
   intervals. Any percentage from this run is meaningless at company scale.
4. **The chain proves order and immutability between records**, plus a signed head and a sealed
   count (so truncation is detectable). It does **not** prove authorship or that the database
   content is true — it proves that these claims and these observations were recorded together and
   not altered afterwards.
5. **Read-only is enforced twice**: a `SELECT`/`WITH` guard that rejects `;`, comments and DDL/DML
   tokens, and a login with `db_datareader` only (recorded in every receipt). It was run against a
   historical test copy, not production.
6. **The artifacts name the real system.** `REPORT_v2.md`, `receipts_mp2024.jsonl` and the filenames
   carry the internal host (`WIN-K1RINMRQFL0`), the database name (`mp2024`), the read-only login
   (`audit_ro`) and aggregate row counts from the ERP (for example the customer table). This
   repository is **private** for that reason; it must not be published as-is. A publishable version
   needs the artifacts regenerated against a disposable database with neutral names — the receipts
   cannot simply be edited, because their hashes and the chain head would break.
   The scripts no longer default to an internal host: `AUDIT_SQL_HOST`, `GAMA_SQL_ADMIN_ENV`,
   `AUDIT_SQL_DB` and `AUDIT_SIGN_KEY` are required and the tool exits with a clear message.
