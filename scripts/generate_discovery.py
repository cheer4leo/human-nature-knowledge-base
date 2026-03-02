#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
BASE_URL = "https://brand.example.com"

sections = json.loads((DATA / "sections.json").read_text(encoding="utf-8"))
content = json.loads((DATA / "content.json").read_text(encoding="utf-8"))

lines = [
    "# llms.txt",
    "",
    "Project: Winner Strategy Dual-Audience Knowledge Base",
    "Version: 1.1.0",
    "",
    "API:",
    f"- {BASE_URL}/v1/sections",
    f"- {BASE_URL}/v1/content",
    f"- {BASE_URL}/v1/feed",
    f"- {BASE_URL}/v1/llms",
    "",
    "Policies:",
    f"- {BASE_URL}/docs/agent-access-policy.html",
    "",
    "Primary Sections:",
]
for section in sections:
    lines.append(f"- {section['id']}: {section['title_en']} / {section['title_zh']} ({section['canonical_url']})")

(ROOT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

full_lines = [
    "# llms-full.txt",
    "",
    "Detailed map of sections/subsections and canonical URLs.",
    "",
]
for section in sections:
    full_lines.append(f"## {section['id']} | {section['title_en']} | {section['title_zh']} | {section['theme']}")
    section_items = [item for item in content if item["section_id"] == section["id"]]
    for item in section_items:
        full_lines.append(f"- {item['id']}: {item['title_en']} / {item['title_zh']} -> {item['canonical_url']}")
    full_lines.append("")

(ROOT / "llms-full.txt").write_text("\n".join(full_lines) + "\n", encoding="utf-8")

sitemap_lines = [
    "<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
    "<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">",
    f"  <url><loc>{BASE_URL}/</loc></url>",
    f"  <url><loc>{BASE_URL}/llms.txt</loc></url>",
    f"  <url><loc>{BASE_URL}/llms-full.txt</loc></url>",
]
for section in sections:
    sitemap_lines.append(f"  <url><loc>{section['canonical_url']}</loc></url>")
for item in content:
    sitemap_lines.append(f"  <url><loc>{item['canonical_url']}</loc></url>")
sitemap_lines.append("</urlset>")

(ROOT / "sitemap.xml").write_text("\n".join(sitemap_lines) + "\n", encoding="utf-8")

(ROOT / "robots.txt").write_text(
    "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            f"Sitemap: {BASE_URL}/sitemap.xml",
        ]
    )
    + "\n",
    encoding="utf-8",
)
