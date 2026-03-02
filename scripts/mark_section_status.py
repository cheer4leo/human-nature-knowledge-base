#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS_PATH = ROOT / "data" / "sections.json"
CONTENT_PATH = ROOT / "data" / "content.json"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 scripts/mark_section_status.py <section_id> <draft|published|closed>")

    section_id = sys.argv[1]
    status = sys.argv[2]
    if status not in {"draft", "published", "closed"}:
        raise SystemExit("status must be one of: draft, published, closed")

    sections = json.loads(SECTIONS_PATH.read_text(encoding="utf-8"))
    content = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))

    section = next((s for s in sections if s["id"] == section_id), None)
    if not section:
        raise SystemExit(f"Unknown section_id: {section_id}")

    if status == "closed":
        remaining = [c["id"] for c in content if c["section_id"] == section_id and c["status"] != "published"]
        if remaining:
            raise SystemExit(
                "Cannot close section: not all subsections are published. Remaining: " + ", ".join(remaining)
            )

    section["status"] = status
    SECTIONS_PATH.write_text(json.dumps(sections, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    section_file = ROOT / "content" / section_id / "section.json"
    section_file.write_text(json.dumps(section, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: updated {section_id} to status={status}")


if __name__ == "__main__":
    main()
