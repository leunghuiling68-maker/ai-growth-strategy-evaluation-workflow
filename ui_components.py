"""
Reusable UI components and styles for the growth analytics dashboard.
"""

import html

import streamlit as st

from llm_client import DeepSeekAPIError

BADGE_STYLES = {
    "high_risk": {
        "label": "High Risk",
        "bg": "#fef2f2",
        "color": "#b91c1c",
        "border": "#fecaca",
    },
    "healthy": {
        "label": "Healthy",
        "bg": "#f0fdf4",
        "color": "#15803d",
        "border": "#bbf7d0",
    },
    "attention": {
        "label": "Attention Needed",
        "bg": "#fffbeb",
        "color": "#b45309",
        "border": "#fde68a",
    },
    "ai_generated": {
        "label": "AI Generated",
        "bg": "#eff6ff",
        "color": "#1d4ed8",
        "border": "#bfdbfe",
    },
}


def inject_dashboard_styles():
    pass


def render_section_header(title, subtitle=None, badges=None):
    """Render a section header with optional subtitle and badges."""
    badge_html = ""
    if badges:
        badge_parts = []
        for key in badges:
            style = BADGE_STYLES[key]
            label = html.escape(style["label"])
            badge_parts.append(
                f"""<span class="status-badge" style="
                    background:{style['bg']};
                    color:{style['color']};
                    border-color:{style['border']};
                ">{label}</span>"""
            )
        badge_html = f'<div class="badge-row">{"".join(badge_parts)}</div>'

    subtitle_html = ""
    if subtitle:
        subtitle_html = f'<p class="panel-subtitle">{html.escape(subtitle)}</p>'

    st.markdown(
        f"""
        <div class="section-header">
            <p class="panel-title">{html.escape(title)}</p>
            {badge_html}
        </div>
        {subtitle_html}
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label, value, accent_color, value_text=None):
    """Render a single KPI card."""
    display_value = value_text if value_text is not None else f"{value:,}"
    safe_label = html.escape(label)
    safe_value = html.escape(str(display_value))
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left: 4px solid {accent_color};">
            <p class="kpi-label" title="{safe_label}">{safe_label}</p>
            <p class="kpi-value" title="{safe_value}">{safe_value}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_grid(cards, columns=None):
    """
    Render KPI cards using native Streamlit metrics.
    """

    column_count = columns or len(cards)
    cols = st.columns(column_count)

    for idx, card in enumerate(cards):
        with cols[idx % column_count]:
            label = card.get("label", "")
            value = card.get("value_text", card.get("value", ""))
            st.metric(label=label, value=value)


def render_loading_skeleton(message="Generating AI response..."):
    """Show a loading skeleton while AI content is being generated."""
    st.markdown('<div class="skeleton-block"></div>', unsafe_allow_html=True)
    st.markdown(f'<p class="loading-note">{html.escape(message)}</p>', unsafe_allow_html=True)


def run_ai_generation(status_label, skeleton_message, generate_fn):
    """
    Run an AI task with loading UI, timeout-safe error handling,
    and a clear completion state.
    """
    with st.spinner(status_label):
        render_loading_skeleton(skeleton_message)

        try:
            result = generate_fn()
            return result

        except DeepSeekAPIError as exc:
            st.error(exc.user_message)
            return None


def get_health_badge(avg_churn_probability, predicted_high_risk, total_users):
    """Determine business health badge from churn metrics."""
    if total_users == 0:
        return "attention"

    risk_rate = predicted_high_risk / total_users

    if avg_churn_probability >= 0.35 or risk_rate >= 0.2:
        return "high_risk"
    if avg_churn_probability >= 0.15 or risk_rate >= 0.08:
        return "attention"
    return "healthy"
