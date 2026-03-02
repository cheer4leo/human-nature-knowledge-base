#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "content.json"
CONTENT_DIR = ROOT / "content"


def english_word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def extract_between(text: str, start: str, end: str) -> str:
    if start not in text:
        return ""
    after = text.split(start, 1)[1]
    if end in after:
        return after.split(end, 1)[0]
    return after


def main() -> None:
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    errors: list[str] = []

    all_claims: list[str] = []
    all_key_points: list[str] = []

    for row in rows:
        section_dir = CONTENT_DIR / row["section_id"] / row["id"]
        human = (section_dir / "human.md").read_text(encoding="utf-8")

        english_narrative = extract_between(human, "## English Narrative", "## Western Parallels (US Context)")
        wc = english_word_count(english_narrative)
        if wc < 700 or wc > 1000:
            errors.append(f"{row['id']} English Narrative word count out of range: {wc}")

        banned_placeholders = [
            "replace with final",
            "placeholder",
            "tbd",
            "todo",
        ]
        lowered = english_narrative.lower()
        for token in banned_placeholders:
            if token in lowered:
                errors.append(f"{row['id']} English Narrative contains placeholder token: {token}")

        if "<YOUR STORY HERE>" not in human or "<YOUR CONTRARIAN TAKE HERE>" not in human:
            errors.append(f"{row['id']} missing creator placeholders")

        if len(row.get("western_parallels", [])) < 2:
            errors.append(f"{row['id']} must include at least 2 western_parallels")

        if len(row.get("claim_confidence", [])) != len(row.get("claims", [])):
            errors.append(f"{row['id']} claim_confidence mismatch")

        all_claims.extend([c.strip().lower() for c in row.get("claims", [])])
        all_key_points.extend([k.strip().lower() for k in row.get("key_points", [])])

    # Uniqueness checks across all 44 drafts.
    claim_unique_ratio = len(set(all_claims)) / max(1, len(all_claims))
    key_unique_ratio = len(set(all_key_points)) / max(1, len(all_key_points))

    if claim_unique_ratio < 0.35:
        errors.append(f"Claim uniqueness ratio too low: {claim_unique_ratio:.2f}")
    if key_unique_ratio < 0.45:
        errors.append(f"Key-point uniqueness ratio too low: {key_unique_ratio:.2f}")

    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        sys.exit(1)

    print("OK: content quality lint passed")


if __name__ == "__main__":
    main()
