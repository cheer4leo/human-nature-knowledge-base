#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SERVER_PATH = ROOT / "mcp" / "server.py"


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("mcp_server", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> None:
    server = load_module(SERVER_PATH)
    tools = server.tool_definitions()
    names = {tool["name"] for tool in tools}

    expected = {
        "list_sections",
        "list_subsections",
        "get_subsection",
        "search_insights",
        "get_brand_positioning",
        "get_latest_updates",
    }
    if names != expected:
        raise SystemExit(f"MCP tool mismatch. expected={sorted(expected)} got={sorted(names)}")

    store = server.KnowledgeStore.load()
    if not store.list_sections():
        raise SystemExit("No sections loaded")

    first_section = store.list_sections()[0]["id"]
    subs = store.list_subsections(first_section)
    if not subs:
        raise SystemExit("No subsections returned for first section")

    first_content = subs[0]["id"]
    one = store.get_subsection(first_content, "zh")
    if one["id"] != first_content:
        raise SystemExit("get_subsection returned wrong item")
    for required in ["title_en", "title_zh", "summary_en", "summary_zh", "western_parallels", "claim_confidence"]:
        if required not in one:
            raise SystemExit(f"get_subsection missing required field: {required}")

    result = server.call_tool(store, "get_latest_updates", {"limit": 3})
    if "content" not in result:
        raise SystemExit("tools/call result missing content payload")

    print("OK: MCP contract test passed")


if __name__ == "__main__":
    main()
