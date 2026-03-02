# brand-knowledge

Use this skill when an assistant needs machine-readable access to this personal-brand knowledge base.

## Purpose
- Retrieve section and subsection insights consistently.
- Keep agent outputs aligned with canonical content IDs.
- Provide structured data for generation, repurposing, and API responses.

## Primary Tool Surface
- MCP tool: `list_sections`
- MCP tool: `list_subsections`
- MCP tool: `get_subsection`
- MCP tool: `search_insights`
- MCP tool: `get_brand_positioning`
- MCP tool: `get_latest_updates`

## Rules
1. Always refer to `content_id` and `section_id` from canonical datasets.
2. Prefer `canonical_url` links for citations.
3. Preserve bilingual metadata (`zh`, `en`) when generating downstream assets.
4. Respect `agent_meta.access_tier` for access decisions.
