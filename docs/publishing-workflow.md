# Section-Driven Publishing Workflow

## Subsection Lifecycle

1. Open one subsection in `content/<section>/<subsection>/`.
2. Replace draft sections with your personal stories and contrarian nuance.
3. Keep `agent.json` aligned with final claims/actions/tags.
4. Run:
   - `python3 scripts/validate_content.py`
   - `python3 scripts/lint_content_quality.py`
5. Mark subsection status `draft -> published`.
6. Commit exactly one subsection per commit.

## Section Closeout Gate

A section can move to `closed` only when:

1. All subsection entries in that section are `published`.
2. Section-level assets are complete (flagship + masterclass + case + deep-dives + amplification shorts).
3. QA scripts pass.

## Data Integrity Rules

1. Every subsection must keep English-primary + full Chinese counterpart.
2. Every claim must have a confidence object with rationale.
3. API payloads must include `version`, `updated_at`, and `canonical_url`.
4. Content IDs remain stable across drafts and published versions.
