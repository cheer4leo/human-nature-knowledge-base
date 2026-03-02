# MCP Server

This server exposes six tools over MCP stdio:

1. `list_sections`
2. `list_subsections`
3. `get_subsection`
4. `search_insights`
5. `get_brand_positioning`
6. `get_latest_updates`

## Run

```bash
python3 mcp/server.py
```

## Data Sources

- `data/sections.json`
- `data/content.json`
- `data/feed.json`
- `docs/brand-positioning.json`
