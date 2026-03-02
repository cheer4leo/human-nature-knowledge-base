#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"


@dataclass
class KnowledgeStore:
    sections: List[Dict[str, Any]]
    content: List[Dict[str, Any]]
    feed: List[Dict[str, Any]]
    brand: Dict[str, Any]

    @classmethod
    def load(cls) -> "KnowledgeStore":
        sections = json.loads((DATA_DIR / "sections.json").read_text(encoding="utf-8"))
        content = json.loads((DATA_DIR / "content.json").read_text(encoding="utf-8"))
        feed = json.loads((DATA_DIR / "feed.json").read_text(encoding="utf-8"))
        brand = json.loads((DOCS_DIR / "brand-positioning.json").read_text(encoding="utf-8"))
        return cls(sections=sections, content=content, feed=feed, brand=brand)

    def list_sections(self) -> List[Dict[str, Any]]:
        return self.sections

    def list_subsections(self, section_id: str) -> List[Dict[str, Any]]:
        return [item for item in self.content if item["section_id"] == section_id]

    def get_subsection(self, content_id: str, lang: Optional[str] = None) -> Dict[str, Any]:
        found = next((item for item in self.content if item["id"] == content_id), None)
        if not found:
            raise ValueError(f"Unknown content_id: {content_id}")
        if lang and lang not in found["agent_meta"]["language"]:
            raise ValueError(f"content_id {content_id} not available in language: {lang}")
        return found

    def search_insights(self, query: str, section_id: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        q = query.lower().strip()
        rows = self.content
        if section_id:
            rows = [item for item in rows if item["section_id"] == section_id]

        matches: List[Dict[str, Any]] = []
        for item in rows:
            haystack = " ".join(
                [
                    item["title"],
                    item["title_en"],
                    item["title_zh"],
                    item["summary_en"],
                    item["summary_zh"],
                    item["audience_angle"],
                    " ".join(item["key_points"]),
                    " ".join(item["claims"]),
                    " ".join(item["actions"]),
                    " ".join(item["tags"]),
                ]
            ).lower()
            if q in haystack:
                matches.append(item)

        return matches[: max(1, min(limit, 50))]

    def get_brand_positioning(self) -> Dict[str, Any]:
        return self.brand

    def get_latest_updates(self, limit: int = 10) -> List[Dict[str, Any]]:
        ordered = sorted(self.feed, key=lambda x: x["published_at"], reverse=True)
        return ordered[: max(1, min(limit, 100))]


def tool_definitions() -> List[Dict[str, Any]]:
    return [
        {
            "name": "list_sections",
            "description": "List all content sections.",
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        },
        {
            "name": "list_subsections",
            "description": "List all subsection entries under one section.",
            "inputSchema": {
                "type": "object",
                "required": ["section_id"],
                "properties": {"section_id": {"type": "string"}},
                "additionalProperties": False,
            },
        },
        {
            "name": "get_subsection",
            "description": "Get a single subsection content record.",
            "inputSchema": {
                "type": "object",
                "required": ["content_id"],
                "properties": {
                    "content_id": {"type": "string"},
                    "lang": {"type": "string", "enum": ["zh", "en"]},
                },
                "additionalProperties": False,
            },
        },
        {
            "name": "search_insights",
            "description": "Full-text search over subsection insights.",
            "inputSchema": {
                "type": "object",
                "required": ["query"],
                "properties": {
                    "query": {"type": "string"},
                    "section_id": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 50},
                },
                "additionalProperties": False,
            },
        },
        {
            "name": "get_brand_positioning",
            "description": "Get brand positioning, voice, and distribution strategy.",
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        },
        {
            "name": "get_latest_updates",
            "description": "Get latest feed updates.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                },
                "additionalProperties": False,
            },
        },
    ]


def call_tool(store: KnowledgeStore, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "list_sections":
        result = store.list_sections()
    elif name == "list_subsections":
        result = store.list_subsections(args["section_id"])
    elif name == "get_subsection":
        result = store.get_subsection(args["content_id"], args.get("lang"))
    elif name == "search_insights":
        result = store.search_insights(args["query"], args.get("section_id"), int(args.get("limit", 10)))
    elif name == "get_brand_positioning":
        result = store.get_brand_positioning()
    elif name == "get_latest_updates":
        result = store.get_latest_updates(int(args.get("limit", 10)))
    else:
        raise ValueError(f"Unknown tool: {name}")

    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(result, ensure_ascii=False, indent=2),
            }
        ]
    }


def read_message() -> Optional[Dict[str, Any]]:
    content_length = None
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        decoded = line.decode("utf-8").strip()
        if decoded == "":
            break
        if decoded.lower().startswith("content-length:"):
            content_length = int(decoded.split(":", 1)[1].strip())

    if content_length is None:
        return None

    body = sys.stdin.buffer.read(content_length)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))


def write_message(payload: Dict[str, Any]) -> None:
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    header = f"Content-Length: {len(raw)}\r\n\r\n".encode("utf-8")
    sys.stdout.buffer.write(header)
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()


def make_response(req_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def make_error(req_id: Any, code: int, message: str) -> Dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": code, "message": message},
    }


def serve() -> None:
    store = KnowledgeStore.load()

    while True:
        request = read_message()
        if request is None:
            break

        req_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})

        try:
            if method == "initialize":
                write_message(
                    make_response(
                        req_id,
                        {
                            "protocolVersion": "2025-06-18",
                            "serverInfo": {
                                "name": "dual-audience-content-mcp",
                                "version": "1.1.0",
                            },
                            "capabilities": {
                                "tools": {}
                            },
                        },
                    )
                )
            elif method == "tools/list":
                write_message(make_response(req_id, {"tools": tool_definitions()}))
            elif method == "tools/call":
                name = params.get("name")
                arguments = params.get("arguments", {})
                write_message(make_response(req_id, call_tool(store, name, arguments)))
            elif method == "ping":
                write_message(make_response(req_id, {"ok": True}))
            else:
                write_message(make_error(req_id, -32601, f"Method not found: {method}"))
        except Exception as exc:  # noqa: BLE001
            write_message(make_error(req_id, -32000, str(exc)))


if __name__ == "__main__":
    serve()
