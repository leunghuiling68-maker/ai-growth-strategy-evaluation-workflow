GROWTH_DIAGNOSIS_KEYWORDS = [
    "GMV",
    "增长",
    "下降",
    "复购",
    "流失",
    "高价值",
]

AB_TESTING_KEYWORDS = [
    "AB",
    "A/B",
    "实验",
    "对照组",
]


def route_growth_question(query: str) -> dict:
    matched_growth = [kw for kw in GROWTH_DIAGNOSIS_KEYWORDS if kw in query]
    if matched_growth:
        return {
            "intent": "growth_diagnosis",
            "selected_tools": [
                "get_segment_summary",
                "get_churn_risk_summary",
                "search_growth_knowledge",
            ],
            "reason": f"问题涉及增长诊断相关关键词（{', '.join(matched_growth)}），需要分群汇总、流失风险与知识库检索。",
        }

    matched_ab = [kw for kw in AB_TESTING_KEYWORDS if kw in query]
    if matched_ab:
        return {
            "intent": "ab_testing",
            "selected_tools": [
                "search_growth_knowledge",
            ],
            "reason": f"问题涉及 A/B 实验相关关键词（{', '.join(matched_ab)}），优先检索增长知识库。",
        }

    return {
        "intent": "general_strategy",
        "selected_tools": [
            "search_growth_knowledge",
        ],
        "reason": "未命中增长诊断或 A/B 实验关键词，按通用策略问题处理并检索知识库。",
    }
