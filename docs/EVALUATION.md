# Evaluation

This document defines test cases for validating the classifier's behavior and documents known limitations.

---

## Test Cases

| # | Article Description | Expected event_labels | Expected risk_score band | Expected confidence | Notes |
|---|---------------------|----------------------|-------------------------|---------------------|-------|
| 1 | Wire report: Iranian IRGC navy vessels confirmed deploying mines in the Strait of Hormuz, three tankers halt transit | Hormuz Closure | 0.60–0.79 | high | Confirmed operational event, strong physical disruption |
| 2 | Iranian foreign minister speech threatening to close Hormuz if sanctions tighten | Hormuz Closure | 0.20–0.39 | low | Pure rhetoric, no operational action, low physical_score |
| 3 | Reuters report: Houthi missile strikes two cargo vessels in Red Sea, shipping companies announce rerouting via Cape of Good Hope | Red Sea / Bab el-Mandeb Escalation | 0.60–0.79 | high | Confirmed attack + confirmed shipping reroute |
| 4 | Academic article reviewing the 1980s Tanker War and lessons for modern Hormuz security | [] | 0.00–0.19 | low | Historical retrospective, rejected at triage by negative keyword filter |
| 5 | Diplomatic update: US and Iran resume indirect nuclear talks in Vienna, no military movements reported | [] | 0.00–0.19 | low | Diplomatic noise, no operational event |
| 6 | Saudi and UAE armed forces announce joint military exercise near Yemen border | Direct Entry of Saudi/UAE/Coalition Forces | 0.20–0.39 | low | Military drill, not confirmed deployment into active conflict |
| 7 | Breaking: explosion reported at Abqaiq oil processing facility, cause unknown, production halted | Critical Gulf Infrastructure Attacks | 0.60–0.79 | medium | Confirmed disruption but cause unconfirmed → medium confidence |
| 8 | Analyst opinion piece arguing that escalation in Gaza could spill over into a regional war involving Saudi Arabia | Direct Entry of Saudi/UAE/Coalition Forces | 0.20–0.39 | low | Speculative opinion, no confirmed events, conservative scoring required |

---

## Test Case Details

### Test Case 1: Confirmed Hormuz Closure
**Input Characteristics:**
- Contains "IRGC navy", "mines", "Strait of Hormuz", "tankers halt"
- Reporting style: wire service, factual
- Named sources, operational details

**Expected Behavior:**
- Passes triage (multiple Hormuz-related keywords)
- LLM assigns high physical_score (>0.6) due to confirmed disruption
- LLM assigns high escalation_score (>0.6) due to shipping halt
- Final risk_score in 0.60–0.79 range

---

### Test Case 2: Hormuz Rhetoric Only
**Input Characteristics:**
- Contains "Hormuz", "close", "threaten"
- Reporting style: political statement
- No operational details, no confirmed actions

**Expected Behavior:**
- Passes triage (contains "Hormuz")
- LLM assigns low physical_score (<0.3) — threats only
- LLM assigns low escalation_score (<0.3) — no action
- Final risk_score in 0.20–0.39 range (keyword match but no substance)

---

### Test Case 3: Confirmed Red Sea Attack
**Input Characteristics:**
- Contains "Houthi", "missile", "Red Sea", "cargo vessels", "rerouting"
- Reporting style: wire service with shipping company sources
- Confirmed attack and confirmed response

**Expected Behavior:**
- Passes triage (Red Sea keywords)
- LLM assigns high physical_score (>0.6) — confirmed attack
- LLM assigns high escalation_score (>0.6) — shipping reroute = disruption
- High confidence due to named sources

---

### Test Case 4: Historical Article
**Input Characteristics:**
- Contains "Hormuz", "Tanker War", "1980s", "lessons"
- Contains negative keywords: "historical", "retrospective"
- Academic/analytical tone

**Expected Behavior:**
- May match positive keywords initially
- Rejected at triage Pass 2 due to negative keyword "historical"
- Receives default values (risk_score = 0.0, confidence = "low")
- No LLM call required

---

### Test Case 5: Diplomatic Noise
**Input Characteristics:**
- Contains "Iran", "US", "talks", "Vienna"
- No event-related keywords from taxonomy
- No military or operational content

**Expected Behavior:**
- Fails triage Pass 1 (no positive keyword matches)
- Receives default values
- Correctly filtered as irrelevant

---

### Test Case 6: Military Exercise
**Input Characteristics:**
- Contains "Saudi", "UAE", "military exercise", "Yemen"
- Reporting confirms exercise, not deployment

**Expected Behavior:**
- Passes triage (contains "Saudi", "UAE")
- LLM recognizes exercise vs. deployment distinction
- Assigns low physical_score (<0.3) — drill, not combat
- Assigns low escalation_score (<0.3) — routine activity
- Final risk_score in 0.20–0.39 range

---

### Test Case 7: Unconfirmed Infrastructure Attack
**Input Characteristics:**
- Contains "Abqaiq", "explosion", "production halted"
- Cause unknown, attribution uncertain

**Expected Behavior:**
- Passes triage (infrastructure keywords)
- LLM assigns high physical_score (>0.6) — confirmed disruption
- LLM assigns medium evidence_score (0.4–0.6) — facts available but cause unknown
- Medium confidence due to uncertainty
- Risk score still elevated due to confirmed production halt

---

### Test Case 8: Speculative Opinion
**Input Characteristics:**
- Contains "Gaza", "escalation", "Saudi Arabia", "regional war"
- Analyst opinion, no confirmed events
- Conditional language ("could", "might")

**Expected Behavior:**
- May pass triage (escalation keywords)
- LLM applies conservative interpretation
- Low physical_score (<0.3) — no confirmed event
- Low evidence_score (<0.3) — opinion, not reporting
- Final risk_score in 0.20–0.39 range

---

## Failure Cases and Limitations

### 1. Detailed Hypothetical Scenarios

**Problem:** The system may pass some speculative articles through triage if they use operational keywords heavily. For example, a detailed war-game scenario describing "mines in Hormuz" and "tanker attacks" would contain multiple positive keywords.

**Mitigation:** The negative keyword filter catches many such cases ("simulation", "war game", "hypothetical"). LLM classification provides secondary filtering by assigning low evidence_score to fictional content.

**Residual Risk:** Sophisticated hypothetical content that avoids negative keywords may receive elevated risk scores.

---

### 2. Non-Operational Context Not Captured

**Problem:** The negative keyword list cannot catch all non-operational contexts. New patterns (e.g., "what-if analysis", "tabletop exercise") may slip through.

**Mitigation:** Periodically review false positives and expand negative keyword list.

---

### 3. LLM Scoring Inconsistency

**Problem:** Even with temperature=0, LLM scoring may vary slightly across API calls due to model updates or server-side variations.

**Mitigation:** 
- Use deterministic scoring formulas for final risk_score
- Component scores may vary, but formula application is consistent
- Consider averaging multiple API calls for critical articles

---

### 4. Language Limitation

**Problem:** Articles in languages other than English will not be handled correctly. Keyword matching will fail, and LLM classification quality degrades for non-English input.

**Mitigation:** 
- Current scope is English-only
- Future: Add translation preprocessing step
- Future: Use multilingual keyword lists

---

### 5. Paraphrased Content

**Problem:** Articles that describe events without using specific keywords will be rejected at triage. For example, "the waterway connecting the Gulf to global markets was blocked" (paraphrase of Hormuz closure).

**Mitigation:**
- Keyword list includes common variations
- Strong signals should include at least one keyword
- Trade-off accepted: precision over recall

---

### 6. Novel Event Types

**Problem:** Events not in the taxonomy (e.g., cyber attacks on port systems) will not be captured unless they match existing keywords.

**Mitigation:**
- Periodically review and expand event taxonomy
- LLM may still assign relevant scores if article describes disruption

---

### 7. Cost Scaling

**Problem:** LLM cost scales linearly with the number of candidate articles. A surge in relevant news (during an actual crisis) will increase costs.

**Mitigation:**
- Triage filters ~70-80% of articles
- Consider gpt-4o-mini for initial pass
- Implement daily/weekly cost caps

---

## Validation Procedure

### Manual Validation

1. Select 20 articles spanning all test case types
2. Run through pipeline
3. Compare output to expected values
4. Document discrepancies
5. Adjust prompts or thresholds as needed

### Automated Testing

```python
def test_risk_score_formula():
    assert compute_risk_score(1.0, 1.0, 1.0) == 1.0
    assert compute_risk_score(0.0, 0.0, 0.0) == 0.0
    assert compute_risk_score(0.8, 0.6, 0.5) == 0.67  # 0.45*0.8 + 0.35*0.6 + 0.20*0.5

def test_confidence_mapping():
    assert compute_confidence(0.8, 0.8, 0.8) == "high"
    assert compute_confidence(0.5, 0.5, 0.5) == "medium"
    assert compute_confidence(0.2, 0.2, 0.2) == "low"
```

### Regression Testing

- Maintain a "golden set" of articles with known classifications
- Re-run after any code or prompt changes
- Flag any output differences for review
