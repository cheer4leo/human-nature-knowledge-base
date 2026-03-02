#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_PATHS = {
    "/v1/sections",
    "/v1/sections/{section_id}",
    "/v1/content/{content_id}",
    "/v1/content",
    "/v1/feed",
    "/v1/llms",
    "/v1/health",
}


def main() -> None:
    openapi = json.loads((ROOT / "api" / "openapi.json").read_text(encoding="utf-8"))
    paths = openapi.get("paths", {})
    info_version = openapi.get("info", {}).get("version")

    missing = EXPECTED_PATHS - paths.keys()
    extra = set(paths.keys()) - EXPECTED_PATHS

    if missing:
        raise SystemExit(f"Missing OpenAPI paths: {sorted(missing)}")
    if extra:
        raise SystemExit(f"Unexpected OpenAPI paths: {sorted(extra)}")
    if info_version != "1.1.0":
        raise SystemExit(f"OpenAPI info.version must be 1.1.0, got {info_version}")

    worker_text = (ROOT / "worker" / "src" / "index.ts").read_text(encoding="utf-8")
    for path in EXPECTED_PATHS:
        path_fragment = path.replace("{section_id}", "").replace("{content_id}", "")
        if path_fragment.rstrip("/") not in worker_text:
            raise SystemExit(f"Worker route implementation missing hint for: {path}")

    # Ensure new additive fields are represented in payload shape and query search.
    required_worker_tokens = [
        "title_en",
        "title_zh",
        "summary_en",
        "summary_zh",
        "audience_angle",
        "western_parallels",
        "claim_confidence",
    ]
    for token in required_worker_tokens:
        if token not in worker_text:
            raise SystemExit(f"Worker missing new v1.1 field token: {token}")

    first_content = json.loads((ROOT / "data" / "content.json").read_text(encoding="utf-8"))[0]
    required_content_keys = {
        "title_en",
        "title_zh",
        "summary_en",
        "summary_zh",
        "audience_angle",
        "western_parallels",
        "claim_confidence",
    }
    missing_content = required_content_keys - set(first_content.keys())
    if missing_content:
        raise SystemExit(f"data/content.json missing expected keys: {sorted(missing_content)}")

    print("OK: API contract test passed")


if __name__ == "__main__":
    main()
