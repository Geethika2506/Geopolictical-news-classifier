# Implementation Plan

This document outlines the implementation steps and rationale for key design decisions in the geopolitical news classifier.

---

## Implementation Steps

### Step 1: Configuration Setup (`config.py`)

**Tasks:**
- Define OpenAI model and API key from environment
- Create EVENT_KEYWORDS dictionary with 5 event categories
- Create NEGATIVE_KEYWORDS list for false positive reduction
- Define RISK_WEIGHTS and CONFIDENCE_WEIGHTS
- Set POSITIVE_OVERRIDE_THRESHOLD

**Rationale:** Centralizing configuration allows easy tuning without code changes.

---

### Step 2: CSV I/O (`io_csv.py`)

**Tasks:**
- Implement `load_csv()` with column validation
- Implement `save_csv()` with directory creation
- Add original index tracking for row order preservation

**Rationale:** Robust I/O ensures data integrity and clear error messages.

---

### Step 3: Keyword Triage (`triage.py`)

**Tasks:**
- Implement positive keyword matching (whole-word, case-insensitive)
- Implement negative keyword filtering with override logic
- Return (candidates_df, rejected_df) tuple
- Assign default values to rejected articles

**Rationale:** See Decision 1 below.

---

### Step 4: Prompt Construction (`prompt_builder.py`)

**Tasks:**
- Build structured prompt with full event taxonomy
- Include scoring rules and calibration notes
- Include matched keywords as context
- Specify exact JSON schema for response

**Rationale:** Explicit taxonomy anchors the model to operational definitions.

---

### Step 5: LLM Classification (`classifier.py`)

**Tasks:**
- Initialize OpenAI client with API key
- Implement single article classification with retry logic
- Use `response_format={"type": "json_object"}`
- Implement graceful fallback for failures
- Add progress logging

**Rationale:** See Decisions 4 and 5 below.

---

### Step 6: Scoring Functions (`scoring.py`)

**Tasks:**
- Implement `compute_risk_score()` with exact formula
- Implement `compute_confidence()` with category mapping
- Handle None/NaN values gracefully

**Rationale:** See Decision 3 below.

---

### Step 7: Utilities (`utils.py`)

**Tasks:**
- Implement `safe_parse_json()` with markdown fence stripping
- Implement `format_list_field()` for CSV serialization
- Implement `setup_logging()` for stdout logging

**Rationale:** Robust parsing handles LLM output variations.

---

### Step 8: Main Pipeline (`main.py`)

**Tasks:**
- Parse CLI arguments (--input, --output)
- Orchestrate pipeline stages in order
- Merge candidates and rejected, preserving row order
- Print summary statistics

**Rationale:** Clean CLI interface for production use.

---

## Key Design Decisions

### Decision 1: Keyword Triage Before LLM

**Why:**
- **Cost Reduction:** GPT-4o costs ~$5-15/1M tokens. If 70% of articles are irrelevant, triage saves 70% of API costs.
- **Speed:** Regex matching processes thousands of articles per second vs. seconds per article for LLM.
- **Precision:** Many articles mention geopolitical terms in non-operational contexts. Early filtering improves signal quality.

**Trade-off:** May miss articles that paraphrase events without using specific keywords. Acceptable given precision priority.

---

### Decision 2: Negative Keyword Filter

**Why:**
- Keyword matching alone produces false positives for historical retrospectives, war game analyses, fictional scenarios
- Negative keywords detect these contexts without LLM cost
- Override threshold (3+ positive keywords) ensures strong signals aren't incorrectly filtered

**Implementation:**
```python
if negative_match and positive_count < 3:
    reject()  # Weak positive + negative context
else:
    pass()    # Strong positive or no negative context
```

---

### Decision 3: Deterministic Scoring Formulas

**Why:**
- **Reproducibility:** Same component scores always produce same risk_score
- **Auditability:** Analysts can verify calculations manually
- **Tunability:** Weights can be adjusted based on backtesting without changing LLM prompt
- **Consistency:** LLM may assign different final scores to identical articles; formulas don't

**Alternative Rejected:** Asking LLM to output final risk_score directly. Abandoned due to observed variance.

---

### Decision 4: Structured JSON Output

**Why:**
- `response_format={"type": "json_object"}` enforces valid JSON
- Schema is defined in prompt, not inferred
- Eliminates need for regex extraction or fuzzy parsing

**Implementation:**
```python
response = client.chat.completions.create(
    model="gpt-4o",
    response_format={"type": "json_object"},
    ...
)
```

---

### Decision 5: Conservative Defaults for Failures

**Why:**
- Spec requires high precision (avoid false positives)
- Failed API calls should not be classified as high risk
- Default to low risk, low confidence when uncertain

**Default Values:**
```python
{
    "event_labels": [],
    "risk_score": 0.0,
    "confidence": "low",
    "rationale": "Classification failed."
}
```

---

### Decision 6: Temperature = 0

**Why:**
- Maximizes output consistency across identical inputs
- Reduces variance in score assignments
- Production systems benefit from predictability

**Trade-off:** May miss creative interpretations. Acceptable given precision focus.

---

## Testing Checklist

- [ ] Empty input CSV → graceful error
- [ ] Missing columns → clear error message
- [ ] No positive keyword matches → all rejected
- [ ] All positive matches → all passed to LLM
- [ ] API timeout → retry with backoff
- [ ] API failure after retries → default values assigned
- [ ] Row order preserved in output
- [ ] Risk scores match formula exactly
- [ ] Confidence categories match thresholds exactly

---

## Future Improvements

1. **Two-Tier Model Approach:** Use gpt-4o-mini for initial classification, escalate to gpt-4o only for articles with risk_score > 0.40.

2. **Batch API Calls:** Use OpenAI's batch endpoint for cost reduction when latency is acceptable.

3. **Keyword Expansion:** Automatically expand keyword lists using embedding similarity.

4. **Multi-Language Support:** Add translation step for non-English articles.

5. **Real-Time Processing:** Implement streaming ingestion with Redis queue.
