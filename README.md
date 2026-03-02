# Dual-Audience Content Platform (English-Primary + Agent-Ready)

This repository implements a section-driven personal-brand publishing system for two audiences:

1. Human surface: `Substack` (canonical), `YouTube`, `X`, `Instagram`, `TikTok`.
2. Agent surface: OpenAPI endpoints, MCP tools, and discovery files (`llms.txt`, `llms-full.txt`).

## Repository Layout

```text
/content
/data
  /blueprint
/docs
/api
/mcp
/schema
/scripts
/skills/brand-knowledge
/worker
llms.txt
llms-full.txt
sitemap.xml
robots.txt
LICENSE
```

## Core Decisions

- English-first content with full Chinese counterpart in each `human.md`.
- 44 subsection drafts generated deterministically from blueprint data.
- API version: `v1.1.0` (routes unchanged, payload fields expanded).
- Access mode: open, licensed under `CC BY-NC-SA 4.0`.

## API Endpoints (v1)

- `GET /v1/sections`
- `GET /v1/sections/{section_id}`
- `GET /v1/content/{content_id}`
- `GET /v1/content?section_id=&q=&lang=`
- `GET /v1/feed?type=&limit=`
- `GET /v1/llms`
- `GET /v1/health`

## Quick Start

1. Generate all section/subsection drafts:
```bash
python3 scripts/generate_drafts.py
```

2. Regenerate discovery files:
```bash
python3 scripts/generate_discovery.py
```

3. Export all-44 overview matrix:
```bash
python3 scripts/export_overview_matrix.py
```

4. Run QA checks:
```bash
python3 scripts/validate_content.py
python3 scripts/lint_content_quality.py
python3 scripts/test_api_contract.py
python3 scripts/test_mcp_contract.py
python3 scripts/test_rate_limit_simulation.py
```

5. Optional edge cache purge on publish:
```bash
./scripts/purge_cache.sh <cloudflare_zone_id> <cloudflare_api_token> https://brand.example.com/v1/content
```

## Publishing Loop (Your Requested Workflow)

Per subsection:
1. Edit `human.md` and `agent.json` with your personal voice and examples.
2. Run QA scripts.
3. Mark status to `published`.
4. Commit one subsection per commit:
   `publish(<content_id>): finalize with creator voice`

Per section:
1. Ensure all subsection statuses are `published`.
2. Mark section to `closed`.
3. Commit section closeout separately.

## Cloudflare Worker Deployment

1. Update `wrangler.toml`:
- `CONTENT_ORIGIN` -> your GitHub raw URL
- `SITE_BASE_URL` -> your production site domain
- KV namespace ID

2. Set secrets:
- `API_KEYS`
- `ADMIN_TOKEN`

3. Deploy:
```bash
wrangler deploy
```
