# Data Model

This document defines the three data schemas used in the pipeline: input CSV, intermediate LLM JSON, and output CSV.

---

## Input CSV Schema

The input CSV must contain exactly these columns:

| Column | Type | Description |
|--------|------|-------------|
| `pubDate` | string (datetime) | Publication date/time of the article |
| `link` | string (URL) | URL to the original article |
| `content` | string | Full text content of the article |
| `source_id` | string | Identifier for the news source |

### Example

```csv
pubDate,link,content,source_id
2026-03-29 14:36:00,https://example.com/article1,"Article text here...",reuters
2026-03-29 15:00:00,https://example.com/article2,"Another article...",bloomberg
```

### Validation Rules

- All four columns must be present
- `content` should contain meaningful text (empty content will be rejected at triage)
- No specific format required for `pubDate` (preserved as-is in output)

---

## Intermediate LLM JSON Schema

The LLM returns a JSON object with the following structure:

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `event_labels` | array[string] | See taxonomy | List of matched event categories |
| `physical_score` | float | 0.0–1.0 | Evidence of physical disruption |
| `escalation_score` | float | 0.0–1.0 | Regional/multinational escalation signal |
| `evidence_score` | float | 0.0–1.0 | Factual quality of reporting |
| `signal_score` | float | 0.0–1.0 | Internal consistency of article |
| `model_score` | float | 0.0–1.0 | Model's confidence in classification |
| `rationale` | string | — | Brief explanation of decision |
| `keywords_used` | array[string] | — | Keywords that informed the decision |

### Event Taxonomy

Valid values for `event_labels`:

1. **Hormuz Closure** — Physical disruption of the Strait of Hormuz
2. **Kharg/Khark Attack or Seizure** — Attack on Kharg Island oil terminal
3. **Critical Gulf Infrastructure Attacks** — Strikes on refineries, plants, pipelines
4. **Direct Entry of Saudi/UAE/Coalition Forces** — Confirmed military deployment
5. **Red Sea / Bab el-Mandeb Escalation** — Houthi attacks, shipping disruption

### Example Response

```json
{
  "event_labels": ["Hormuz Closure", "Red Sea / Bab el-Mandeb Escalation"],
  "physical_score": 0.75,
  "escalation_score": 0.65,
  "evidence_score": 0.80,
  "signal_score": 0.70,
  "model_score": 0.75,
  "rationale": "Article confirms tanker attacks in Hormuz and Houthi missile strikes on cargo vessels. Multiple named sources and operational details provided.",
  "keywords_used": ["Hormuz", "tanker attack", "Houthis", "Red Sea", "shipping reroute"]
}
```

### Scoring Guidelines

| Score Range | Interpretation |
|-------------|----------------|
| 0.0–0.3 | Rhetoric, speculation, threats only |
| 0.3–0.6 | Credible threat with some military movement |
| 0.6–1.0 | Confirmed operational event with details |

---

## Output CSV Schema

The output CSV contains all input columns plus 5 enriched columns:

| Column | Type | Description |
|--------|------|-------------|
| `pubDate` | string | (preserved from input) |
| `link` | string | (preserved from input) |
| `content` | string | (preserved from input) |
| `source_id` | string | (preserved from input) |
| `event_labels` | string | Python list as string, e.g., `"['Hormuz Closure']"` |
| `risk_score` | float | 0.00–1.00, computed via weighted formula |
| `confidence` | string | `"low"`, `"medium"`, or `"high"` |
| `rationale` | string | Short explanation of classification |
| `keywords_detected` | string | Python list as string of matched keywords |

### Example Output Row

```csv
pubDate,link,content,source_id,event_labels,risk_score,confidence,rationale,keywords_detected
2026-03-29 14:36:00,https://example.com/article1,"Article text...",reuters,"['Hormuz Closure']",0.72,high,"Confirmed tanker attack in Strait of Hormuz with multiple casualties.","['Hormuz', 'tanker attack', 'shipping halt']"
```

### Default Values for Rejected Articles

Articles that fail triage receive these values:

| Column | Default Value |
|--------|---------------|
| `event_labels` | `"[]"` |
| `risk_score` | `0.0` |
| `confidence` | `"low"` |
| `rationale` | `"No relevant keywords detected during triage."` |
| `keywords_detected` | `"[]"` |

---

## Score Computation

### Risk Score Formula

```
risk_score = 0.45 × physical_score + 0.35 × escalation_score + 0.20 × evidence_score
```

- Rounded to 2 decimal places
- Clipped to [0.0, 1.0]

### Confidence Score Formula

```
confidence_score = 0.5 × evidence_score + 0.3 × signal_score + 0.2 × model_score
```

Mapped to category:
- `>= 0.70` → `"high"`
- `>= 0.40` → `"medium"`
- `< 0.40` → `"low"`

---

## Risk Score Interpretation

| Range | Meaning | Recommended Action |
|-------|---------|-------------------|
| 0.00–0.19 | Background political noise | Monitor, no alert |
| 0.20–0.39 | Relevant tension, no clear shock | Add to watchlist |
| 0.40–0.59 | Credible escalation signal | Escalate to management |
| 0.60–0.79 | High probability macro event | Immediate review |
| 0.80–1.00 | Confirmed severe disruption | Emergency response |
