from typing import Any, Dict, Optional

import pandas as pd
import requests
import streamlit as st


st.set_page_config(page_title="Mini AI Cold Email System", layout="wide")
st.title("Mini AI Cold Email System")
st.caption("FastAPI + Streamlit + Groq API")


with st.sidebar:
    st.header("API Settings")
    api_url = st.text_input("FastAPI URL", value="http://localhost:8000")
    st.markdown("Run backend first: `uvicorn app:app --reload --port 8000`")


def map_lead(row: pd.Series) -> Dict[str, Optional[str]]:
    return {
        "first_name": str(row.get("first name", "")).strip() or None,
        "last_name": str(row.get("last name", "")).strip() or None,
        "full_name": str(row.get("Complete Name", "")).strip() or None,
        "title": str(row.get("title", "")).strip() or None,
        "company": str(row.get("company", "")).strip() or None,
        "industry": str(row.get("industry", "")).strip() or None,
        "city": str(row.get("city", "")).strip() or None,
        "country": str(row.get("country", "")).strip() or None,
        "email": str(row.get("email", "")).strip() or None,
        "linkedin_url": str(row.get("linkedin url", "")).strip() or None,
        "website": str(row.get("website", "")).strip() or None,
    }


def call_generator(
    api_base: str,
    product_description: str,
    target_audience: str,
    goal: str,
    region: str,
    lead: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    payload = {
        "product_description": product_description,
        "target_audience": target_audience,
        "goal": goal,
        "region": region,
        "lead": lead,
    }
    response = requests.post(
        f"{api_base.rstrip('/')}/generate",
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def call_generator_from_csv(
    api_base: str,
    product_description: str,
    target_audience: str,
    goal: str,
    region: str,
    max_leads: int,
    csv_bytes: bytes,
    csv_name: str,
) -> Dict[str, Any]:
    response = requests.post(
        f"{api_base.rstrip('/')}/generate-from-csv",
        data={
            "product_description": product_description,
            "target_audience": target_audience,
            "goal": goal,
            "region": region,
            "max_leads": str(max_leads),
        },
        files={"csv_file": (csv_name, csv_bytes, "text/csv")},
        timeout=300,
    )
    response.raise_for_status()
    return response.json()


left, right = st.columns([1.25, 1])

# Track previous mode to detect changes
if "prev_mode" not in st.session_state:
    st.session_state.prev_mode = "Single Lead"
if "csv_loaded" not in st.session_state:
    st.session_state.csv_loaded = False
if "csv_bytes" not in st.session_state:
    st.session_state.csv_bytes = None
if "csv_name" not in st.session_state:
    st.session_state.csv_name = "leads.csv"
if "selected_batch_rows" not in st.session_state:
    st.session_state.selected_batch_rows = []

with left:
    st.subheader("Campaign Inputs")
    run_mode = st.radio(
        "Run Mode",
        ["Single Lead", "CSV Batch (2-10 leads)"],
        key="run_mode"  # ✅ CRITICAL: Persist across reruns
    )
    
    # Reset when mode changes
    if run_mode != st.session_state.prev_mode:
        st.session_state.prev_mode = run_mode
        st.rerun()
    
    product_description = st.text_area(
        "Product Description",
        value="ERP software for mid-sized companies that improves finance visibility, controls, and reporting.",
        height=130,
    )
    target_audience = st.text_input("Target Audience", value="CFOs")
    goal = st.text_input("Goal", value="Book a discovery call")
    region = st.text_input("Region", value="UAE")

    st.markdown("### CSV Upload")
    selected_lead = None
    selected_csv_bytes = None
    selected_csv_name = "leads.csv"
    
    uploaded_csv = st.file_uploader("Upload leads CSV", type=["csv"], help="CSV must contain lead details")
    if uploaded_csv is not None:
        try:
            csv_bytes = uploaded_csv.getvalue()
            csv_name = uploaded_csv.name
            df = pd.read_csv(pd.io.common.BytesIO(csv_bytes))
            
            if len(df) == 0:
                st.error("CSV file is empty. Please upload a CSV with at least one lead.")
                st.session_state.csv_loaded = False
            else:
                # ✅ PERSIST CSV STATE IN SESSION
                st.session_state.csv_loaded = True
                st.session_state.csv_bytes = csv_bytes
                st.session_state.csv_name = csv_name
                selected_csv_bytes = csv_bytes
                selected_csv_name = csv_name
                
                st.success(f"✅ Loaded {len(df)} lead rows from CSV")
                
                # Show all rows in the CSV with scrollable view
                st.markdown("**📊 All Available Rows in CSV:**")
                st.dataframe(df, width='stretch', height=400)

                if run_mode == "Single Lead":
                    st.markdown("**Select which row to use for generation:**")
                    lead_index = st.number_input(
                        "Choose lead row index (0 to {})".format(len(df) - 1),
                        min_value=0,
                        max_value=max(0, len(df) - 1),
                        value=0,
                        step=1,
                    )
                    selected_row = df.iloc[int(lead_index)]
                    selected_lead = map_lead(selected_row)
                    
                    st.markdown(f"**Selected Row #{lead_index} Details:**")
                    st.json(selected_lead)
                else:
                    st.markdown("**Select which rows to process:**")
                    # Create list of row options with preview
                    row_options = []
                    for idx in range(len(df)):
                        company = str(df.iloc[idx].get("company", "")).strip() or "N/A"
                        name = str(df.iloc[idx].get("Complete Name", "")).strip() or str(df.iloc[idx].get("first name", "")).strip() or "N/A"
                        row_options.append(f"Row {idx}: {name} @ {company}")
                    
                    selected_rows = st.multiselect(
                        "Choose rows to process",
                        options=list(range(len(df))),
                        format_func=lambda x: row_options[x],
                        default=list(range(min(3, len(df))))
                    )
                    
                    if not selected_rows:
                        st.warning("Please select at least one row to process.")
                        selected_rows = None
                    else:
                        # Store selected rows for later use
                        st.session_state.selected_batch_rows = selected_rows
        except Exception as exc:
            st.error(f"Could not parse CSV: {exc}")
            st.session_state.csv_loaded = False
    else:
        st.session_state.csv_loaded = False

    run_btn = st.button("Generate Cold Email Package", type="primary")

with right:
    st.subheader("Task Coverage")
    st.markdown(
        """
- Complete cold email generation
- 3-5 subject lines with score + reason
- UAE cultural rewrite (formal, relationship-led)
- Personalization for Ahmed (CFO, logistics, Dubai)
- Iteration after low reply rates (before vs after)
- Short system-thinking write-up
        """
    )

if run_btn:
    # ✅ Use session state values (PERSISTED via keys)
    current_run_mode = st.session_state.run_mode
    persistent_csv_loaded = st.session_state.csv_loaded
    persistent_csv_bytes = st.session_state.csv_bytes
    persistent_csv_name = st.session_state.csv_name
    selected_batch_rows = st.session_state.get("selected_batch_rows", [])
    
    # Validate required fields
    if not product_description.strip() or not target_audience.strip():
        st.error("❌ Please provide product description and target audience.")
    elif not persistent_csv_loaded:
        st.error("❌ CSV file is required. Please upload a CSV file.")
    elif current_run_mode == "Single Lead" and selected_lead is None:
        st.error("❌ Please select a lead.")
    else:
        if current_run_mode == "CSV Batch (2-10 leads)":
            if not persistent_csv_loaded:
                st.error("❌ CSV file is required for batch mode.")
                st.stop()
            if not selected_batch_rows:
                st.error("❌ Please select at least one row to process.")
                st.stop()
            
            with st.spinner("Running multi-lead pipeline with Groq..."):
                try:
                    # Filter CSV to only include selected rows
                    df_full = pd.read_csv(pd.io.common.BytesIO(persistent_csv_bytes))
                    df_filtered = df_full.iloc[selected_batch_rows]
                    
                    # Convert filtered dataframe back to CSV bytes
                    filtered_csv_bytes = df_filtered.to_csv(index=False).encode()
                    
                    batch = call_generator_from_csv(
                        api_base=api_url,
                        product_description=product_description,
                        target_audience=target_audience,
                        goal=goal,
                        region=region,
                        max_leads=len(selected_batch_rows),
                        csv_bytes=filtered_csv_bytes,
                        csv_name=persistent_csv_name,
                    )
                except Exception as exc:
                    st.error(f"❌ Batch request failed: {exc}")
                    st.stop()

            st.success(f"✅ Batch complete for {batch.get('processed_count', 0)} leads")
            
            for i, result in enumerate(batch.get("results", []), start=1):
                st.markdown(f"---")
                st.markdown(f"### 📬 Lead Result #{i}")
                with st.container(border=True):
                    st.markdown(result.get("pretty_output", ""))
        else:
            with st.spinner("Calling Groq and generating outputs..."):
                try:
                    result = call_generator(
                        api_base=api_url,
                        product_description=product_description,
                        target_audience=target_audience,
                        goal=goal,
                        region=region,
                        lead=selected_lead,
                    )
                except Exception as exc:
                    st.error(f"❌ Request failed: {exc}")
                    st.write("Full error details:", exc)
                    st.stop()

            st.success("Generation complete")

            # Section 1: Original Cold Email
            st.markdown("---")
            st.markdown("**📧 1) Original Cold Email**")
            with st.container(border=True):
                email_text = result.get("original_email", "")
                st.markdown(email_text)

            # Section 2: Subject Lines
            st.markdown("---")
            st.markdown("**🎯 2) Subject Lines (Scored)**")
            subject_rows = result.get("subject_lines", [])
            if subject_rows:
                st.dataframe(pd.DataFrame(subject_rows), width="stretch")
            else:
                st.warning("No subject lines returned.")

            # Section 3: UAE Cultural Rewrite
            st.markdown("---")
            st.markdown("**🌍 3) UAE Cultural Rewrite**")
            with st.container(border=True):
                uae_text = result.get("uae_version", "")
                st.markdown(uae_text)

            st.markdown("**📝 Transformation Details:**")
            st.json(result.get("uae_transformation", {}))

            st.markdown("**🔄 What Changed / Why / Reply Impact:**")
            for idx, item in enumerate(result.get("uae_change_explanations", []), start=1):
                st.markdown(
                    f"{idx}. **What changed:** {item.get('what_changed', '')}  \n"
                    f"   **Why:** {item.get('why_changed', '')}  \n"
                    f"   **📊 Reply probability impact:** {item.get('reply_probability_impact', '')}"
                )

            # Section 4: Personalized Opening
            st.markdown("---")
            st.markdown("**💡 4) Personalized Opening**")
            with st.container(border=True):
                st.markdown(result.get("personalized_opening", ""))

            # Section 5: Low Reply Analysis
            st.markdown("---")
            st.markdown("**⚠️ 5) Low Reply Analysis**")
            for idx, item in enumerate(result.get("failure_analysis", []), start=1):
                st.markdown(f"**{idx}.** {item}")

            # Section 6: Iteration
            st.markdown("---")
            st.markdown("**🔄 6) Iteration After Low Reply Rate**")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**❌ Before**")
                with st.container(border=True):
                    st.markdown(result.get("iteration_before", ""))
            with col2:
                st.markdown("**✅ After**")
                with st.container(border=True):
                    st.markdown(result.get("iteration_after", ""))

            st.markdown("**💭 Changes Made:**")
            for idx, item in enumerate(result.get("iteration_change_explanations", []), start=1):
                st.markdown(f"**{idx}.** {item.get('change', '')}  \n_Why:_ {item.get('why', '')}")

            # Section 7: System Thinking
            st.markdown("---")
            st.markdown("**🧠 7) System Thinking**")
            meta = result.get("system_thinking", {})
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**📋 Prompt Design**")
                st.info(meta.get('prompt_design', ''))
            with col2:
                st.markdown("**✅ Quality Control**")
                st.info(meta.get('quality_guardrails', ''))
            
            col3, col4 = st.columns(2)
            with col3:
                st.markdown("**📈 How to Improve**")
                st.info(meta.get('improvement_over_time', ''))
            with col4:
                st.markdown("**⚠️ Biggest Limitation**")
                st.warning(meta.get('biggest_limitation', ''))

            # Demo Output
            st.markdown("---")
            st.markdown("**📄 Final Output**")
            with st.container(border=True):
                st.markdown(result.get("pretty_output", ""))

            with st.expander("🔍 Raw Model Output (Debug)"):
                st.text(result.get("raw_model_output", ""))
