# H9loop TriForge

**Idea in. App out.**  
Built for **H9loop** (www.h9loop.com) — Exercise 3 of the H9loop Building AI Agents course.

> **Free tier: do not enter confidential or client information.**  
> Real client or customer data must not be submitted through a Free Tier demonstration without an appropriate privacy and POPIA assessment.

## Prerequisites

- Python 3.10 or higher
- VS Code on Windows (or macOS/Linux)
- A Google Gemini API key from a **Free Tier** project in Google AI Studio

## Verify Your Gemini API Free Tier Project

Before running TriForge:

1. Open **Google AI Studio** and sign in with your Google account.
2. Go to **API Keys** and check the project linked to your key.
3. Confirm that the project shows **Free** tier / no paid Cloud Billing account attached.
4. TriForge never assumes a request is free merely because `gemini-3.6-flash` has a Free Tier—you must verify manually in Google AI Studio that paid billing is disabled on your project.
5. Do not change `MODEL = "gemini-3.6-flash"` in `config.py` unless your Free Tier project requires another confirmed Free Tier Flash model.

## Installation (Windows VS Code)

Open the project folder in VS Code, open a PowerShell or Command Prompt terminal, and run:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configure `.env`

1. Copy `.env.example` to `.env`:
   ```powershell
   copy .env.example .env
   ```
2. Open `.env` and replace the placeholder with your actual key:
   ```text
   GEMINI_API_KEY=your_actual_key_here
   ```
3. Never commit `.env` to Git (`.gitignore` excludes `.env` and `output/`).

## Run Unit Tests

```powershell
python -m unittest discover -s tests
```

## Start TriForge

```powershell
streamlit run app.py
```

## Workflow

`Product Idea → PLAN → Human Approval → DESIGN → Human Approval → BUILD PLAN → Human Approval → APPLICATION CODE → Verification → Final Report`

All generated artifacts are saved under `output/<project>/`:
- `01_plan/` — `prd.md`, `user_stories.md`, `feature_priority.md`, `architecture.md`
- `02_design/` — `design_system.md`, `screen_specs.md`, `prototype.html`, `accessibility.md`
- `03_build/` — `build_plan.md` and plain HTML/CSS/JS application files (`index.html`, etc.)
- `report.md` and `last_run.json`
