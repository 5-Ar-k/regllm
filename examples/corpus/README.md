# Example corpus

Short provisions of US federal regulation, used by the tests and by CI to run
`regllm build` end to end. US federal regulations are works of the US
government and are in the public domain.

The text was fetched from the eCFR API with regllm's own `ecfr` adapter and
checked against the live API on the `retrieved_at` date in each file. Two
files are excerpts: `12 CFR 1005.2` keeps paragraphs (a)(1), (e) and (m), and
`17 CFR 240.14a-9(a)` keeps paragraph (a). The eCFR is not the official legal
edition; the `source_url` in each file points to the eCFR page for the date the
text was current as of. Do not rely on these files for legal purposes.

Each file is markdown with YAML front matter carrying the provision metadata
(`jurisdiction`, `regulator`, `instrument`, `provision_id`, `title`,
`source_url`, `source_licence`, `retrieved_at`); the body is the provision
text.

To fetch the same sections yourself:

```sh
regllm fetch --source ecfr -o corpus/ \
  --select title=17,section=240.10b-5 \
  --select title=17,section=240.14a-9 \
  --select title=12,section=1005.2 \
  --select title=31,section=1010.311 \
  --select title=31,section=1010.313
```
