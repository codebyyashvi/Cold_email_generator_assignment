"""Email generation pipeline orchestration."""

import json
import os
from typing import Any, Dict

from fastapi import HTTPException
from openai import OpenAI

from llm import groq_json_call
from models import GenerationRequest
from prompts import (
    build_personalized_opening,
    get_base_email_prompt,
    get_iteration_prompt,
    get_personalization_prompt,
    get_subject_lines_prompt,
    get_uae_cta_fix_prompt,
    get_uae_rewrite_prompt,
)
from utils import has_hard_cta, normalize_output, render_pretty_output


def run_pipeline(req: GenerationRequest) -> Dict[str, Any]:
    """Run the complete email generation pipeline."""
    client: OpenAI
    from llm import get_client

    client = get_client()
    model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()

    lead_json = req.lead.model_dump() if req.lead else {}
    personalized_opening_hint = build_personalized_opening(req)

    system_prompt = (
        "You are an expert B2B cold email strategist for UAE and GCC markets. "
        "Return strict JSON only and follow every constraint exactly."
    )

    # Step 1: Generate base email
    email_step = groq_json_call(
        client,
        model_name,
        system_prompt,
        get_base_email_prompt(req, lead_json),
    )
    original_email = str(email_step.get("original_email", "")).strip()
    if not original_email:
        raise HTTPException(status_code=502, detail="Email generation step returned empty output.")

    # Step 2: Generate subject lines
    subject_step = groq_json_call(
        client,
        model_name,
        system_prompt,
        get_subject_lines_prompt(original_email),
    )

    # Step 3: Generate UAE version
    uae_step = groq_json_call(
        client,
        model_name,
        system_prompt,
        get_uae_rewrite_prompt(original_email),
    )

    # Check if UAE version has hard CTA and fix if needed
    uae_version_candidate = str(uae_step.get("uae_version", "")).strip()
    if has_hard_cta(uae_version_candidate):
        uae_step = groq_json_call(
            client,
            model_name,
            system_prompt,
            get_uae_cta_fix_prompt(uae_version_candidate),
        )

    # Step 4: Generate personalized opening
    personalization_step = groq_json_call(
        client,
        model_name,
        system_prompt,
        get_personalization_prompt(lead_json, personalized_opening_hint),
    )

    # Step 5: Iteration and failure analysis
    iteration_step = groq_json_call(
        client,
        model_name,
        system_prompt,
        get_iteration_prompt(original_email),
    )

    # Combine all results
    combined = {
        "original_email": original_email,
        "subject_lines": subject_step.get("subject_lines", []),
        "uae_version": str(uae_step.get("uae_version", "")).strip(),
        "uae_change_explanations": uae_step.get("uae_change_explanations", []),
        "uae_transformation": uae_step.get("uae_transformation", {}),
        "personalized_opening": str(
            personalization_step.get("personalized_opening", personalized_opening_hint)
        ).strip(),
        "failure_analysis": iteration_step.get("failure_analysis", []),
        "iteration_before": str(iteration_step.get("iteration_before", original_email)).strip(),
        "iteration_after": str(iteration_step.get("iteration_after", "")).strip(),
        "iteration_change_explanations": iteration_step.get("iteration_change_explanations", []),
        "raw_model_output": "\n\n".join(
            [
                email_step.get("_raw", ""),
                subject_step.get("_raw", ""),
                uae_step.get("_raw", ""),
                personalization_step.get("_raw", ""),
                iteration_step.get("_raw", ""),
            ]
        ).strip(),
    }

    # Normalize output
    normalized = normalize_output(combined, personalized_opening_hint)

    if not normalized["original_email"] or not normalized["uae_version"] or not normalized["iteration_after"]:
        raise HTTPException(status_code=502, detail="Pipeline returned incomplete required output.")

    # Finalize transformation details
    transformation = normalized.get("uae_transformation", {})
    if not isinstance(transformation, dict):
        transformation = {}

    normalized["uae_transformation"] = {
        "tone_shift": str(transformation.get("tone_shift", "Tone shifted to formal and respectful language.")).strip(),
        "cta_change": str(transformation.get("cta_change", "CTA softened to an optional, low-pressure next step.")).strip(),
        "language_change": str(
            transformation.get("language_change", "Removed casual and overly direct phrasing.")
        ).strip(),
        "relationship_focus": str(
            transformation.get("relationship_focus", "Message reframed around long-term collaboration and trust.")
        ).strip(),
    }

    # Ensure failure analysis is valid
    failure_analysis = normalized.get("failure_analysis", [])
    if not isinstance(failure_analysis, list) or not failure_analysis:
        normalized["failure_analysis"] = [
            "Value proposition was too generic for the recipient's priorities.",
            "CTA likely required too much commitment for a first interaction.",
            "The message did not sufficiently signal local relevance and trust.",
        ]

    normalized["pretty_output"] = render_pretty_output(normalized)
    return normalized
