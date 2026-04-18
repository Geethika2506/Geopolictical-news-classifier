# Classification Results & Improvement History

## Final Results Summary

| Metric | Value |
|--------|-------|
| **Total Articles Processed** | 438 |
| **Passed Triage (sent to LLM)** | 178 (41%) |
| **Rejected at Triage** | 260 (59%) |
| **High-Risk (≥0.60)** | 41 (9.4%) |
| **Medium-Risk (0.40–0.59)** | 10 (2.3%) |
| **Low-Risk (<0.40)** | 387 (88.4%) |
| **Total Tokens** | 319,756 |
| **Estimated Cost** | $1.02 |

---

## Improvement Progression

### Run 1: Initial Keywords
| Metric | Value |
|--------|-------|
| Passed Triage | 136 |
| Rejected | 302 |
| High-Risk | 31 |
| Medium-Risk | 6 |
| Low-Risk | 401 |

### Run 2: Added Negative Keywords (+32 keywords)
| Metric | Value | Change |
|--------|-------|--------|
| Passed Triage | 129 | -7 |
| Rejected | 309 | +7 |
| High-Risk | 31 | — |
| Medium-Risk | 5 | -1 |
| Low-Risk | 402 | +1 |

**What we added:** Financial/business noise filters, speculative terms, climate/energy transition terms.

### Run 3: Added Oil-Related Keywords (+40 keywords)
| Metric | Value | Change |
|--------|-------|--------|
| Passed Triage | 129 | — |
| Rejected | 309 | — |
| High-Risk | 32 | +1 |
| Medium-Risk | 7 | +2 |
| Low-Risk | 399 | -3 |

**What we added:** Oil tanker terms, infrastructure names (Aramco, ADNOC, Ghawar), oil market noise filters.

### Run 4: Full Keyword Expansion (+80 positive, +25 negative)
| Metric | Value | Change |
|--------|-------|--------|
| Passed Triage | 178 | +49 |
| Rejected | 260 | -49 |
| High-Risk | **42** | **+10** |
| Medium-Risk | 8 | +1 |
| Low-Risk | 388 | -11 |

**What we added:** Geopolitical actors, escalation language, Middle East locations, new event category.

---

## Keyword Improvements Detail

### Positive Keywords Added (by category)

#### Iranian Actors
```
Iran, Tehran, Khamenei, Raisi, IRGC, Quds Force, Revolutionary Guard,
Iranian navy, Iranian military, Persian Gulf, Iranian drone
```

#### Gulf State Actors
```
Saudi Arabia, MBS, Mohammed bin Salman, UAE, Qatar, Bahrain, Kuwait,
Aramco, ADNOC
```

#### Israel & Proxies
```
Israel, IDF, Netanyahu, Hezbollah, Hamas, Nasrallah, Iran proxy
```

#### US Military
```
US Navy, Fifth Fleet, CENTCOM, Pentagon, USS, aircraft carrier,
carrier strike group, US forces
```

#### Strategic Locations
```
Gulf of Oman, Arabian Sea, Shatt al-Arab, Bandar Abbas, Bushehr,
Assaluyeh, Jebel Ali, Jubail, Yanbu, Mina al-Ahmadi, Basra port,
Gaza, West Bank, Lebanon, Syria, Iraq, Yemen, Strait of Tiran
```

#### Oil Infrastructure
```
oil tanker, crude tanker, VLCC, supertanker, tanker seized,
oil terminal, petroleum terminal, oil field, oilfield, Ghawar,
Safaniya, Shaybah, Khurais, tank farm, oil storage, oil depot
```

#### Escalation Language
```
ultimatum, deadline, vows retaliation, crossed red line, act of war,
casus belli, provocation, brink of war, military action, unprecedented,
major escalation, emergency meeting, crisis talks, evacuate
```

#### Action Verbs
```
strikes, bombs, shells, fires upon, intercepts, shoots down,
seizes, captures, invades, occupies, deploys, storms, raids
```

### Negative Keywords Added (noise filters)

#### Financial/Business
```
earnings report, quarterly results, stock market, share price,
investor call, profit margin, market cap, trading session,
futures contract, oil futures, dividend, IPO, merger acquisition
```

#### Oil Market Routine
```
oil price, crude price, Brent crude, WTI, price per barrel,
oil demand, inventory report, EIA report, API report,
OPEC meeting, OPEC+ meeting, production quota, output agreement,
oil rally, oil slump, supply glut, oversupply
```

#### Opinion/Analysis
```
op-ed, editorial, opinion piece, commentary, according to analysts,
experts say, sources suggest, market analysts, industry experts
```

#### Historical References
```
during the 1980s, Gulf War, Iran-Iraq war, Desert Storm,
in retrospect, looking back, historically, decades ago
```

#### Routine Diplomacy
```
bilateral talks, state visit, summit meeting, negotiations continue,
dialogue, diplomatic channels, ambassador, embassy
```

#### Academic/Research
```
research paper, university study, academic, thesis, peer-reviewed
```

---

## New Event Category Added

### Regional Conflict Escalation
Captures Israel/Hezbollah/Hamas/Iran proxy conflicts that could disrupt oil supply.

**Keywords:**
```
Gaza, West Bank, Lebanon, Syria, Iraq, Hezbollah, Hamas, IDF, Israel,
Iran proxy, ground invasion, airstrikes, rocket barrage, missile launch,
retaliatory strike, cross-border attack, incursion, war declaration,
full-scale war, regional conflict, multi-front war, Strait of Tiran
```

---

## Top 5 Highest-Risk Articles (Validation)

### 1. Risk Score: 0.83
- **Events:** Hormuz Closure, Critical Gulf Infrastructure Attacks
- **Content:** Reports Strait of Hormuz closure by Iran + attack on Qatar's Ras Laffan LNG terminal
- **Assessment:** ✅ Correctly classified — confirmed operational disruption

### 2. Risk Score: 0.82
- **Events:** Hormuz Closure, Regional Conflict Escalation
- **Content:** "Largest disruption in history of global oil market" — Hormuz transit termination
- **Assessment:** ✅ Correctly classified — major supply disruption

### 3. Risk Score: 0.73
- **Events:** Hormuz Closure, Red Sea Escalation, Regional Conflict
- **Content:** Israel strikes Tehran, Saudi intercepts drones, Houthis involved
- **Assessment:** ✅ Correctly classified — multi-party regional escalation

### 4. Risk Score: 0.73
- **Events:** Red Sea Escalation, Regional Conflict
- **Content:** Houthi attacks, Red Sea "effectively closed to Western shippers"
- **Assessment:** ✅ Correctly classified — confirmed shipping disruption

### 5. Risk Score: 0.73
- **Events:** Hormuz Closure, Red Sea Escalation, Regional Conflict
- **Content:** Tehran missile strikes, US military deployment
- **Assessment:** ✅ Correctly classified — active conflict with infrastructure impact

---

## Low-Risk Validation (Correctly Filtered)

| Article | Risk | Why Low |
|---------|------|---------|
| Cherry Blossom Festival article | 0.00 | No relevant keywords |
| Blueberry Festival article | 0.00 | Rejected by "speculation" filter |
| Local Art Exhibition | 0.00 | No relevant keywords |

**Assessment:** ✅ Triage correctly filtering irrelevant content

---

## Quality Metrics

| Indicator | Status | Notes |
|-----------|--------|-------|
| High-risk selectivity | ✅ Good | 9.4% flagged — avoids alert fatigue |
| Low-risk majority | ✅ Good | 88.4% — expected for normal news flow |
| Clear risk separation | ✅ Good | Small medium-risk band (2.3%) |
| Top articles validated | ✅ Good | All 5 highest-risk are genuine threats |
| Noise filtering | ✅ Good | Art/festival articles correctly rejected |

---

## Cost Analysis

| Stage | Articles | API Calls | Est. Cost |
|-------|----------|-----------|-----------|
| Triage (free) | 438 | 0 | $0.00 |
| LLM Classification | 178 | 178 | $1.02 |
| **Total** | 438 | 178 | **$1.02** |

### Token Breakdown
| Type | Count |
|------|-------|
| Prompt Tokens | 290,815 |
| Completion Tokens | 28,941 |
| **Total Tokens** | **319,756** |

Triage saved ~260 API calls = **~$1.50 saved** per run.

---

## Pipeline Enhancements (v2)

### 1. Fixed Confidence Scores

**Problem:** Confidence column showed `NaN` in CSV output.

**Solution:** `compute_confidence()` now returns a tuple `(score, category)`:
```python
>>> compute_confidence(0.8, 0.7, 0.6)
(0.73, 'high')
```

**Output now includes:**
- `confidence_score` — numeric value 0.00–1.00
- `confidence` — category (`low`, `medium`, `high`)

---

### 2. Token Usage Tracking

**Added:** Real-time tracking of OpenAI API token consumption.

**Features:**
- Tracks `prompt_tokens`, `completion_tokens`, `total_tokens` per API call
- Logs usage summary after each classification batch
- Reports estimated cost using gpt-4o pricing ($2.50/1M input, $10/1M output)

**Sample output:**
```
Token usage - Prompt: 142,500, Completion: 35,600, Total: 178,100
Estimated cost: $0.7125 (input: $0.3563, output: $0.3560)
```

---

### 3. High-Risk Alerts

**Added:** Immediate console alerts when high-risk articles are detected.

**Trigger:** Articles with `risk_score >= 0.60`

**Sample output:**
```
======================================================================
🚨 HIGH-RISK ALERT: 42 article(s) detected!
======================================================================
  • [0.83] [high] Iran confirms Hormuz closure as regional conflict escalates...
  • [0.82] [high] Largest disruption in history of global oil market...
  • [0.73] [high] Israel strikes Tehran, Saudi intercepts drones...
======================================================================
```

**Benefits:**
- No need to wait for full pipeline completion
- Analysts can begin review while classification continues
- Clear visibility into critical findings
