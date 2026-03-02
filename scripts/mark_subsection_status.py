#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "content.json"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 scripts/mark_subsection_status.py <content_id> <draft|published|closed>")

    content_id = sys.argv[1]
    status = sys.argv[2]
    if status not in {"draft", "published", "closed"}:
        raise SystemExit("status must be one of: draft, published, closed")

    rows = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    matched = None
    for row in rows:
        if row["id"] == content_id:
            row["status"] = status
            matched = row
            break

    if not matched:
        raise SystemExit(f"Unknown content_id: {content_id}")

    DATA_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    section_path = ROOT / "content" / matched["section_id"] / matched["id"] / "agent.json"
    agent = json.loads(section_path.read_text(encoding="utf-8"))
    agent["status"] = status
    section_path.write_text(json.dumps(agent, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: updated {content_id} to status={status}")


if __name__ == "__main__":
    main()
