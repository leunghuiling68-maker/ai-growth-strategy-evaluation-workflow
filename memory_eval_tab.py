"""
Streamlit UI for Memory & Evaluation (plug-in tab).

Step 1: mock evaluation only, button-triggered runs, read-only DB history display.
"""

from __future__ import annotations

import json
import sqlite3
from typing import Any

ME_MEMORY_SYNC_COUNT = "me_memory_sync_count"
ME_MEMORY_SYNC_ERROR = "me_memory_sync_error"
ME_MEMORY_USER_ID = "me_memory_user_id"
ME_MEMORY_PREVIEW_TEXT = "me_memory_preview_text"
ME_EVAL_SUMMARY_MOCK = "me_eval_summary_mock"
ME_EVAL_RUNNING = "me_eval_running"

EVAL_RESULTS_TABLE = "eval_results"
RECENT_EVAL_LIMIT = 20


def _me_section_header(title: str, subtitle: str | None = None) -> None:
    """Local section heading (avoids ui_components badge keys)."""
    import streamlit as st

    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


def _list_recent_eval_results(limit: int = RECENT_EVAL_LIMIT) -> list[dict[str, Any]]:
    """Read recent rows from eval_results (read-only)."""
    from evaluation_pipeline import db_path, init_eval_db

    rows: list[dict[str, Any]] = []
    db = db_path()
    if not db.exists():
        return rows

    with sqlite3.connect(db) as conn:
        init_eval_db(conn)
        cursor = conn.execute(
            f"""
            SELECT
                run_id, case_id, mode, overall_passed, safety_passed,
                retry_count, fallback_used, created_at, judge_result_json
            FROM {EVAL_RESULTS_TABLE}
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        for row in cursor.fetchall():
            judge: dict[str, Any] = {}
            try:
                judge = json.loads(row[8]) if row[8] else {}
            except json.JSONDecodeError:
                judge = {}

            hallucination = judge.get("hallucination", {})
            rows.append(
                {
                    "run_id": row[0],
                    "case_id": row[1],
                    "mode": row[2],
                    "overall_passed": bool(row[3]),
                    "safety_passed": bool(row[4]),
                    "retry_count": int(row[5]),
                    "fallback_used": bool(row[6]),
                    "created_at": row[7],
                    "hallucination_detected": bool(hallucination.get("detected", False)),
                    "summary": judge.get("summary", ""),
                }
            )
    return rows


def _render_memory_sync_section() -> None:
    import streamlit as st

    from memory_system import csv_path, load_user_memories_from_csv

    _me_section_header(
        "Memory Sync",
        subtitle="Load user_personalized_features.csv into ai_workflow.db (user_memory).",
    )

    st.caption(f"CSV path: {csv_path()}")

    if st.button("Sync Memory from CSV", key="me_btn_sync_memory", type="secondary"):
        try:
            count = load_user_memories_from_csv()
            st.session_state[ME_MEMORY_SYNC_COUNT] = count
            st.session_state.pop(ME_MEMORY_SYNC_ERROR, None)
            st.success(f"Synced {count} user memories.")
        except Exception as exc:
            st.session_state[ME_MEMORY_SYNC_ERROR] = str(exc)
            st.error(f"Memory sync failed: {exc}")

    if ME_MEMORY_SYNC_COUNT in st.session_state:
        st.info(f"Last sync: {st.session_state[ME_MEMORY_SYNC_COUNT]} users written.")
    if st.session_state.get(ME_MEMORY_SYNC_ERROR):
        st.warning(st.session_state[ME_MEMORY_SYNC_ERROR])


def _render_memory_lookup_section() -> None:
    import streamlit as st

    from memory_system import get_user_memory

    _me_section_header(
        "User Memory Lookup",
        subtitle="Fetch one user profile memory by User_ID (e.g. #1).",
    )

    if "me_input_user_id" not in st.session_state:
        st.session_state["me_input_user_id"] = "#1"

    st.text_input("User_ID", key="me_input_user_id", placeholder="#1")

    if st.button("Load User Memory", key="me_btn_load_memory", type="secondary"):
        user_id = str(st.session_state.get("me_input_user_id", "#1")).strip() or "#1"
        st.session_state[ME_MEMORY_USER_ID] = user_id
        block = get_user_memory(user_id)
        if block is None:
            st.session_state[ME_MEMORY_PREVIEW_TEXT] = ""
            st.warning(f"No memory found for {user_id!r}.")
        else:
            st.session_state[ME_MEMORY_PREVIEW_TEXT] = block

    preview = st.session_state.get(ME_MEMORY_PREVIEW_TEXT)
    if preview:
        st.text_area(
            "Memory preview",
            value=preview,
            height=220,
            disabled=True,
        )


def _render_mock_eval_metrics(summary: dict[str, Any]) -> None:
    import streamlit as st

    st.markdown("**Last mock run — aggregate**")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total cases", summary.get("total_cases", 0))
    m2.metric("Passed", summary.get("passed", 0))
    m3.metric("Failed", summary.get("failed", 0))
    m4.metric("Fallback count", summary.get("fallback_count", 0))

    st.markdown("**Per case**")
    for item in summary.get("results", []):
        judge = item.get("judge_result", {})
        hallucination = judge.get("hallucination", {})
        fallback_used = bool(
            item.get("fallback_used")
            or judge.get("judge_meta", {}).get("fallback_used", False)
        )
        detected = bool(hallucination.get("detected", False))
        overall = bool(item.get("overall_passed", False))
        retry_count = int(item.get("retry_count", 0))
        case_id = item.get("case_id", "unknown")
        scenario = item.get("mock_scenario") or "—"

        with st.expander(f"{case_id} ({scenario})", expanded=False):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("overall_passed", "PASS" if overall else "FAIL")
            c2.metric("fallback_used", "Yes" if fallback_used else "No")
            c3.metric("hallucination.detected", "Yes" if detected else "No")
            c4.metric("retry_count", retry_count)

            if fallback_used:
                st.warning("Judge used fail-closed fallback.")
            if detected:
                st.error("Hallucination flagged.")
                claims = hallucination.get("unsupported_claims", [])
                if claims:
                    st.write("Unsupported claims:", claims)
            if overall and not fallback_used and not detected:
                st.success("Case passed evaluation.")


def _render_mock_evaluation_section() -> None:
    import streamlit as st

    from evaluation_pipeline import (
        USE_MOCK_LLM,
        build_mock_cases,
        build_real_cases,
        run_evaluation_pipeline,
    )

    _me_section_header(
       "Real Evaluation",
       subtitle="Run real DeepSeek judge evaluation on grounded cases.",
        
    )

   

    st.caption("Real DeepSeek judge evaluation enabled.")
    # TODO: add real evaluation button later

    st.divider()
    st.caption("Run real DeepSeek judge evaluation on grounded cases.")
    running = st.session_state.get(ME_EVAL_RUNNING, False)
    if st.button(
        "Run Real Evaluation",
        key="me_btn_run_mock_eval",
        type="primary",
        disabled=running,
    ):
        st.session_state[ME_EVAL_RUNNING] = True
        try:
            with st.spinner("Running real DeepSeek judge evaluation..."):
                summary = run_evaluation_pipeline(cases=build_real_cases())
                # TODO: add real evaluation mode later
            st.session_state[ME_EVAL_SUMMARY_MOCK] = summary
            st.success(
                f"Mock evaluation finished: {summary.get('passed', 0)} passed, "
                f"{summary.get('failed', 0)} failed."
            )
        except Exception as exc:
            st.error(f"Mock evaluation failed: {exc}")
        finally:
            st.session_state[ME_EVAL_RUNNING] = False

    summary = st.session_state.get(ME_EVAL_SUMMARY_MOCK)
    if summary:
        _render_mock_eval_metrics(summary)


def _render_recent_eval_results_section() -> None:
    import streamlit as st

    from evaluation_pipeline import db_path

    _me_section_header(
        "Recent eval_results",
        subtitle=f"Read-only last {RECENT_EVAL_LIMIT} rows from {db_path().name}.",
    )

    records = _list_recent_eval_results()
    if not records:
        st.info("No evaluation records in database yet. Run mock evaluation to create rows.")
        return

    st.dataframe(
        [
            {
                "created_at": r["created_at"],
                "case_id": r["case_id"],
                "mode": r["mode"],
                "overall_passed": r["overall_passed"],
                "fallback_used": r["fallback_used"],
                "hallucination.detected": r["hallucination_detected"],
                "retry_count": r["retry_count"],
                "safety_passed": r["safety_passed"],
            }
            for r in records
        ],
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Summaries (latest rows)", expanded=False):
        for r in records[:5]:
            st.markdown(f"**{r['case_id']}** · {r['created_at']}")
            st.write(r.get("summary") or "—")


def render_memory_eval_tab(api_key: str | None = None) -> None:
    """
    Render the Memory & Evaluation plug-in tab.

    Parameters
    ----------
    api_key:
        Reserved for future real-mode evaluation (unused in step 1).
    """
    import streamlit as st

    _ = api_key

    _me_section_header(
        "Memory & Evaluation",
        subtitle="User memory sync, lookup, and mock-only evaluation pipeline.",
    )

    _render_memory_sync_section()
    st.divider()
    _render_memory_lookup_section()
    st.divider()
    _render_mock_evaluation_section()
    st.divider()
    _render_recent_eval_results_section()


if __name__ == "__main__":
    import streamlit as st

    st.set_page_config(page_title="Memory & Eval (dev)", layout="wide")
    render_memory_eval_tab()
