"""
Stage 1: Deterministic keyword-based triage.
Filters articles using positive and negative keyword matching to reduce LLM costs
and improve precision before sending candidates to the LLM classifier.
"""

import re
import logging
import pandas as pd

from config import EVENT_KEYWORDS, NEGATIVE_KEYWORDS, POSITIVE_OVERRIDE_THRESHOLD

logger = logging.getLogger(__name__)


def _build_keyword_pattern(keywords: list[str]) -> re.Pattern:
    """
    Build a compiled regex pattern for whole-word matching of keywords.
    Case-insensitive matching is enabled.
    """
    # Escape special regex characters and join with OR
    escaped = [re.escape(kw) for kw in keywords]
    pattern = r'\b(' + '|'.join(escaped) + r')\b'
    return re.compile(pattern, re.IGNORECASE)


def _find_matching_keywords(content: str, keywords: list[str]) -> list[str]:
    """
    Find all keywords from the list that match in the content.
    Returns list of matched keywords (original casing from keyword list).
    """
    matched = []
    for keyword in keywords:
        # Use word boundary matching, case-insensitive
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, content, re.IGNORECASE):
            matched.append(keyword)
    return matched


def _check_negative_keywords(content: str) -> list[str]:
    """
    Check if content contains any negative keywords.
    Returns list of matched negative keywords.
    """
    matched = []
    for keyword in NEGATIVE_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, content, re.IGNORECASE):
            matched.append(keyword)
    return matched


def triage(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Two-pass keyword triage for filtering articles before LLM classification.
    
    Pass 1 — Positive keyword matching:
        An article must match at least one keyword from any event category
        (case-insensitive, whole-word regex matching).
        Store all matched keywords in a new column 'keywords_detected'.
    
    Pass 2 — Negative keyword filtering:
        TRIAGE IMPROVEMENT
        Rationale: keyword triage alone produces false positives for articles
        that mention event-related terms in a non-operational context
        (e.g., historical retrospectives, war game simulations, analyst speculation).
        A negative keyword list filters these out, improving precision
        without adding LLM cost at the triage stage.
        
        Rule:
          - If the article matches ANY negative keyword AND has fewer than
            POSITIVE_OVERRIDE_THRESHOLD positive keyword hits → REJECT.
          - If the article matches 3+ positive keywords → PASS regardless
            of negative keywords (strong operational signal overrides).
          - If the article matches zero negative keywords → PASS normally.
    
    Args:
        df: Input DataFrame with 'content' column
        
    Returns:
        Tuple of (candidates_df, rejected_df)
        - candidates_df: Articles passing triage, ready for LLM classification
        - rejected_df: Articles rejected, with default output values assigned
    """
    candidates = []
    rejected = []
    
    for idx, row in df.iterrows():
        content = str(row.get("content", ""))
        
        # Pass 1: Positive keyword matching
        all_matched_keywords = []
        for event_category, keywords in EVENT_KEYWORDS.items():
            matched = _find_matching_keywords(content, keywords)
            all_matched_keywords.extend(matched)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_keywords = []
        for kw in all_matched_keywords:
            kw_lower = kw.lower()
            if kw_lower not in seen:
                seen.add(kw_lower)
                unique_keywords.append(kw)
        
        positive_count = len(unique_keywords)
        
        # If no positive keywords matched, reject immediately
        if positive_count == 0:
            row_copy = row.copy()
            row_copy["event_labels"] = "[]"
            row_copy["risk_score"] = 0.0
            row_copy["confidence"] = "low"
            row_copy["rationale"] = "No relevant keywords detected during triage."
            row_copy["keywords_detected"] = "[]"
            rejected.append(row_copy)
            continue
        
        # Pass 2: Negative keyword filtering
        negative_matches = _check_negative_keywords(content)
        
        # Decision logic
        if len(negative_matches) > 0 and positive_count < POSITIVE_OVERRIDE_THRESHOLD:
            # Reject: has negative keywords and insufficient positive signal
            row_copy = row.copy()
            row_copy["event_labels"] = "[]"
            row_copy["risk_score"] = 0.0
            row_copy["confidence"] = "low"
            row_copy["rationale"] = f"Rejected by negative keyword filter: {negative_matches}"
            row_copy["keywords_detected"] = str(unique_keywords)
            rejected.append(row_copy)
            logger.debug(f"Article rejected - negative keywords: {negative_matches}")
        else:
            # Pass: either no negative keywords, or strong positive signal overrides
            row_copy = row.copy()
            row_copy["keywords_detected"] = str(unique_keywords)
            candidates.append(row_copy)
    
    candidates_df = pd.DataFrame(candidates) if candidates else pd.DataFrame()
    rejected_df = pd.DataFrame(rejected) if rejected else pd.DataFrame()
    
    logger.info(f"Triage complete: {len(candidates_df)} candidates, {len(rejected_df)} rejected")
    
    return candidates_df, rejected_df
