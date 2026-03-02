# Dual-Audience Content Platform

This repository is the canonical content system for:

1. Human distribution: Substack, YouTube, X, Instagram, TikTok.
2. Agent distribution: OpenAPI, MCP tools, `llms.txt`, `llms-full.txt`.

## Canonical Workflow

1. Generate/refresh drafts from blueprint (`scripts/generate_drafts.py`).
2. Edit one subsection at a time in `content/<section>/<subsection>/`.
3. Keep structured metadata synchronized in `agent.json`.
4. Run validation + quality lint + contract tests.
5. Publish and promote from one canonical content ID.

## Core URLs

- API base: `https://api.brand.example.com/v1`
- Discovery index: `/llms.txt`
- Extended discovery: `/llms-full.txt`
- Sitemap: `/sitemap.xml`
