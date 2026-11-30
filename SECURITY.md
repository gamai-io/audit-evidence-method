# Security notes

## This repository is private on purpose

The committed artifacts (`REPORT_v2.md`, `receipts_mp2024.jsonl`, `claims_mp2024.jsonl`) name an
internal SQL host, a database, a read-only login and aggregate ERP row counts. They are a real audit
record, and the hash chain means they cannot be edited without breaking every receipt and the
signed head. Treat the repository as internal.

## Configuration

Nothing is defaulted to an internal host any more. The tool refuses to run without:

| Variable | What it is |
|---|---|
| `AUDIT_SQL_HOST` | the server to audit |
| `GAMA_SQL_ADMIN_ENV` | a KEY=VALUE file with `USER`/`PASS` for the verifying login |
| `AUDIT_SQL_DB` (or `--db`) | the database name |
| `AUDIT_SIGN_KEY` | path to the Ed25519 private key used to sign the receipt head |

Credentials are read from the environment/file, never committed. `read_only_guard()` rejects
anything that is not a single `SELECT`/`WITH`, and the login used for verification should be
`db_datareader` only.

## Publishing

Do not make this repository public without regenerating the artifacts against a disposable database
with neutral names. Report a problem to renato@gamatrade.ba with `[audit-evidence]`.
