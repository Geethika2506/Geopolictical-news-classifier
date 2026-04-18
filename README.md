# Geopolitical News Classifier — Macro Risk Detection

A Python pipeline for detecting macro-shock risk signals in geopolitical news articles. Analyzes news on Iran, the US, and Israel to identify events (Hormuz disruptions, infrastructure attacks, military escalations) that could impact global markets.

**Design Priority:** High precision to minimize false positives and analyst alert fatigue.

---

## Quick Start

### 1. Setup

```bash
# Clone and navigate to project directory
cd news-classifier

# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set OpenAI API key in .env file
export OPENAI_API_KEY="sk-your-api-key-here"
```

### 2. Run

```bash
# Basic usage
python3 main.py --input data/newsdata.csv --output outputs/result.csv

# Example with sample data
python3 main.py --input data/"newsdata_oil (1).csv" --output outputs/result.csv
```

### 3. Output

The pipeline produces:
- **Console output:** Real-time progress, high-risk alerts, token usage, and cost estimates
- **CSV file:** Original data enriched with classification columns

#### Output CSV Fields

| Field | Type | Description |
|-------|------|-------------|
| `event_labels` | string | Matched event categories, e.g., `"['Hormuz Closure']"` |
| `risk_score` | float | 0.00–1.00 macro-risk score |
| `confidence_score` | float | 0.00–1.00 confidence value |
| `confidence` | string | `"low"`, `"medium"`, or `"high"` |
| `rationale` | string | Brief explanation of classification |
| `keywords_detected` | string | Keywords found in article |

#### Console Features

- **High-Risk Alerts:** Immediate `🚨 HIGH-RISK ALERT` when articles score ≥0.60
- **Token Tracking:** Shows prompt/completion tokens used per run
- **Cost Estimate:** Calculates API cost based on gpt-4o pricing

---

## System Approach

### Two-Stage Pipeline

**Stage 1: Keyword Triage (Deterministic)**
- Fast, cost-free keyword matching to filter articles
- Matches against 5 event taxonomies (Hormuz, Kharg, Infrastructure, Coalition, Red Sea)
- Includes negative filter to exclude simulations, historical analysis, fiction
- ~70–80% of articles rejected, avoiding LLM costs

**Stage 2: LLM Classification (OpenAI gpt-4o)**
- Only processes triaged candidates
- Analyzes article for nuanced signals (rhetoric vs. real action)
- Returns 5 component scores:
  - `physical_score` — evidence of actual disruption
  - `escalation_score` — credible escalation signal
  - `evidence_score` — quality/strength of evidence
  - `signal_score` — macro impact if true
  - `model_score` — overall model confidence
- Returns event labels and rationale

**Stage 3: Deterministic Scoring**
- Applies fixed formulas to compute final risk score and confidence
- `risk_score = 0.45 × physical + 0.35 × escalation + 0.20 × evidence`
- `confidence_score = 0.5 × evidence + 0.3 × signal + 0.2 × model`
- Fully reproducible (same inputs → same outputs)

---

## Risk Score Interpretation

| Range | Meaning | Action |
|-------|---------|--------|
| **0.00–0.19** | Background political noise | Monitor, no alert |
| **0.20–0.39** | Relevant tension, no clear macro shock | Add to watchlist |
| **0.40–0.59** | Credible escalation signal worth monitoring | Escalate to management |
| **0.60–0.79** | High probability of macro-relevant event | Immediate analyst review |
| **0.80–1.00** | Confirmed severe disruption | Emergency response |

---

## Assumptions

- **English-only input:** Articles must be in English for keyword matching and LLM classification
- **OpenAI API access required:** Requires valid API key with gpt-4o access
- **Case-insensitive matching:** Keywords are matched without regard to case
- **Whole-word matching:** Keywords match only complete words (not substrings)
- **Irrelevance default:** Articles with no keyword matches are assumed irrelevant and assigned default low-risk values

---

## Limitations

- **Paraphrased content:** Keyword triage may miss articles that describe events without using specific keywords
- **Cost scaling:** LLM costs scale linearly with the number of candidate articles
- **No real-time processing:** Current implementation is batch-oriented
- **Language-dependent:** Only English articles are supported
- **Hypothetical scenarios:** Detailed fictional scenarios using operational keywords may receive elevated scores
- **Model variance:** LLM scoring may vary slightly across API calls despite temperature=0

---

## Cost Awareness

### Pricing Estimates (gpt-4o)

- Input tokens: ~$5/1M tokens
- Output tokens: ~$15/1M tokens
- Average per article: ~800 input tokens, ~200 output tokens

### Cost Calculations

| Metric | Value |
|--------|-------|
| Cost per article | ~$0.007 |
| Cost per 100 candidates | ~$0.70 |
| Effective cost per 100 raw articles (70% rejection rate) | ~$0.21 |

### Cost Optimization Suggestions

**Suggested improvement:** Switch to `gpt-4o-mini` (~$0.15/1M input, ~$0.60/1M output) for a ~15–20x cost reduction with acceptable quality loss on clear-cut cases.

**Two-tier model approach:**
1. Use gpt-4o-mini for initial classification of all candidates
2. Escalate to gpt-4o only for articles with initial risk_score > 0.40
3. This captures nuance where it matters while minimizing costs

---

## Project Structure

```
├── main.py              # Pipeline orchestration
├── config.py            # Constants, keywords, weights
├── io_csv.py            # CSV read/write utilities
├── triage.py            # Stage 1: Keyword filtering
├── prompt_builder.py    # LLM prompt construction
├── classifier.py        # Stage 2: OpenAI API calls
├── scoring.py           # Stage 3: Deterministic scoring
├── utils.py             # Parsing, formatting, logging
├── requirements.txt     # Dependencies
├── data/                # Input CSV files
├── outputs/             # Output CSV files
└── docs/
    ├── ARCHITECTURE.md       # System design
    ├── DATA_MODEL.md         # Schema definitions
    ├── IMPLEMENTATION_PLAN.md # Development rationale
    └── EVALUATION.md         # Test cases and limitations
```

---

## Event Taxonomy

The classifier detects 6 event categories:

1. **Hormuz Closure** — Physical disruption of the Strait of Hormuz via mines, blockade, or tanker attacks
2. **Kharg/Khark Attack or Seizure** — Attack on or seizure of Iran's Kharg Island oil terminal
3. **Critical Gulf Infrastructure Attacks** — Strikes on refineries, plants, or pipelines in Saudi Arabia or UAE
4. **Direct Entry of Saudi/UAE/Coalition Forces** — Confirmed deployment into active conflict
5. **Red Sea / Bab el-Mandeb Escalation** — Houthi attacks on shipping, reroutes, or naval escorts
6. **Regional Conflict Escalation** — Israel/Hezbollah/Hamas/Iran proxy conflicts threatening oil supply

---

## License

MIT License
