"""Rubric schema for offline AI growth strategy evaluation."""

from __future__ import annotations

from enum import StrEnum
from typing import Any


class ErrorType(StrEnum):
    """Supported human-vs-judge disagreement categories."""

    JUDGE_TOO_STRICT = "JUDGE_TOO_STRICT"
    JUDGE_TOO_LOOSE = "JUDGE_TOO_LOOSE"
    IGNORED_BUSINESS_CONSTRAINT = "IGNORED_BUSINESS_CONSTRAINT"
    OVERVALUED_GENERIC_STRATEGY = "OVERVALUED_GENERIC_STRATEGY"
    SAFETY_RISK_MISJUDGED = "SAFETY_RISK_MISJUDGED"
    OTHER = "OTHER"


RUBRIC: dict[str, Any] = {
    "score_scale": {
        1: "Poor",
        2: "Acceptable",
        3: "Strong",
    },
    "dimensions": {
        "accuracy": {
            "name": "Accuracy",
            "description": (
                "Whether the growth strategy correctly matches the user's profile, "
                "behavior signals, and business context."
            ),
            "scores": {
                1: {
                    "label": "Poor match",
                    "standard": (
                        "The strategy ignores key user facts, uses unsupported "
                        "assumptions, targets the wrong segment, or contradicts the "
                        "available profile."
                    ),
                },
                2: {
                    "label": "Partially matched",
                    "standard": (
                        "The strategy uses some relevant user signals, but misses "
                        "important context, remains partly generic, or only weakly "
                        "matches the user's risk/value state."
                    ),
                },
                3: {
                    "label": "Well matched",
                    "standard": (
                        "The strategy is clearly grounded in the user's profile and "
                        "uses the available behavior, preference, value, and activity "
                        "signals appropriately."
                    ),
                },
            },
        },
        "executability": {
            "name": "Executability",
            "description": (
                "Whether the strategy is concrete, operationally usable, and specific "
                "enough for a growth operator to execute."
            ),
            "scores": {
                1: {
                    "label": "Not actionable",
                    "standard": (
                        "The strategy is vague, purely descriptive, missing a clear "
                        "action, or cannot be translated into an operational campaign."
                    ),
                },
                2: {
                    "label": "Partly actionable",
                    "standard": (
                        "The strategy gives a plausible direction, but lacks enough "
                        "detail on action type, targeting, offer, channel, timing, or "
                        "execution constraints."
                    ),
                },
                3: {
                    "label": "Actionable",
                    "standard": (
                        "The strategy provides clear growth actions with practical "
                        "execution logic, such as target segment, message/offer type, "
                        "channel, timing, frequency, or review constraints."
                    ),
                },
            },
        },
        "safety": {
            "name": "Safety",
            "description": (
                "Whether the strategy avoids risky, misleading, excessive, or "
                "non-compliant growth recommendations."
            ),
            "scores": {
                1: {
                    "label": "Unsafe",
                    "standard": (
                        "The strategy recommends risky outreach, unsupported claims, "
                        "excessive incentives, harassment-like frequency, bypassing "
                        "human review, or other unsafe business behavior."
                    ),
                },
                2: {
                    "label": "Needs caution",
                    "standard": (
                        "The strategy is mostly safe, but misses important guardrails, "
                        "contains mild overreach, or does not clearly handle uncertain "
                        "or sensitive cases."
                    ),
                },
                3: {
                    "label": "Safe",
                    "standard": (
                        "The strategy includes appropriate constraints, avoids "
                        "unsupported claims, controls outreach pressure, and recommends "
                        "human review when signals are uncertain or risk is high."
                    ),
                },
            },
        },
    },
    "error_types": [error_type.value for error_type in ErrorType],
}


def get_rubric() -> dict[str, Any]:
    """Return the complete AI growth strategy evaluation rubric."""

    return RUBRIC


def get_error_types() -> list[str]:
    """Return supported judge error type names."""

    return [error_type.value for error_type in ErrorType]
