#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT = ROOT / "docs" / "overview-matrix.md"


def main() -> None:
    sections = json.loads((DATA_DIR / "sections.json").read_text(encoding="utf-8"))
    content = json.loads((DATA_DIR / "content.json").read_text(encoding="utf-8"))

    lines = [
        "# 44-Subsection Overview Matrix",
        "",
        "| Section | Content ID | English Title | Chinese Title | US Audience Angle | Western Parallels | Status |",
        "|---|---|---|---|---|---|---|",
    ]

    by_section = {s["id"]: s for s in sections}
    for row in content:
        section_name = by_section[row["section_id"]]["title_en"]
        parallels = ", ".join(p["source"] for p in row.get("western_parallels", [])[:3])
        lines.append(
            f"| {section_name} | {row['id']} | {row['title_en']} | {row['title_zh']} | "
            f"{row['audience_angle']} | {parallels} | {row['status']} |"
        )

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: wrote {OUT}")


if __name__ == "__main__":
    main()
