"""Prompt generation and content construction utilities."""

import json
from typing import Any, Dict

from models import GenerationRequest


def system_thinking_summary() -> Dict[str, str]:
    """Return summary of system thinking and methodology."""
    return {
        "prompt_design": (
            "I split generation into five focused prompts: base email, subject lines, UAE rewrite, "
            "personalized opener, and low-reply diagnosis + iteration."
        ),
        "quality_guardrails": (
            "Each step requires strict JSON, followed by score normalization and required-field checks to "
            "reduce malformed outputs and missing sections."
        ),
        "improvement_over_time": (
            "Track open/reply outcomes by segment, run A/B tests on subject lines and CTA style, "
            "and feed winning patterns back into prompts."
        ),
        "biggest_limitation": (
            "Without historical CRM outcomes and recipient-level context, the model still makes assumptions "
            "about what messaging will perform best."
        ),
    }


def build_personalized_opening(req: GenerationRequest) -> str:
    """Build a personalized opening line based on lead profile."""
    lead = req.lead
    if lead and (lead.first_name or lead.full_name):
        name = lead.first_name or lead.full_name or "Ahmed"
        title = lead.title or "CFO"
        company = lead.company or "your company"
        city = lead.city or "Dubai"
        return (
            f"Dear {name}, as {title} at {company} in {city}, you likely balance "
            "cost control, working capital visibility, and operational reliability across teams."
        )

    return (
        "Dear Ahmed, as CFO of a logistics company in Dubai, you likely balance "
        "cost discipline, cash-flow visibility, and on-time operations across multiple moving parts."
    )


def get_base_email_prompt(req: GenerationRequest, lead_json: Dict[str, Any]) -> str:
    """Generate prompt for base email creation."""
    return f"""
Generate JSON:
{{"original_email": "..."}}

Task:
- Product description: {req.product_description}
- Target audience: {req.target_audience}
- Goal: {req.goal}
- Region: {req.region}
- Lead context: {json.dumps(lead_json)}

Rules:
- Professional B2B tone.
- Practical, concise, and credible language.
- Include a clear but polite CTA.
"""


def get_subject_lines_prompt(original_email: str) -> str:
    """Generate prompt for subject line generation."""
    return f"""
Generate JSON:
{{"subject_lines": [{{"subject": "...", "style": "...", "score_1_to_10": 1, "reason": "..."}}]}}

Based on this email:
{original_email}

Rules:
- Produce exactly 5 subject lines.
- Use these styles exactly once each:
  1) curiosity-based
  2) benefit-driven
  3) question-based
  4) data-driven
  5) relationship-focused
- Score each INDEPENDENTLY from 1 to 10 based on:
  * Likelihood to achieve high open rates (40%+ in B2B)
  * Subject line clarity and relevance to email content
  * Personalization level and emotional resonance
  * NOT by ranking them - score each on absolute quality, not relative ranking
  * Some scores may be similar (e.g., 7, 8, 7, 6, 8) if quality is comparable
- Explain each score briefly (mention specific reason for the score).
"""


def get_uae_rewrite_prompt(original_email: str) -> str:
    """Generate prompt for UAE market email rewrite."""
    return f"""
Generate JSON:
{{
  "uae_version": "...",
  "uae_transformation": {{
    "tone_shift": "...",
    "cta_change": "...",
    "language_change": "...",
    "relationship_focus": "..."
  }},
  "uae_change_explanations": [
    {{"what_changed": "...", "why_changed": "...", "reply_probability_impact": "..."}}
  ]
}}

Rewrite this email for UAE business communication:
{original_email}

Rules:
- Formal, respectful tone.
- Avoid direct/aggressive sales language.
- Use soft, indirect CTA.
- Emphasize relationship-building over immediate selling.
- Avoid casual expressions.
- Must be substantially transformed, not a minor rewrite.
"""


def get_uae_cta_fix_prompt(uae_version: str) -> str:
    """Generate prompt to fix hard CTA in UAE version."""
    return f"""
Generate JSON:
{{
	"uae_version": "...",
	"uae_transformation": {{
		"tone_shift": "...",
		"cta_change": "...",
		"language_change": "...",
		"relationship_focus": "..."
	}},
	"uae_change_explanations": [
		{{"what_changed": "...", "why_changed": "...", "reply_probability_impact": "..."}}
	]
}}

This UAE rewrite still has a direct CTA. Rewrite it again to remove direct ask language
like schedule/book/quick call and replace with soft, optional next steps.

Current version to fix:
{uae_version}

Rules:
- Keep formal and respectful UAE business tone.
- Use indirect CTAs such as sharing a short note, exchanging priorities, or requesting guidance.
- Keep relationship-first framing.
"""


def get_personalization_prompt(
    lead_json: Dict[str, Any], personalized_opening_hint: str
) -> str:
    """Generate prompt for personalized opening creation."""
    return f"""
Generate JSON:
{{"personalized_opening": "..."}}

Write one opening line personalized for:
- Name: Ahmed
- Role: CFO
- Company type: Logistics company
- City: Dubai

If lead context is available, use it naturally: {json.dumps(lead_json)}
Suggested baseline: {personalized_opening_hint}

Rules:
- Mention role-specific pains (cash flow visibility, margin control, reporting reliability).
- Make it specific to logistics operations and CFO priorities in UAE.
- Avoid generic phrasing like "you likely balance...".
- Keep it formal and specific.
"""


def get_iteration_prompt(original_email: str) -> str:
    """Generate prompt for failure analysis and iteration."""
    return f"""
Generate JSON:
{{
  "failure_analysis": ["..."],
  "iteration_before": "...",
  "iteration_after": "...",
  "iteration_change_explanations": [
    {{"change": "...", "why": "..."}}
  ]
}}

Task:
1) Analyze why this email may have low reply rates.
2) Show the existing version as iteration_before.
3) Produce a stronger iteration_after.
4) Explain what changed and why it should improve replies.

Email to analyze:
{original_email}

Rules:
- Analysis should be concrete.
- Improve clarity, relevance, and friction reduction.
- Keep professional UAE-friendly tone.
"""
