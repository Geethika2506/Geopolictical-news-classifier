# Architecture

## System Overview

The Geopolitical News Classifier is a two-stage pipeline for detecting macro-shock risk signals in news articles. It analyzes news about Iran, the US, and Israel to identify events that could impact global markets.

**Design Priority:** High precision to minimize false positives and analyst alert fatigue.

## Pipeline Architecture

```
Input CSV
    │
    ▼
[Stage 1: Triage - triage.py]
  Positive keyword match (regex, case-insensitive)
      │
      ▼
  Negative keyword filter (precision improvement)
      │
  ┌───┴───┐
  │       │
PASS    REJECT → default values → Output CSV
  │
  ▼
[Stage 2: LLM Classification - classifier.py]
  OpenAI API call with structured JSON output
      │
      ▼
[Deterministic Scoring - scoring.py]
  risk_score formula + confidence mapping
      │
      ▼
  Output CSV
```

## Stage Descriptions

### Stage 1: Keyword Triage (Deterministic)

**Module:** `triage.py`

**Purpose:** Fast, cost-free filtering to reduce LLM API calls.

**Process:**
1. **Pass 1 — Positive Keyword Matching:** Articles must contain at least one keyword from the 5 event categories (Hormuz, Kharg, Infrastructure, Coalition, Red Sea). Uses case-insensitive whole-word regex matching.

2. **Pass 2 — Negative Keyword Filtering:** Articles containing negative keywords (simulation, historical, fictional, etc.) are rejected unless they have 3+ positive keyword matches, which overrides the negative filter.

**Why triage before LLM:**
- **Cost Reduction:** ~70-80% of articles are rejected, avoiding expensive API calls
- **Speed:** Regex matching is orders of magnitude faster than LLM inference
- **Precision:** Negative keyword filter removes articles that mention events in non-operational contexts (retrospectives, simulations, speculation)

### Stage 2: LLM Classification

**Module:** `classifier.py`

**Purpose:** Nuanced analysis of candidate articles using GPT-4o.

**Process:**
1. Build structured prompt with event taxonomy and scoring guidelines
2. Call OpenAI API with `response_format={"type": "json_object"}`
3. Parse response and extract 5 component scores
4. Apply retry logic with exponential backoff for rate limits

**Why structured JSON output:**
- Reliable parsing without regex extraction
- Enforced schema compliance
- Reproducible format

### Stage 3: Deterministic Scoring

**Module:** `scoring.py`

**Purpose:** Apply fixed formulas to compute final scores.

**Formulas:**
```
risk_score = 0.45 × physical + 0.35 × escalation + 0.20 × evidence
confidence_score = 0.5 × evidence + 0.3 × signal + 0.2 × model
```

**Why deterministic post-processing:**
- **Reproducibility:** Same inputs always produce same outputs
- **Auditability:** Formulas are transparent and can be verified
- **Tunability:** Weights can be adjusted without retraining or re-prompting
- **Consistency:** LLM may vary scores across calls; formulas don't

## Module Responsibilities

| Module | Responsibility | LLM Calls |
|--------|---------------|-----------|
| `config.py` | Constants, keywords, weights | None |
| `io_csv.py` | CSV read/write, validation | None |
| `triage.py` | Keyword filtering | None |
| `prompt_builder.py` | Prompt construction | None |
| `classifier.py` | OpenAI API calls | Yes |
| `scoring.py` | Risk/confidence calculation | None |
| `utils.py` | Parsing, formatting, logging | None |
| `main.py` | Pipeline orchestration | None |

## Data Flow

1. **Input:** CSV with `pubDate`, `link`, `content`, `source_id`
2. **Triage Output:** Split into candidates (for LLM) and rejected (with defaults)
3. **LLM Output:** JSON with event labels and 5 component scores
4. **Scoring Output:** Final `risk_score` and `confidence` category
5. **Final Output:** Enriched CSV with all original fields plus classification results

## Error Handling

- **Missing API Key:** Raises `ValueError` with clear message
- **API Rate Limits:** Exponential backoff retry (max 3 attempts)
- **API Timeouts:** Same retry logic
- **JSON Parse Failures:** Falls back to default classification values
- **Missing CSV Columns:** Raises `ValueError` listing missing columns

## Design Decisions Summary

| Decision | Rationale |
|----------|-----------|
| Triage before LLM | Cost reduction, speed, precision |
| Negative keyword filter | Reduce false positives without LLM cost |
| Structured JSON output | Reliable parsing, schema enforcement |
| Deterministic scoring | Reproducibility, auditability |
| Conservative defaults | Spec requires high precision |
| Temperature = 0 | Maximize output consistency |
