#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"
DATA_DIR = ROOT / "data"

REQUIRED_SECTION_KEYS = {
    "id",
    "title",
    "title_en",
    "title_zh",
    "theme",
    "subsection_ids",
    "status",
    "updated_at",
    "canonical_url",
}
REQUIRED_CONTENT_KEYS = {
    "id",
    "section_id",
    "title",
    "title_en",
    "title_zh",
    "audience_angle",
    "summary_en",
    "summary_zh",
    "key_points",
    "claims",
    "claim_confidence",
    "actions",
    "western_parallels",
    "tags",
    "human_assets",
    "agent_meta",
    "status",
    "canonical_url",
}
REQUIRED_FEED_KEYS = {
    "id",
    "content_id",
    "type",
    "published_at",
    "url",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def is_valid_url(value: str) -> bool:
    parsed = urlparse(value)
    return bool(parsed.scheme and parsed.netloc)


def fail(errors: list[str]) -> None:
    for error in errors:
        print(f"ERROR: {error}")
    raise SystemExit(1)


def main() -> None:
    errors: list[str] = []

    sections = load_json(DATA_DIR / "sections.json")
    content = load_json(DATA_DIR / "content.json")
    feed = load_json(DATA_DIR / "feed.json")

    if len(sections) != 5:
        errors.append(f"Expected exactly 5 sections, found {len(sections)}")
    if len(content) != 44:
        errors.append(f"Expected exactly 44 content entries, found {len(content)}")

    sitemap_text = (ROOT / "sitemap.xml").read_text(encoding="utf-8")

    section_ids = set()
    for section in sections:
        missing = REQUIRED_SECTION_KEYS - section.keys()
        if missing:
            errors.append(f"Section {section.get('id')} missing keys: {sorted(missing)}")
        if section.get("id") in section_ids:
            errors.append(f"Duplicate section id: {section.get('id')}")
        section_ids.add(section.get("id"))

        if section.get("status") not in {"draft", "published", "closed"}:
            errors.append(f"Invalid section status: {section.get('id')} -> {section.get('status')}")
        if not isinstance(section.get("subsection_ids"), list) or not section.get("subsection_ids"):
            errors.append(f"Section {section.get('id')} subsection_ids must be non-empty list")
        if not is_valid_url(section.get("canonical_url", "")):
            errors.append(f"Invalid section canonical_url: {section.get('id')}")

    content_ids = set()
    for item in content:
        missing = REQUIRED_CONTENT_KEYS - item.keys()
        if missing:
            errors.append(f"Content {item.get('id')} missing keys: {sorted(missing)}")

        if item.get("id") in content_ids:
            errors.append(f"Duplicate content id: {item.get('id')}")
        content_ids.add(item.get("id"))

        if item.get("section_id") not in section_ids:
            errors.append(f"Content {item.get('id')} unknown section_id: {item.get('section_id')}")

        if item.get("status") not in {"draft", "draft_1", "draft_2", "review", "published", "closed"}:
            errors.append(f"Content {item.get('id')} has invalid status: {item.get('status')}")

        for field in ("title_en", "title_zh", "summary_en", "summary_zh", "audience_angle"):
            if not isinstance(item.get(field), str) or not item.get(field).strip():
                errors.append(f"Content {item.get('id')} has empty {field}")

        for field in ("key_points", "claims", "actions", "western_parallels", "tags", "claim_confidence"):
            values = item.get(field)
            if not isinstance(values, list) or not values:
                errors.append(f"Content {item.get('id')} has empty {field}")

        language = item.get("agent_meta", {}).get("language", [])
        if language != ["en", "zh"]:
            errors.append(f"Content {item.get('id')} must use agent_meta.language ['en','zh'], got {language}")

        if len(item.get("claim_confidence", [])) != len(item.get("claims", [])):
            errors.append(f"Content {item.get('id')} claim_confidence must align 1:1 with claims")

        canonical_url = item.get("canonical_url", "")
        if not is_valid_url(canonical_url):
            errors.append(f"Content {item.get('id')} invalid canonical_url")
        elif canonical_url not in sitemap_text:
            errors.append(f"Content {item.get('id')} canonical_url missing from sitemap.xml")

        section_dir = CONTENT_DIR / item["section_id"] / item["id"]
        if not (section_dir / "human.md").exists():
            errors.append(f"Missing human.md for {item['id']}")
        if not (section_dir / "agent.json").exists():
            errors.append(f"Missing agent.json for {item['id']}")

        human_text = (section_dir / "human.md").read_text(encoding="utf-8")
        required_headings = [
            "## Thesis",
            "## English Narrative",
            "## Western Parallels",
            "## Action Framework",
            "## 中文完整草稿",
            "## Creator Notes",
        ]
        for heading in required_headings:
            if heading not in human_text:
                errors.append(f"{item['id']} human.md missing heading: {heading}")

    for row in feed:
        missing = REQUIRED_FEED_KEYS - row.keys()
        if missing:
            errors.append(f"Feed item {row.get('id')} missing keys: {sorted(missing)}")
        if row.get("content_id") not in content_ids:
            errors.append(f"Feed item {row.get('id')} unknown content_id: {row.get('content_id')}")
        if row.get("type") not in {"article", "video", "short", "update"}:
            errors.append(f"Feed item {row.get('id')} invalid type: {row.get('type')}")
        if row.get("language_priority") != "en-first":
            errors.append(f"Feed item {row.get('id')} language_priority must be en-first")

    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8") if (ROOT / "LICENSE").exists() else ""
    if "CC BY-NC-SA 4.0" not in license_text:
        errors.append("LICENSE must contain CC BY-NC-SA 4.0")

    policy_text = (ROOT / "docs" / "agent-access-policy.md").read_text(encoding="utf-8")
    if "CC BY-NC-SA 4.0" not in policy_text:
        errors.append("docs/agent-access-policy.md must reference CC BY-NC-SA 4.0")

    brand_positioning = (ROOT / "docs" / "brand-positioning.json").read_text(encoding="utf-8").lower()
    if "linkedin" in brand_positioning:
        errors.append("docs/brand-positioning.json must not include linkedin")
    for required_surface in ["substack", "youtube", "x", "instagram", "tiktok"]:
        if required_surface not in brand_positioning:
            errors.append(f"docs/brand-positioning.json missing surface: {required_surface}")

    if errors:
        fail(errors)

    print("OK: content validation passed")


if __name__ == "__main__":
    main()
