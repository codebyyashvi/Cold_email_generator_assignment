"""Utility functions for output processing and validation."""

from typing import Any, Dict, List

from models import SubjectLine


def normalize_output(data: Dict[str, Any], fallback_opening: str) -> Dict[str, Any]:
    """Normalize and validate model output with fallback defaults."""
    subjects = data.get("subject_lines", [])
    normalized_subjects: List[Dict[str, Any]] = []
    for item in subjects[:5]:
        score = item.get("score_1_to_10", 7)
        try:
            score = int(score)
        except (TypeError, ValueError):
            score = 7
        score = max(1, min(score, 10))
        normalized_subjects.append(
            {
                "subject": str(item.get("subject", "")).strip(),
                "score_1_to_10": score,
                "reason": str(item.get("reason", "")).strip(),
                "style": str(item.get("style", "")).strip() or None,
            }
        )

    if len(normalized_subjects) < 3:
        normalized_subjects.extend(
            [
                {
                    "subject": "Idea for improving finance visibility in UAE operations",
                    "score_1_to_10": 7,
                    "reason": "Neutral and relevant to CFO priorities without sounding pushy.",
                    "style": "curiosity-based",
                },
                {
                    "subject": "A practical ERP approach for mid-sized finance teams",
                    "score_1_to_10": 8,
                    "reason": "Clear value framing that matches buyer intent.",
                    "style": "benefit-driven",
                },
                {
                    "subject": "Possible fit for your reporting and controls roadmap",
                    "score_1_to_10": 8,
                    "reason": "Relationship-first phrasing with collaborative tone.",
                    "style": "relationship-focused",
                },
                {
                    "subject": "Could tighter close cycles improve visibility next quarter?",
                    "score_1_to_10": 7,
                    "reason": "Question format can trigger curiosity and engagement.",
                    "style": "question-based",
                },
                {
                    "subject": "How finance teams cut reporting delays by up to 30%",
                    "score_1_to_10": 8,
                    "reason": "Concrete metric framing improves credibility.",
                    "style": "data-driven",
                },
            ]
        )
        normalized_subjects = normalized_subjects[:5]

    return {
        "original_email": str(data.get("original_email", "")).strip(),
        "subject_lines": normalized_subjects,
        "uae_version": str(data.get("uae_version", "")).strip(),
        "uae_change_explanations": data.get("uae_change_explanations", []),
        "uae_transformation": data.get("uae_transformation", {}),
        "personalized_opening": str(data.get("personalized_opening", fallback_opening)).strip(),
        "failure_analysis": data.get("failure_analysis", []),
        "iteration_before": str(data.get("iteration_before", "")).strip(),
        "iteration_after": str(data.get("iteration_after", "")).strip(),
        "iteration_change_explanations": data.get("iteration_change_explanations", []),
        "raw_model_output": str(data.get("raw_model_output", "")).strip(),
    }


def render_pretty_output(payload: Dict[str, Any]) -> str:
    """Render normalized output as human-readable formatted string."""
    subject_lines = payload.get("subject_lines", [])
    uae_changes = payload.get("uae_change_explanations", [])
    iter_changes = payload.get("iteration_change_explanations", [])

    parts = [
        "=== MINI AI COLD EMAIL OUTPUT ===",
        "",
        "1) Original Email",
        payload.get("original_email", ""),
        "",
        "2) Subject Lines",
    ]

    for idx, row in enumerate(subject_lines, start=1):
        style = row.get("style", "")
        style_suffix = f" | Style: {style}" if style else ""
        parts.append(
            f"{idx}. {row.get('subject', '')} | Score: {row.get('score_1_to_10', '')}/10{style_suffix}"
        )
        parts.append(f"   Why: {row.get('reason', '')}")

    parts.extend(
        [
            "",
            "3) UAE Version",
            payload.get("uae_version", ""),
            "",
            "4) UAE Change Logic",
        ]
    )

    for idx, row in enumerate(uae_changes, start=1):
        parts.append(f"{idx}. Changed: {row.get('what_changed', '')}")
        parts.append(f"   Why: {row.get('why_changed', '')}")
        parts.append(f"   Reply Impact: {row.get('reply_probability_impact', '')}")

    parts.extend(
        [
            "",
            "5) Failure Analysis",
        ]
    )

    for idx, row in enumerate(payload.get("failure_analysis", []), start=1):
        parts.append(f"{idx}. {row}")

    parts.extend(
        [
            "",
            "6) Iteration Before",
            payload.get("iteration_before", ""),
            "",
            "7) Iteration After",
            payload.get("iteration_after", ""),
            "",
            "8) Iteration Change Logic",
        ]
    )

    for idx, row in enumerate(iter_changes, start=1):
        parts.append(f"{idx}. {row.get('change', '')}")
        parts.append(f"   Why: {row.get('why', '')}")

    return "\n".join(parts)


def has_hard_cta(text: str) -> bool:
    """Check if text contains hard call-to-action phrases."""
    low = text.lower()
    hard_phrases = [
        "schedule a call",
        "book a call",
        "quick call",
        "jump on a call",
        "let's talk",
        "let me know a time",
        "are you free tomorrow",
    ]
    return any(phrase in low for phrase in hard_phrases)
