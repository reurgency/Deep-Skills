# Situational checks - catalog (sparse; read every run)

This is the **only** situational file loaded on every review. Each entry is the front matter for a check whose full body (`references/situational/<id>.md`) is read **only when its Match pattern hits the resolved diff**. Mechanism, matching discipline, and how to author a new entry: `references/situational-checks.md`.

Match patterns are grepped against the diff (chunk files under `--multi-agent`, the raw diff otherwise) by a small script - never an agent. Triggers err toward loading: a false match is cheap, a false miss loses the whole bug class.

---

### file-upload-pipeline
- **Loads when:** the diff touches file upload / ingestion / attachment handling, or routes an uploaded file into a parser or an AI vision/transcription call.
- **Match:** path or content matches `(?i)accept=|multipart|form-?data|multer|busboy|MAX_[A-Z_]*BYTES|TEXT_EXTENSIONS|validateFile|toVisionMimeType|encodeImageForRequest|pdf-?parse|pdfjs|readIntakeText|uploadedSpec|transcrib`
- **Attaches to:** `last-mile`, `seam-trace`
- **Catches:** advertised-but-unparsed formats (the `accept` list offers a type the read path silently drops or 500s on), single-unsupported-format submit → empty assembly → 500, vision/transcription payload shape vs the external harness, byte-cap packing/truncation that silently drops files.

### live-data-mutation
- **Loads when:** the diff adds or changes a schema migration, a backfill, or code that bulk-mutates persisted data (a handler, job, or script writing to a live store).
- **Match:** path or content matches `(?i)migrations?/|migrate|alembic|/versions/.*\.py|\bALTER\s+TABLE|\bDROP\s+(TABLE|COLUMN|INDEX)|\bUPDATE\s+\S+\s+SET\b|\bDELETE\s+FROM|(?-i:\bTRUNCATE\s+(TABLE\s+)?\w)|backfill|bulk_?(update|create|write|delete)|update_?many|delete_?many|insert_?many|executemany|\.update_all|\.delete_all|destroy_all|\.destroy\(\s*\{|\.(filter|exclude|all)\(.*\)\.update\(|objects\.update\(|knex\.schema|add_?column|remove_?column|drop_?column|rename_?column|create_?table|drop_?table` (PCRE; `TRUNCATE` is case-sensitive so CSS/string `truncate` doesn't fire)
- **Attaches to:** `diff-scan`, `frozen-state-probe`
- **Catches:** migration up without down, non-idempotent / non-resumable migration, destructive change with no backup or expand-contract path, unbounded backfill in one transaction, live-store mutation shipped with no off-by-default flag and logging dry-run.

<!-- Add new entries above this line, one per surface (payments, timezones, websockets,
     auth, caching, pagination, …). Keep each to ~5 lines - this file is read
     every run. Author the body at references/situational/<id>.md. -->
