"""CSV file processing and lead extraction utilities."""

from io import BytesIO
from typing import List

import pandas as pd
from fastapi import HTTPException

from models import LeadProfile


async def read_csv_and_extract_leads(csv_bytes: bytes, max_leads: int) -> List[LeadProfile]:
    """Read CSV file and extract lead profiles.
    
    Args:
        csv_bytes: CSV file content as bytes
        max_leads: Maximum number of leads to extract (1-10)
        
    Returns:
        List of LeadProfile objects extracted from CSV
        
    Raises:
        HTTPException: If CSV is empty, invalid, or contains no valid leads with required data
    """
    if max_leads < 1:
        max_leads = 1
    if max_leads > 10:
        max_leads = 10

    try:
        df = pd.read_csv(BytesIO(csv_bytes))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to read CSV: {exc}")
    
    if len(df) == 0:
        raise HTTPException(status_code=400, detail="CSV file is empty. Please provide a CSV with at least one lead.")

    leads: List[LeadProfile] = []
    invalid_lead_count = 0
    
    for idx, row in df.head(max_leads).iterrows():
        lead = LeadProfile(
            first_name=str(row.get("first name", "")).strip() or None,
            last_name=str(row.get("last name", "")).strip() or None,
            full_name=str(row.get("Complete Name", "")).strip() or None,
            title=str(row.get("title", "")).strip() or None,
            company=str(row.get("company", "")).strip() or None,
            industry=str(row.get("industry", "")).strip() or None,
            city=str(row.get("city", "")).strip() or None,
            country=str(row.get("country", "")).strip() or None,
            email=str(row.get("email", "")).strip() or None,
            linkedin_url=str(row.get("linkedin url", "")).strip() or None,
            website=str(row.get("website", "")).strip() or None,
        )
        
        # Validate lead has required identifying information
        has_name = lead.first_name or lead.last_name or lead.full_name
        has_company = lead.company
        has_email = lead.email
        
        if not (has_name or has_company or has_email):
            invalid_lead_count += 1
            continue
            
        leads.append(lead)
    
    if len(leads) == 0:
        raise HTTPException(
            status_code=400, 
            detail=f"CSV contains {len(df)} rows but none have required lead data. Each lead must have at least: name, company, or email address."
        )
    
    if invalid_lead_count > 0:
        import warnings
        warnings.warn(f"Skipped {invalid_lead_count} leads with insufficient data (missing name, company, and email)")

    return leads
