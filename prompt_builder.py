"""
Prompt construction for LLM classification.
Builds structured prompts with event taxonomy and scoring guidelines.
"""


def build_prompt(article_content: str, keywords_detected: list[str]) -> str:
    """
    Builds the classification prompt for the LLM.
    
    PROMPT DESIGN DECISION:
    The prompt explicitly lists the full event taxonomy with definitions,
    rather than relying on the model's general knowledge of geopolitics.
    This improves precision by anchoring the model to the exact operational
    definitions required (e.g., 'Hormuz Closure' means physical disruption,
    not political threats about closing it). Without this anchoring, the model
    tends to over-label articles containing geopolitical tension language as
    high-risk events, inflating risk scores for pure rhetoric.
    
    Additionally, the prompt instructs the model to distinguish between:
    - Confirmed operational events (high physical_score allowed)
    - Credible imminent threats with military movement (medium scores)
    - Political statements, warnings, or speculation (low scores, below 0.4)
    This three-tier framing reduces score inflation and keeps the system
    conservative on ambiguous articles, as required by the spec.
    
    Args:
        article_content: Full text of the news article
        keywords_detected: List of keywords that matched during triage
        
    Returns:
        Complete prompt string for the LLM
    """
    keywords_str = ", ".join(keywords_detected) if keywords_detected else "none"
    
    prompt = f"""You are a geopolitical risk analyst classifying news articles for macroeconomic impact.

Analyze the following article and classify it according to the event taxonomy below.
Your goal is HIGH PRECISION — avoid false positives. Be conservative when evidence is ambiguous.

EVENT TAXONOMY:
1. Hormuz Closure: physical disruption of the Strait of Hormuz via mines, naval blockade, tanker attacks, or shipping halts. Political threats to close the strait do NOT qualify.
2. Kharg/Khark Attack or Seizure: confirmed attack on or seizure of the Kharg Island oil terminal or export infrastructure. Threats or warnings do NOT qualify.
3. Critical Gulf Infrastructure Attacks: confirmed drone/missile strikes or sabotage against refineries, gas plants, LNG terminals, desalination plants, or pipelines in Saudi Arabia or UAE. Speculation does NOT qualify.
4. Direct Entry of Saudi/UAE/Coalition Forces: confirmed deployment of ground, amphibious, or coalition forces into an active conflict zone. Military drills or exercises do NOT qualify.
5. Red Sea / Bab el-Mandeb Escalation: confirmed Houthi attacks on merchant vessels, shipping reroutes, or naval escorts due to active threat. Warnings without confirmed incidents do NOT qualify.
6. Regional Conflict Escalation: confirmed military action involving Israel, Hezbollah, Hamas, or Iran proxies that could disrupt regional oil supply or transit. Includes Gaza/Lebanon ground invasions, cross-border missile barrages, or Iranian retaliation. Routine skirmishes do NOT qualify.

CLASSIFICATION TIERS:
- Tier A (Confirmed Operational Events): Article reports confirmed, real-world disruption with operational details. Allow physical_score and escalation_score above 0.6.
- Tier B (Credible Imminent Threats): Article reports military movements or credible intelligence suggesting imminent action. Scores in 0.3-0.6 range.
- Tier C (Political Rhetoric/Speculation): Article contains threats, warnings, diplomatic statements, or analyst speculation. Keep all scores below 0.4.

SCORING RULES:
- physical_score: How severely does this article evidence real disruption of energy flows or shipping? Pure threats → below 0.3. Confirmed disruption → above 0.6.
- escalation_score: Does this expand conflict to regional/multinational scale? Bilateral tension → below 0.3. Coalition entry or Red Sea spread → above 0.6.
- evidence_score: How factual and operationally specific is the reporting? Opinion/rhetoric → below 0.3. Named sources, confirmed facts, operational detail → above 0.6.
- signal_score: How internally consistent is the article? Mixed signals or contradictions → below 0.4. Multiple consistent sentences supporting the same event → above 0.6.
- model_score: Your own certainty. Assign higher values when event labels are few and precise, lower when you are assigning multiple labels with weak justification.

CALIBRATION: If the article is ambiguous, be conservative. Default toward lower scores.

Matched keywords found in this article: {keywords_str}

ARTICLE CONTENT:
{article_content}

Return ONLY a valid JSON object with exactly this schema. No markdown, no code fences, no preamble:
{{
  "event_labels": ["string array of matching event categories from the taxonomy, or empty array if none"],
  "physical_score": 0.0,
  "escalation_score": 0.0,
  "evidence_score": 0.0,
  "signal_score": 0.0,
  "model_score": 0.0,
  "rationale": "Brief explanation of classification decision",
  "keywords_used": ["keywords from the matched list that informed your decision"]
}}"""
    
    return prompt
