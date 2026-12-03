# velqumi-brief-quality-gate

A deterministic quality gate for AI-generated intelligence briefs. It checks that
every claim in a generated brief is traceable to a source document before the
brief is allowed to ship.

Built by Siva Dheeraj as a public engineering sample. Not affiliated with or
endorsed by Velqumi. All fixtures are synthetic and written for this repo.

## What it checks

1. **Schema** — the brief carries every required field (`title`, `summary`,
   `claims`, `sources`) and each claim has `text` and `citations`.
2. **Citation coverage** — every claim cites at least one source, and every
   cited source id exists in `sources`.
3. **Number grounding** — every number in a claim appears in at least one of
   its cited source documents (catches invented figures).
4. **Quote grounding** — quoted spans in a claim must appear verbatim in a
   cited source.

A brief passes only when all four checks pass for every claim.

## Run

```
python brief_check.py fixtures/brief_pass.json fixtures/sources.json
python brief_check.py fixtures/brief_fail.json fixtures/sources.json
python tests.py
```

`tests.py` runs 12 checks across the passing and failing fixtures and prints
PASS/FAIL per check.
