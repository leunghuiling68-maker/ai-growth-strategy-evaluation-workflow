from agent_router import route_growth_question
from rag_retriever import search_growth_knowledge

MOCK_SEGMENT_SUMMARY = {
    "status": "mock",
    "summary": "Segment summary tool selected. Real dataframe integration will be added later.",
}

MOCK_CHURN_RISK_SUMMARY = {
    "status": "mock",
    "summary": "Churn risk tool selected. Real churn model integration will be added later.",
}


def run_agent_tools(query: str) -> dict:
    route = route_growth_question(query)
    tool_results: dict = {}

    for tool in route["selected_tools"]:
        if tool == "search_growth_knowledge":
            tool_results[tool] = search_growth_knowledge(query)
        elif tool == "get_segment_summary":
            tool_results[tool] = MOCK_SEGMENT_SUMMARY
        elif tool == "get_churn_risk_summary":
            tool_results[tool] = MOCK_CHURN_RISK_SUMMARY

    return {
        "query": query,
        "route": route,
        "tool_results": tool_results,
    }


if __name__ == "__main__":
    result = run_agent_tools("GMV下降15%，复购下降，高价值用户活跃度下降，怎么办？")
    print(result)
