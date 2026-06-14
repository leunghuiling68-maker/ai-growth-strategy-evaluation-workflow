import json

from agent_executor import run_agent_tools

TOOL_SECTION_ORDER = [
    "get_segment_summary",
    "get_churn_risk_summary",
    "search_growth_knowledge",
]


def _format_tool_result(tool_name: str, result) -> str:
    if tool_name == "search_growth_knowledge":
        if not result:
            return "（无匹配知识库内容）"

        blocks: list[str] = []
        for item in result:
            blocks.append(
                f"Source: {item['source']}\nContent:\n{item['content'].strip()}"
            )
        return "\n\n".join(blocks)

    if isinstance(result, dict):
        return json.dumps(result, ensure_ascii=False, indent=2)

    return str(result)


def _build_tool_results_section(tool_results: dict) -> str:
    sections: list[str] = []

    for tool_name in TOOL_SECTION_ORDER:
        if tool_name not in tool_results:
            continue
        content = _format_tool_result(tool_name, tool_results[tool_name])
        sections.append(f"=== {tool_name} ===\n{content}")

    return "\n\n".join(sections)


def build_grounded_prompt(query: str) -> str:
    agent_result = run_agent_tools(query)
    tool_results = agent_result["tool_results"]
    tool_results_section = _build_tool_results_section(tool_results)

    return f"""你是一名电商增长运营 AI Agent。

用户问题：
{query}

以下是系统检索到的业务上下文：

[Tool Results]

{tool_results_section}

请基于以上业务上下文：
1. 优先引用已检索信息
2. 不要编造不存在的数据
3. 输出结构化增长分析
4. 给出行动优先级
5. 标注高风险策略"""


if __name__ == "__main__":
    prompt = build_grounded_prompt(
        "GMV下降15%，复购下降，高价值用户活跃度下降，怎么办？"
    )
    print(prompt)
