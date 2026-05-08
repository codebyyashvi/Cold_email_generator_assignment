# Mini AI Cold Email System

This project implements a simple working system using **Python + FastAPI + Streamlit + Groq API**.

It uses a **multi-step AI pipeline** (not a single call):

1. Base cold email generation
2. Subject line generation + scoring
3. UAE cultural rewrite + structured transformation rationale
4. Personalization line generation
5. Low-reply analysis + improved iteration

## Demo Video

🎬 **[Watch the system in action on Loom](https://www.loom.com/share/168a5f4d5ba84332a8e7063d14ee0f5d)** (3-5 minutes)

## What It Covers

- Generate a complete cold email
- Generate 3-5 subject lines with score (1-10) + reasons
- Rewrite for UAE business context
- Return structured UAE transformation details (`tone_shift`, `cta_change`, `language_change`, `relationship_focus`)
- Explain what changed, why, and expected reply-rate impact
- Personalize opening for Ahmed (CFO, logistics, Dubai)
- Iterate after low reply rates (before vs after + change rationale)
- Accept lead data from CSV and use it for personalization
- Process CSV directly through `POST /generate-from-csv` for 2-3 leads

## Files

- `app.py`: FastAPI backend and multi-step prompt pipeline
- `streamlit_app.py`: Streamlit UI
- `requirements.txt`: Dependencies
- `.env.example`: Environment variables template

## Setup

1. Create and activate a virtual environment
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.env` from `.env.example` and set:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=llama-3.3-70b-versatile
```

## Run

**Prerequisites:**
- Ensure `.env` file is configured with your `GROQ_API_KEY`
- Virtual environment activated

**1. Start API server (Terminal 1):**

```bash
python -m uvicorn app:app --reload --port 8000
```

**2. Start UI (Terminal 2):**

```bash
python -m streamlit run streamlit_app.py
```

**3. Test the system:**

Open the Streamlit URL (typically `http://localhost:8501`) and test with:

- **Product:** ERP software for mid-sized companies
- **Target audience:** CFOs
- **Region:** UAE
- **Goal:** Book a discovery call

You can also upload your CSV to personalize by lead row.

---

## System Thinking & Design

### Prompt Design Strategy

Instead of relying on a single large prompt, I designed the system as a **multi-step pipeline**, where each step solves a specific sub-problem:

1. **Base Email Generation**
   * Generates a structured cold email (intro → value → CTA)
   * Focus: clarity and relevance to target audience

2. **Subject Line Generation + Scoring**
   * Produces 5 subject lines using different angles:
     * curiosity
     * benefit-driven
     * question-based
     * data-driven
     * relationship-based
   * Each is scored independently (1–10) with reasoning
     → avoids ranking bias and gives explainability

3. **UAE Cultural Adaptation**
   * Rewrites email for UAE business context:
     * softer CTA (less aggressive)
     * more formal tone
     * relationship-first framing
   * Also returns structured transformation:
     * tone_shift
     * CTA_change
     * language_change
     * relationship_focus

4. **Personalization Layer**
   * Uses lead-specific fields (name, role, company, location)
   * Generates a **context-aware opening line**
   * Example logic:
     * CFO → focus on finance visibility, reporting
     * logistics industry → mention operational efficiency
     * Dubai/UAE → align with regional business tone

5. **Failure Analysis + Iteration**
   * Simulates low reply scenarios
   * Identifies issues like:
     * generic messaging
     * weak CTA
     * lack of personalization
   * Produces improved version with **before vs after comparison**

**Why this design?**
Breaking the task into steps improves:
* controllability
* debuggability
* consistency of outputs

---

### Model Choice

I used **Groq (LLaMA 3.3 70B)** because:

* very fast inference (important for multi-step pipeline)
* good balance of reasoning + cost efficiency

Trade-off:
* slightly less consistent formatting vs GPT-4 → handled via JSON cleaning and validation

---

### Quality Assurance & Output Validation

To ensure reliable outputs:

* **Strict JSON parsing**
  * Removes markdown/code blocks before parsing
* **Fallback handling**
  * Missing subject lines → inject default high-quality ones
* **Score normalization**
  * Enforces integer range (1–10)
* **CTA validation**
  * Detects overly aggressive CTAs and rewrites for UAE tone
* **Pipeline resilience**
  * If one step partially fails, system continues with safe defaults

---

### Improvement Roadmap

If extended further:

1. **A/B Testing**
   * Generate multiple variants → track open/reply rates

2. **Feedback Loop**
   * Connect with CRM/email tools (e.g., HubSpot)
   * Learn which subject lines and tones perform best

3. **Lead Enrichment**
   * Use APIs (Apollo, Clearbit) for deeper personalization

4. **Prompt Optimization**
   * Adapt prompts based on winning patterns

5. **Fine-tuning**
   * Train smaller model on successful email examples

---

### Biggest Limitation

The system currently **does not have real performance feedback**.

* Subject line scores and improvements are based on heuristics
* No real open/reply rate data is used

**Impact:**
* Outputs are reasonable but not optimized for actual conversion

**Future Fix:**
* Integrate with email platforms or CRM
* Use real engagement data to refine prompts and scoring
