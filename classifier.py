"""
Stage 2: LLM-based classification using OpenAI.
Processes candidate articles that passed triage to extract event labels and scores.
"""

import time
import logging
import pandas as pd
from openai import OpenAI, RateLimitError, APITimeoutError, APIError

from config import OPENAI_MODEL, OPENAI_API_KEY
from prompt_builder import build_prompt
from utils import safe_parse_json

logger = logging.getLogger(__name__)

# Retry configuration
MAX_RETRIES = 3
BASE_DELAY = 1.0  # seconds

# Token tracking
_token_usage = {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0
}


def get_token_usage() -> dict:
    """Return current token usage statistics."""
    return _token_usage.copy()


def reset_token_usage():
    """Reset token usage counters."""
    global _token_usage
    _token_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}


def _get_default_classification() -> dict:
    """Return default classification values for failed API calls."""
    return {
        "event_labels": [],
        "physical_score": 0.0,
        "escalation_score": 0.0,
        "evidence_score": 0.0,
        "signal_score": 0.0,
        "model_score": 0.0,
        "rationale": "Classification failed.",
        "keywords_used": []
    }


def _classify_single_article(client: OpenAI, content: str, keywords_detected: list[str]) -> dict:
    """
    Classify a single article using the OpenAI API.
    
    Implements exponential backoff retry logic for rate limits and timeouts.
    
    Args:
        client: OpenAI client instance
        content: Article content text
        keywords_detected: Keywords matched during triage
        
    Returns:
        Dictionary with classification results
    """
    prompt = build_prompt(content, keywords_detected)
    
    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a geopolitical risk analyst. Return only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0,  # Deterministic output
                max_tokens=500
            )
            
            response_text = response.choices[0].message.content
            
            # Track token usage
            if response.usage:
                _token_usage["prompt_tokens"] += response.usage.prompt_tokens
                _token_usage["completion_tokens"] += response.usage.completion_tokens
                _token_usage["total_tokens"] += response.usage.total_tokens
            
            result = safe_parse_json(response_text)
            
            if not result:
                logger.warning("Failed to parse LLM response, using defaults")
                return _get_default_classification()
            
            # Validate and ensure all required fields exist
            required_fields = [
                "event_labels", "physical_score", "escalation_score",
                "evidence_score", "signal_score", "model_score",
                "rationale", "keywords_used"
            ]
            
            defaults = _get_default_classification()
            for field in required_fields:
                if field not in result:
                    result[field] = defaults[field]
            
            # Ensure scores are floats and clamped to [0, 1]
            for score_field in ["physical_score", "escalation_score", "evidence_score", 
                               "signal_score", "model_score"]:
                try:
                    result[score_field] = max(0.0, min(1.0, float(result[score_field])))
                except (ValueError, TypeError):
                    result[score_field] = 0.0
            
            # Ensure list fields are lists
            if not isinstance(result["event_labels"], list):
                result["event_labels"] = []
            if not isinstance(result["keywords_used"], list):
                result["keywords_used"] = []
            
            return result
            
        except (RateLimitError, APITimeoutError) as e:
            delay = BASE_DELAY * (2 ** attempt)
            logger.warning(f"API error (attempt {attempt + 1}/{MAX_RETRIES}): {e}. Retrying in {delay}s...")
            time.sleep(delay)
            
        except APIError as e:
            logger.error(f"OpenAI API error: {e}")
            return _get_default_classification()
            
        except Exception as e:
            logger.error(f"Unexpected error during classification: {e}")
            return _get_default_classification()
    
    logger.error(f"All {MAX_RETRIES} retry attempts failed")
    return _get_default_classification()


def classify_batch(candidates_df: pd.DataFrame) -> tuple:
    """
    Classify all candidate articles using OpenAI API.
    
    Args:
        candidates_df: DataFrame of articles that passed triage
        
    Returns:
        Tuple of (DataFrame enriched with LLM columns, token usage dict)
    """
    if OPENAI_API_KEY is None:
        raise ValueError("OPENAI_API_KEY environment variable not set")
    
    # Reset token tracking for this batch
    reset_token_usage()
    
    client = OpenAI(api_key=OPENAI_API_KEY)
    total = len(candidates_df)
    
    # Initialize result columns
    result_columns = {
        "event_labels": [],
        "physical_score": [],
        "escalation_score": [],
        "evidence_score": [],
        "signal_score": [],
        "model_score": [],
        "rationale": []
    }
    
    for i, (idx, row) in enumerate(candidates_df.iterrows()):
        print(f"Classifying article {i + 1}/{total}...")
        
        content = str(row.get("content", ""))
        keywords_str = row.get("keywords_detected", "[]")
        
        # Parse keywords from string representation
        try:
            keywords_detected = eval(keywords_str) if isinstance(keywords_str, str) else keywords_str
            if not isinstance(keywords_detected, list):
                keywords_detected = []
        except:
            keywords_detected = []
        
        # Get classification
        classification = _classify_single_article(client, content, keywords_detected)
        
        # Store results
        result_columns["event_labels"].append(str(classification["event_labels"]))
        result_columns["physical_score"].append(classification["physical_score"])
        result_columns["escalation_score"].append(classification["escalation_score"])
        result_columns["evidence_score"].append(classification["evidence_score"])
        result_columns["signal_score"].append(classification["signal_score"])
        result_columns["model_score"].append(classification["model_score"])
        result_columns["rationale"].append(classification["rationale"])
    
    # Add columns to dataframe
    for col, values in result_columns.items():
        candidates_df[col] = values
    
    # Get final token usage
    token_usage = get_token_usage()
    logger.info(f"Classified {total} articles")
    logger.info(f"Token usage - Prompt: {token_usage['prompt_tokens']:,}, "
                f"Completion: {token_usage['completion_tokens']:,}, "
                f"Total: {token_usage['total_tokens']:,}")
    
    return candidates_df, token_usage
