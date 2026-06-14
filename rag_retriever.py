from pathlib import Path

KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent / "knowledge_base"

GROWTH_KEYWORDS = [
    "流失",
    "召回",
    "沉默",
    "复购",
    "高价值",
    "GMV",
    "优惠券",
    "ROI",
]


def search_growth_knowledge(query: str) -> list[dict]:
    matched_keywords = [keyword for keyword in GROWTH_KEYWORDS if keyword in query]
    if not matched_keywords:
        return []

    if not KNOWLEDGE_BASE_DIR.is_dir():
        return []

    results: list[dict] = []
    for md_path in sorted(KNOWLEDGE_BASE_DIR.glob("*.md")):
        content = md_path.read_text(encoding="utf-8")
        if any(keyword in content for keyword in matched_keywords):
            results.append(
                {
                    "source": md_path.name,
                    "content": content,
                }
            )

    return results
