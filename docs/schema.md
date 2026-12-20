# Record schema

`regllm/schema.py` is the single source of truth. Both kinds of row are written
as JSON Lines.

## Provision

| Field | Required | Meaning |
| --- | --- | --- |
| `jurisdiction` | yes | Upper-case code: `US`, `EU`, `UK`, `SG`, ... |
| `regulator` | yes | Issuing body, for example `SEC` |
| `instrument` | yes | Instrument the provision belongs to, for example `17 CFR Part 240` |
| `provision_id` | yes | Citation, for example `17 CFR 240.10b-5`; used as the key everywhere |
| `title` | yes | Heading of the provision |
| `text` / `text_ref` | one of them | Provision text, or a path to it relative to the source file |
| `source_url` | yes | Official source page |
| `source_licence` | yes | Licence or status of the source text |
| `retrieved_at` | no | When the text was fetched (ISO 8601) |
| `position` | no | Redistribution position: `ships`, `fetch-for-user` or `user-files` (default `user-files`); see [legal-positions.md](legal-positions.md) |
| `language` | no | ISO 639-1 code of the text (`en`, `ar`, `pt`, `ja`); `null` if not recorded |
| `translation` | no | `true` if the text translates an authoritative text in another language (English versions of UAE and Saudi laws), `false` if it is the authoritative text, `null` if unknown |

## Record

| Field | Meaning |
| --- | --- |
| `id` | Deterministic id derived from task, citations, prompt and answer |
| `task` | `qa`, `compliance_check`, `scenario`, `definition` or `comparison` |
| `messages` | Chat-format prompt (`system` and `user` turns; the last is `user`) |
| `reference` | Reference answer for training or grading |
| `citations` | Provision ids the record is grounded in (at least one) |
| `provenance` | `provision_id -> sha256:<hex>` of the whitespace-normalised source text |
| `split` | `train` or `eval`; assigned per provision so eval provisions never appear in train |
| `generator` | `template` or `llm:<model>` |
| `difficulty` | Optional integer 1 to 5 |
| `metadata` | Template name and version, jurisdiction, regulator, source URLs, `position`, and `language` / `translation` when the cited provisions record them |
| `schema_version` | Currently `1` |
