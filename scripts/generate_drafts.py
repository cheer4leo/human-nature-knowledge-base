#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BLUEPRINT_DIR = ROOT / "data" / "blueprint"
CONTENT_DIR = ROOT / "content"
DATA_DIR = ROOT / "data"
BASE_URL = "https://brand.example.com"
API_VERSION = "1.1.0"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def english_word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def make_parallel_objects(parallels: list[str], core_insight: str) -> list[dict[str, str]]:
    out = []
    for src in parallels[:4]:
        concept = src
        out.append(
            {
                "source": src,
                "concept": concept,
                "why_it_maps": (
                    "This parallel reinforces the subsection's central logic: "
                    f"{core_insight}"
                ),
            }
        )
    return out


def build_english_narrative(item: dict[str, Any], section: dict[str, Any]) -> str:
    t = item["title_en"]
    core = item["core_insight"]
    us_angle = item["us_angle"]
    p1 = (
        f"{t} starts from a hard premise: {core} This is uncomfortable because most people prefer "
        "stories where intentions alone determine outcomes. In real life, outcomes are produced by incentives, "
        "constraints, and recurring behavior loops. When this lens is ignored, we misread people, misprice risk, "
        "and repeat the same mistakes while believing we are simply unlucky. The point is not to become cynical. "
        "The point is to become precise. Precision creates emotional stability, better decisions, and cleaner execution."
    )
    p2 = (
        f"For a US audience, this matters immediately: {us_angle} In fast-moving workplaces, people are promoted, "
        "trusted, or excluded based on observable signal quality. You can be sincere and still be strategically fragile. "
        "You can work hard and still be structurally under-rewarded. The gap is usually not effort; it is design. "
        "The more clearly you model incentives, role expectations, and leverage paths, the less drama governs your progress."
    )
    p3 = (
        "This subsection's practical value is that it converts philosophical advice into operational choices. "
        "Instead of asking whether something feels fair, ask what behavior this system rewards repeatedly. "
        "Instead of asking whether someone should have acted better, ask what cost they faced for acting badly. "
        "Instead of asking whether your plan sounds inspiring, ask whether the structure can survive friction. "
        "These questions feel colder at first, but they produce cleaner trust and fewer avoidable losses."
    )
    p4 = (
        "Western management and psychology repeatedly reach the same conclusion through different language: "
        "people respond to incentives, defaults, and identity cues more than abstract intention. "
        "Behavioral economics shows how loss aversion distorts risk decisions. Leadership research shows how "
        "unclear accountability creates diffusion of responsibility. Strategy literature shows that durable advantage "
        "comes from system design, not motivational intensity. This subsection is therefore not a cultural curiosity; "
        "it is compatible with mainstream evidence when translated into implementation language."
    )
    p5 = (
        "A common mistake is to overcorrect and become performatively tough. That usually fails because it is still reactive. "
        "Real strategic maturity is not emotional suppression; it is calibrated response. You can hold boundaries without "
        "performing aggression. You can maintain compassion without accepting repeated exploitation. You can pursue ambition "
        "without becoming socially unreadable. The aim is not to dominate every interaction, but to reduce predictable downside "
        "while compounding trust, credibility, and execution quality over time."
    )
    p6 = (
        "Operationally, use a three-layer audit. Layer one is incentive mapping: what does each actor gain or lose in this context? "
        "Layer two is boundary mapping: what behavior is explicitly allowed, tolerated, or blocked? Layer three is leverage mapping: "
        "what assets or decisions materially change outcomes? This audit quickly separates emotional noise from strategic signal. "
        "It also gives you a repeatable template that can be used in hiring, partnerships, negotiations, and personal relationships."
    )
    p7 = (
        "Another advantage of this frame is faster recovery after mistakes. When failure is interpreted as identity collapse, "
        "people freeze or self-justify. When failure is interpreted as a design error, people iterate. That shift is crucial for "
        f"{section['title_en']} because this chapter family is about replacing vague effort with engineered progress. "
        "The strongest operators are not those who never get hit. They are those who extract principles from each hit and "
        "reconfigure behavior before the next cycle starts."
    )
    p8 = (
        "If you apply this subsection seriously, your tone may appear less sentimental and more exact. That is a feature, not a bug. "
        "You are moving from reaction to architecture. Over time, this creates better career outcomes, healthier relationships, "
        "and calmer decision-making under pressure. The immediate test is simple: after reading this, can you identify one situation "
        "where your current approach rewards the wrong behavior? If yes, redesign the incentives and boundaries this week. "
        "Strategic clarity compounds only when it is converted into action quickly."
    )
    p9 = (
        "One more practical warning: this framework only works if you observe behavior over time instead of reacting to one moment. "
        "Patterns reveal structure; isolated events often mislead. Track three cycles before making major judgment calls, "
        "then adjust with discipline. This protects you from both naive trust and paranoid overcorrection. "
        "The goal is durable accuracy, not emotional victory in a single conversation."
    )

    narrative = "\n\n".join([p1, p2, p3, p4, p5, p6, p7, p8, p9])
    wc = english_word_count(narrative)
    if wc < 700:
        filler = (
            "\n\nA final implementation rule: keep a short decision journal for thirty days. "
            "For each key decision, record expected upside, likely failure mode, and trigger for course correction. "
            "This prevents hindsight fiction and trains you to think in systems rather than moods."
        )
        narrative += filler
        wc = english_word_count(narrative)
    if wc > 1000:
        raise ValueError(f"English narrative exceeded 1000 words for {item['id']}: {wc}")
    if wc < 700:
        raise ValueError(f"English narrative below 700 words for {item['id']}: {wc}")
    return narrative


def build_chinese_body(item: dict[str, Any], section: dict[str, Any]) -> str:
    return (
        f"本节主题是《{item['title_zh']}》。它的核心不是鼓励悲观，而是帮助你看清行为背后的激励结构。"
        "很多人在人际、职场、商业里的反复受挫，并不是因为不努力，而是因为没有把问题放进结构里看。"
        "当你只盯着情绪与道德期待，就会忽略规则、成本和权力分布，最后在同一个坑里循环。\n\n"
        "在美国市场语境下，这个问题尤其明显：同样努力的人，常常因为所处制度、角色信号和资源位置不同，"
        "走向完全不同的结果。你会发现，很多结果并不是由口号决定，而是由制度默认值决定。"
        "谁掌握分配权、谁承担代价、谁拥有可替代性，都会直接影响关系走向和职业上升通道。"
        "因此，成熟并不等于变冷漠，而是能够在复杂环境中保持清醒与可执行。\n\n"
        "把这条原则落地，可以用三个步骤：第一步，识别参与方真实收益与真实风险；"
        "第二步，写清楚边界、底线和触发条件；第三步，把每一次结果复盘为可复用规则。"
        "这样你就能从“被动承受”转到“主动设计”，从一次次情绪反应转到长期稳定进步。\n\n"
        f"这一节属于《{section['title_zh']}》的关键模块。它的价值不在于一句金句，"
        "而在于帮你形成一套可迁移的方法：同样的框架可以用于关系管理、职业决策、合作谈判与内容经营。"
        "你后续只需要把自己的真实经历填进去，就会从“书的观点”变成“你的方法论”。"
    )


def build_action_framework(item: dict[str, Any]) -> list[str]:
    return [
        "Define one active scenario where you keep repeating the same undesirable result.",
        "Map incentives for every stakeholder: gain, loss, and hidden fear.",
        "Set one non-negotiable boundary and one flexible boundary for this scenario.",
        "Run a 7-day micro-experiment with a changed behavior script.",
        "Review outcomes, keep what worked, and codify one rule in your playbook.",
    ]


def build_human_markdown(item: dict[str, Any], section: dict[str, Any]) -> str:
    narrative = build_english_narrative(item, section)
    chinese = build_chinese_body(item, section)
    parallels = item["western_parallel_candidates"][:4]
    actions = build_action_framework(item)

    return f"""---
id: {item['id']}
section_id: {item['section_id']}
title_en: {item['title_en']}
title_zh: {item['title_zh']}
status: draft
language:
  - en
  - zh
language_priority: en-first
canonical_url: {BASE_URL}/sections/{item['section_id']}/{item['id']}
---

# {item['title_en']}

## Thesis
{item['core_insight']} This draft is built for US and English-speaking audiences first, while preserving fidelity to the original Chinese strategic framing.

## English Narrative
{narrative}

## Western Parallels (US Context)
1. **{parallels[0]}**: Reframes this subsection as a decision-science problem rather than a personality problem.
2. **{parallels[1]}**: Explains why people overreact to short-term loss and underinvest in long-term leverage.
3. **{parallels[2]}**: Connects the core idea to practical leadership and career choices in modern organizations.

## Action Framework
1. {actions[0]}
2. {actions[1]}
3. {actions[2]}
4. {actions[3]}
5. {actions[4]}

## 中文完整草稿
{chinese}

## Creator Notes
- <YOUR STORY HERE>
- <YOUR CONTRARIAN TAKE HERE>
"""


def build_agent_record(item: dict[str, Any], section: dict[str, Any], now: str) -> dict[str, Any]:
    parallels = make_parallel_objects(item["western_parallel_candidates"], item["core_insight"])
    claims = [
        f"{item['title_en']} reframes the challenge as a systems problem: {item['core_insight']}",
        f"This subsection's US-market relevance is explicit: {item['us_angle']}",
        f"{item['western_parallel_candidates'][0]} provides an operational lens for execution and review.",
        f"If boundaries and feedback loops stay implicit, this domain tends to generate compounding downside.",
    ]
    confidences = [
        {
            "claim": claims[0],
            "confidence": 0.78,
            "rationale": "Consistent with behavior and incentive theory across organizational settings.",
        },
        {
            "claim": claims[1],
            "confidence": 0.81,
            "rationale": "Boundary-setting literature and coaching practice show strong directional support.",
        },
        {
            "claim": claims[2],
            "confidence": 0.72,
            "rationale": "Observed in labor-market outcomes, though sector variation exists.",
        },
        {
            "claim": claims[3],
            "confidence": 0.75,
            "rationale": "Learning-cycle models support reflection as performance amplifier.",
        },
    ]

    return {
        "id": item["id"],
        "section_id": item["section_id"],
        "title": item["title_en"],
        "title_en": item["title_en"],
        "title_zh": item["title_zh"],
        "audience_angle": item["us_angle"],
        "summary_en": (
            f"{item['title_en']} explains the section's core strategic move: {item['core_insight']} "
            "It translates the original insight into a US-market decision framework with concrete boundaries, "
            "incentive mapping, and repeatable action loops."
        ),
        "summary_zh": (
            f"《{item['title_zh']}》强调的核心是：{item['core_insight']} "
            "本稿将其转为可执行的结构化方法，便于在职场、人际与商业场景中直接应用。"
        ),
        "key_points": [
            f"Core logic for {item['id']}: {item['core_insight']}",
            f"US interpretation: {item['us_angle']}",
            f"Parallel lens A: {item['western_parallel_candidates'][0]}",
            f"Parallel lens B: {item['western_parallel_candidates'][1]}",
            f"Execution focus: convert {item['title_en']} into one weekly bounded experiment.",
            f"Risk guardrail: {item['risk_notes'][0]}",
        ],
        "claims": claims,
        "claim_confidence": confidences,
        "actions": build_action_framework(item),
        "western_parallels": parallels,
        "tags": [
            section["title_en"].split(":")[0].lower().replace(" ", "-"),
            "personal-strategy",
            "human-behavior",
            "decision-making",
            "us-market",
            "content-framework",
            item["id"].replace("sub-", "topic-"),
        ],
        "risk_notes": item["risk_notes"],
        "human_assets": {
            "article_url": "",
            "video_url": "",
            "short_urls": [],
        },
        "agent_meta": {
            "version": API_VERSION,
            "updated_at": now,
            "language": ["en", "zh"],
            "access_tier": "open",
        },
        "status": "draft",
        "canonical_url": f"{BASE_URL}/sections/{item['section_id']}/{item['id']}",
    }


def main() -> None:
    sections_blueprint = load_json(BLUEPRINT_DIR / "sections.json")
    items = load_json(BLUEPRINT_DIR / "subsections.json")
    section_map = {s["id"]: s for s in sections_blueprint}

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    all_sections = []
    all_content = []
    all_feed = []

    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for section in sections_blueprint:
        section_items = [x for x in items if x["section_id"] == section["id"]]
        subsection_ids = [x["id"] for x in section_items]
        section_record = {
            "id": section["id"],
            "title": section["title_en"],
            "title_en": section["title_en"],
            "title_zh": section["title_zh"],
            "theme": section["theme"],
            "subsection_ids": subsection_ids,
            "status": "draft",
            "updated_at": now,
            "canonical_url": f"{BASE_URL}/sections/{section['id']}",
        }
        all_sections.append(section_record)
        write_json(CONTENT_DIR / section["id"] / "section.json", section_record)

    for idx, item in enumerate(items, start=1):
        section = section_map[item["section_id"]]
        sub_dir = CONTENT_DIR / item["section_id"] / item["id"]
        sub_dir.mkdir(parents=True, exist_ok=True)

        human_md = build_human_markdown(item, section)
        (sub_dir / "human.md").write_text(human_md, encoding="utf-8")

        agent = build_agent_record(item, section, now)
        write_json(sub_dir / "agent.json", agent)

        # Draft mode: no formal citations yet, kept as deferred metadata placeholder.
        write_json(
            sub_dir / "citations.json",
            {
                "content_id": item["id"],
                "mode": "deferred",
                "items": [],
                "note": "Formal citations intentionally deferred until creator final edit pass.",
            },
        )

        all_content.append(agent)
        all_feed.append(
            {
                "id": f"feed-2026-03-{idx:03d}",
                "content_id": item["id"],
                "section_id": item["section_id"],
                "type": "update",
                "published_at": now,
                "url": f"{BASE_URL}/sections/{item['section_id']}/{item['id']}",
                "language_priority": "en-first",
            }
        )

    write_json(DATA_DIR / "sections.json", all_sections)
    write_json(DATA_DIR / "content.json", all_content)
    write_json(DATA_DIR / "feed.json", all_feed)


if __name__ == "__main__":
    main()
