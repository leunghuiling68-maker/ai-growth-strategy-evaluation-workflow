import os

import streamlit as st
import pandas as pd
from dotenv import load_dotenv

from llm_client import chat_completion

from ui_components import (
    get_health_badge,
    inject_dashboard_styles,
    render_kpi_grid,
    render_section_header,
    run_ai_generation,
)
from copilot import COPILOT_GENERATING_KEY, COPILOT_SESSION_KEY, render_copilot_tab
from memory_eval_tab import render_memory_eval_tab
from action_center import (
    CAMPAIGN_SESSION_KEYS,
    build_campaign_context,
    build_campaign_prompt,
    estimate_campaign_metrics,
    format_campaign_plan_download,
    generate_retention_campaign,
    get_campaign_users,
    get_execution_recommendations,
    get_retention_target_segment,
)
from churn_model import (
    add_churn_predictions,
    build_churn_probability_chart,
    build_spending_vs_churn_chart,
    get_average_churn_probability,
)
from tools import (
    classify_user,
    summarize_segments,
    diagnose_risks,
    generate_kpi_tracking_plan,
    recommend_strategy,
    generate_operation_report,
    build_llm_prompt,
    calculate_ab_test,
)
load_dotenv(dotenv_path=".env", override=True)


st.set_page_config(page_title="AI用户增长运营平台", layout="wide")

inject_dashboard_styles()

# ==============================
# Sidebar: Upload & API Status
# ==============================

with st.sidebar:
    st.header("控制面板")

    uploaded_file = st.file_uploader(
        "上传用户CSV",
        type=["csv"],
        help="上传包含用户行为特征的CSV文件。",
    )

    analyze_clicked = st.button("开始分析", use_container_width=True, type="primary")

    st.divider()

    st.subheader("API状态")

    api_key = os.getenv("DEEPSEEK_API_KEY")

    if api_key:
        st.success("DeepSeek API Key 已配置。")
    else:
        st.warning("未检测到 DEEPSEEK_API_KEY。请先配置环境变量并重启应用。")

# ==============================
# Main Page Header
# ==============================

st.title("用户增长分析平台")
st.markdown(
    '<p class="dashboard-subtitle">上传用户数据，识别流失风险，并生成AI增长策略与营销行动方案。</p>',
    unsafe_allow_html=True,
)

# ==============================
# Analyze
# ==============================

if uploaded_file is not None and analyze_clicked:
    for key in (
        "ai_summary",
        "ai_insights",
        "ai_target_segment",
        "ai_strategies",
        *CAMPAIGN_SESSION_KEYS,
        COPILOT_SESSION_KEY,
        COPILOT_GENERATING_KEY,
        "copilot_api_warning",
    ):
        st.session_state.pop(key, None)

    df = pd.read_csv(uploaded_file)

    df["User_Segment"] = df.apply(classify_user, axis=1)

    segment_counts = summarize_segments(df)

    df = add_churn_predictions(df)

    st.session_state["segment_counts"] = segment_counts
    st.session_state["analysis_df"] = df
    st.session_state["preview_df"] = df.head(20)
    st.session_state["avg_churn_probability"] = get_average_churn_probability(df)

# ==============================
# Results Dashboard
# ==============================

if (
    st.session_state.get("segment_counts") is not None
    and st.session_state.get("analysis_df") is not None
):
    segment_counts = st.session_state["segment_counts"]

    total_users = int(segment_counts.sum())
    high_value_users = int(segment_counts.get("High-value User", 0))
    churn_risk_users = int(segment_counts.get("High-value Churn-risk User", 0))
    high_potential_users = int(segment_counts.get("High-potential User", 0))
    avg_churn_probability = st.session_state.get("avg_churn_probability", 0.0)
    analysis_df = st.session_state["analysis_df"]
    predicted_high_risk = int(analysis_df["predicted_churn_risk"].sum())

    health_badge = get_health_badge(
        avg_churn_probability,
        predicted_high_risk,
        total_users,
    )

    with st.container():
        render_section_header(
            "核心指标",
            subtitle="基于用户分层与流失预测的经营健康指标。",
            badges=[health_badge],
        )

        # Use native Streamlit metrics to avoid broken KPI-card wrapping on laptop screens.
        kpi_col1, kpi_col2, kpi_col3 = st.columns(3, gap="small")
        kpi_col1.metric("总用户", f"{total_users:,}")
        kpi_col2.metric("高价值", high_value_users)
        kpi_col3.metric("高风险", churn_risk_users)

        kpi_col4, kpi_col5 = st.columns(2, gap="small")
        kpi_col4.metric("高潜力", high_potential_users)
        kpi_col5.metric("平均流失", f"{avg_churn_probability:.1%}")

    overview, tab_details, tab_churn, tab_ai, tab_action, tab_copilot, tab_memory_eval = st.tabs(
        [
            "总览",
            "用户分层",
            "流失预测",
            "AI商业分析",
            "营销行动中心",
            "AI增长助手",
            "🧠 Memory & Evaluation",
        ]
    )

    with overview:
        with st.container():
            render_section_header(
                "用户分层分布",
                subtitle="展示不同用户分层在整体用户中的数量分布。",
            )
            st.markdown(
                '<div class="chart-panel panel-body">',
                unsafe_allow_html=True,
            )
            st.bar_chart(segment_counts, height=360)
            st.markdown("</div>", unsafe_allow_html=True)

    with tab_details:
        detail_left, detail_right = st.columns([1, 2], gap="small")

        with detail_left:
            with st.container():
                render_section_header("分层统计")

                segment_df = segment_counts.reset_index()
                segment_df.columns = ["用户分层", "数量"]
                st.dataframe(
                    segment_df,
                    use_container_width=True,
                    hide_index=True,
                )

        with detail_right:
            with st.container():
                render_section_header("数据预览")

                st.dataframe(
                    st.session_state["preview_df"],
                    use_container_width=True,
                    hide_index=True,
                )

    with tab_churn:
        churn_badges = ["high_risk"] if health_badge == "high_risk" else [health_badge]

        with st.container():
            render_section_header(
                "机器学习流失预测",
                subtitle="基于消费金额、购买频率、最近登录时间和浏览页数预测用户流失概率。",
                badges=churn_badges,
            )

            metric_left, metric_right = st.columns(2, gap="small")
            metric_left.metric("预测高风险用户", predicted_high_risk)
            metric_right.metric("平均流失概率", f"{avg_churn_probability:.1%}")

        chart_left, chart_right = st.columns(2, gap="small")

        with chart_left:
            with st.container():
                render_section_header("流失概率分布")
                st.markdown(
                    '<div class="chart-panel panel-body">',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    build_churn_probability_chart(analysis_df),
                    use_container_width=True,
                )
                st.markdown("</div>", unsafe_allow_html=True)

        with chart_right:
            with st.container():
                render_section_header("消费金额与流失概率")
                st.markdown(
                    '<div class="chart-panel panel-body">',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    build_spending_vs_churn_chart(analysis_df),
                    use_container_width=True,
                )
                st.markdown("</div>", unsafe_allow_html=True)

        with st.container():
            render_section_header("流失预测结果")
            churn_preview = analysis_df[
                [
                    "User_Segment",
                    "Total_Spending",
                    "Purchase_Frequency",
                    "Last_Login_Days_Ago",
                    "Pages_Viewed",
                    "churn_probability",
                    "predicted_churn_risk",
                ]
            ].head(20)
            st.dataframe(churn_preview, use_container_width=True, hide_index=True)

    with tab_ai:
        ai_badges = ["ai_generated"] if st.session_state.get("ai_summary") else ["attention"]

        with st.container():
            render_section_header(
                "AI商业分析",
                subtitle="基于用户分层结果生成业务总结、风险分析和增长建议。",
                badges=ai_badges,
            )

            if st.button("生成AI分析", type="primary"):
                api_key = os.getenv("DEEPSEEK_API_KEY")

                if not api_key:
                    st.warning("未检测到 DEEPSEEK_API_KEY。请先配置环境变量并重启应用。")
                else:
                    insights = diagnose_risks(segment_counts)

                    if segment_counts.get("High-value Churn-risk User", 0) > 100:
                        target_segment = "High-value Churn-risk User"
                    elif segment_counts.get("High-potential User", 0) > 50:
                        target_segment = "High-potential User"
                    elif segment_counts.get("Silent User", 0) > 30:
                        target_segment = "Silent User"
                    else:
                        target_segment = "Normal User"

                    strategies = recommend_strategy(target_segment)
                    tracking_metrics = generate_kpi_tracking_plan(target_segment)

                    report = generate_operation_report(
                        target_segment,
                        insights,
                        strategies,
                        tracking_metrics,
                    )

                    messages = [
                        {
                            "role": "system",
                            "content": (
                                "You are a senior AI-powered e-commerce growth strategist. "
                                "Answer in concise Simplified Chinese. Structure the output as: "
                                "1. 核心结论 2. 主要风险 3. 推荐动作 4. 关键指标. "
                                "Avoid long paragraphs."
                            ),
                        },
                        {
                            "role": "user",
                            "content": build_llm_prompt(report),
                        },
                    ]

                    ai_summary = run_ai_generation(
                        "AI正在生成商业分析...",
                        "正在分析用户分层、业务风险与增长机会...",
                        lambda: chat_completion(api_key=api_key, messages=messages),
                    )

                    if ai_summary:
                        st.session_state["ai_summary"] = ai_summary
                        st.session_state["ai_insights"] = insights
                        st.session_state["ai_target_segment"] = target_segment
                        st.session_state["ai_strategies"] = strategies

            if st.session_state.get("ai_summary"):
                render_section_header(
                    "已生成分析",
                    badges=["ai_generated"],
                )
                with st.expander("业务总结", expanded=True):
                    st.write(st.session_state["ai_summary"])

                with st.expander("关键风险", expanded=True):
                    for insight in st.session_state["ai_insights"]:
                        st.write(f"- {insight}")

                with st.expander("营销策略", expanded=True):
                    st.write(f"**目标分层：** {st.session_state['ai_target_segment']}")
                    for strategy in st.session_state["ai_strategies"]:
                        st.write(f"- {strategy}")
                with st.expander("A/B Test Simulation", expanded=True):

                    st.markdown("### Interactive A/B Test Calculator")

                    control_rate_input = st.slider(
                        "Control Group Conversion Rate (%)",
                        min_value=1.0,
                        max_value=50.0,
                        value=12.0,
                        step=0.1,
                    )

                    treatment_rate_input = st.slider(
                        "Treatment Group Conversion Rate (%)",
                        min_value=1.0,
                        max_value=50.0,
                        value=15.0,
                        step=0.1,
                    )

                    sample_size_input = st.slider(
                        "Sample Size Per Group",
                        min_value=500,
                        max_value=50000,
                        value=5000,
                        step=500,
                    )

                    ab_result = calculate_ab_test(
                        control_rate=control_rate_input / 100,
                        treatment_rate=treatment_rate_input / 100,
                        sample_size=sample_size_input,
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric(
                            "Absolute Uplift",
                            f"{ab_result['absolute_uplift'] * 100:.1f} pp"
                        )

                    with col2:
                        st.metric(
                            "Relative Uplift",
                            f"{ab_result['relative_uplift'] * 100:.1f}%"
                        )

                    with col3:
                        st.metric(
                            "P-value",
                            f"{ab_result['p_value']:.4f}"
                        )

                    if ab_result["p_value"] < 0.05 and treatment_rate_input > control_rate_input:
                                st.success("Treatment performs significantly BETTER than control.")

                    elif ab_result["p_value"] < 0.05 and treatment_rate_input < control_rate_input:
                                st.error("Treatment performs significantly WORSE than control.")

                    else:
                        st.warning("Result is NOT statistically significant.")

                    chart_df = pd.DataFrame({
                        "Group": ["Control", "Treatment"],
                        "Conversion Rate": [
                            control_rate_input,
                            treatment_rate_input
                        ]
                    })

                    st.bar_chart(
                        chart_df.set_index("Group")
                    )        

    with tab_action:
        action_badges = (
            ["ai_generated"] if st.session_state.get("campaign_plan") else ["attention"]
        )

        with st.container():
            render_section_header(
                "营销行动中心",
                subtitle="将分析结果转化为可执行的用户召回方案，并支持下载行动计划和用户名单。",
                badges=action_badges,
            )

            if st.button("生成营销召回方案", type="primary"):
                api_key = os.getenv("DEEPSEEK_API_KEY")

                if not api_key:
                    st.warning("未检测到 DEEPSEEK_API_KEY。请先配置环境变量并重启应用。")
                else:
                    target_segment = get_retention_target_segment(segment_counts)
                    campaign_users_df = get_campaign_users(analysis_df, target_segment)
                    metrics = estimate_campaign_metrics(campaign_users_df)
                    execution_recommendations = get_execution_recommendations(
                        target_segment
                    )

                    context = build_campaign_context(
                        segment_counts=segment_counts,
                        analysis_df=analysis_df,
                        avg_churn_probability=avg_churn_probability,
                        target_segment=target_segment,
                        metrics=metrics,
                        execution_recommendations=execution_recommendations,
                        ai_summary=st.session_state.get("ai_summary"),
                        ai_insights=st.session_state.get("ai_insights"),
                        ai_strategies=st.session_state.get("ai_strategies"),
                    )

                    prompt = build_campaign_prompt(context)

                    campaign_plan = run_ai_generation(
                        "AI正在生成召回方案...",
                        "正在构建营销策略与效果预估...",
                        lambda: generate_retention_campaign(api_key, prompt),
                    )

                    if campaign_plan:
                        st.session_state["campaign_plan"] = campaign_plan
                        st.session_state["campaign_metrics"] = metrics
                        st.session_state["campaign_users_df"] = campaign_users_df
                        st.session_state["campaign_target_segment"] = target_segment
                        st.session_state["execution_recommendations"] = (
                            execution_recommendations
                        )

            if st.session_state.get("campaign_plan"):
                metrics = st.session_state["campaign_metrics"]
                target_segment = st.session_state["campaign_target_segment"]
                execution_recommendations = st.session_state[
                    "execution_recommendations"
                ]

                with st.container():
                    render_section_header(
                        "营销效果预估",
                        badges=["ai_generated"],
                    )

                    metric_col1, metric_col2 = st.columns(2)

                    with metric_col1:
                        st.metric("预估收入恢复", f"${metrics['estimated_revenue_recovery']:,.0f}")
                        st.metric("预估 ROI", f"{metrics['estimated_roi']:.1f}%")

                    with metric_col2:
                        st.metric("预估营销成本", f"${metrics['estimated_campaign_cost']:,.0f}")
                        st.metric("预估召回用户", metrics["estimated_recovery_users"])

                plan_left, plan_right = st.columns([2, 1], gap="small")

                with plan_left:
                    with st.container():
                        render_section_header(
                            "AI营销方案",
                            badges=["ai_generated"],
                        )
                        st.markdown(st.session_state["campaign_plan"])

                with plan_right:
                    with st.container():
                        render_section_header("执行建议")
                        st.write(f"**目标分层：** {target_segment}")
                        st.write(f"**目标用户数：** {metrics['target_users']} users")
                        for item in execution_recommendations:
                            st.write(f"- {item}")

                    with st.container():
                        render_section_header("下载输出")

                        campaign_txt = format_campaign_plan_download(
                            st.session_state["campaign_plan"],
                            target_segment,
                            metrics,
                            execution_recommendations,
                        )
                        campaign_csv = st.session_state["campaign_users_df"].to_csv(
                            index=False
                        )

                        st.download_button(
                            label="下载营销方案 TXT",
                            data=campaign_txt,
                            file_name="retention_campaign_plan.txt",
                            mime="text/plain",
                            use_container_width=True,
                        )
                        st.download_button(
                            label="下载目标用户 CSV",
                            data=campaign_csv,
                            file_name="campaign_user_list.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )

                with st.container():
                    render_section_header("目标用户预览")
                    preview_columns = [
                        col
                        for col in [
                            "User_ID",
                            "User_Segment",
                            "Total_Spending",
                            "Purchase_Frequency",
                            "Last_Login_Days_Ago",
                            "churn_probability",
                            "predicted_churn_risk",
                        ]
                        if col in st.session_state["campaign_users_df"].columns
                    ]
                    st.dataframe(
                        st.session_state["campaign_users_df"][preview_columns].head(20),
                        use_container_width=True,
                        hide_index=True,
                    )

    with tab_copilot:
        render_copilot_tab(
            segment_counts=segment_counts,
            analysis_df=analysis_df,
            avg_churn_probability=avg_churn_probability,
            api_key=api_key,
        )

    with tab_memory_eval:
        render_memory_eval_tab(api_key=api_key)

else:
    st.markdown(
        '<div class="empty-state">请在左侧上传CSV文件，并点击 <strong>开始分析</strong> 加载仪表盘。</div>',
        unsafe_allow_html=True,
    )
