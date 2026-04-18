"""
Main orchestration script for the geopolitical news classifier.
Runs the complete pipeline: triage → LLM classification → scoring → output.
"""

import argparse
import logging
import sys

import pandas as pd

from io_csv import load_csv, save_csv
from triage import triage
from classifier import classify_batch
from scoring import compute_risk_score, compute_confidence
from utils import setup_logging, format_list_field


def main():
    """
    Main pipeline orchestrator.
    
    Steps:
    1. Parse CLI arguments (--input, --output)
    2. Load input CSV
    3. Run triage (split into candidates and rejected)
    4. Run LLM classifier on candidates
    5. Apply scoring formulas
    6. Merge results (candidates + rejected)
    7. Save output CSV
    8. Print summary statistics
    """
    # Parse arguments
    parser = argparse.ArgumentParser(
        description="Classify geopolitical news articles for macroeconomic risk."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to input CSV file"
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to output CSV file"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 70)
    logger.info("Geopolitical News Classifier - Macro Risk Detection Pipeline")
    logger.info("=" * 70)
    
    try:
        # Step 1: Load input CSV
        logger.info(f"Loading input CSV: {args.input}")
        df = load_csv(args.input)
        logger.info(f"Loaded {len(df)} articles")
        
        # Step 2: Run triage
        logger.info("Stage 1: Keyword-based triage")
        candidates_df, rejected_df = triage(df)
        logger.info(f"Triage results: {len(candidates_df)} candidates, {len(rejected_df)} rejected")
        
        # Step 3: Classify candidates using LLM
        token_usage = None
        if len(candidates_df) > 0:
            logger.info("Stage 2: LLM classification")
            candidates_df, token_usage = classify_batch(candidates_df)
        else:
            logger.info("No candidates to classify (all articles rejected in triage)")
        
        # Step 4: Apply scoring to candidates
        if len(candidates_df) > 0:
            logger.info("Stage 3: Computing risk scores")
            candidates_df["risk_score"] = candidates_df.apply(
                lambda row: compute_risk_score(
                    row["physical_score"],
                    row["escalation_score"],
                    row["evidence_score"]
                ),
                axis=1
            )
            
            # Compute confidence score and category
            confidence_results = candidates_df.apply(
                lambda row: compute_confidence(
                    row["evidence_score"],
                    row["signal_score"],
                    row["model_score"]
                ),
                axis=1
            )
            candidates_df["confidence_score"] = confidence_results.apply(lambda x: x[0])
            candidates_df["confidence"] = confidence_results.apply(lambda x: x[1])
            
            # Alert on high-risk articles IMMEDIATELY
            high_risk_mask = candidates_df["risk_score"] >= 0.60
            high_risk_articles = candidates_df[high_risk_mask]
            if len(high_risk_articles) > 0:
                logger.warning("=" * 70)
                logger.warning(f"🚨 HIGH-RISK ALERT: {len(high_risk_articles)} article(s) detected!")
                logger.warning("=" * 70)
                for idx, article in high_risk_articles.iterrows():
                    title = str(article.get("title", ""))[:80]
                    score = article["risk_score"]
                    conf = article["confidence"]
                    logger.warning(f"  • [{score:.2f}] [{conf}] {title}...")
                logger.warning("=" * 70)
        
        # Step 5: Merge candidates and rejected
        logger.info("Merging classification results")
        result_df = pd.concat([candidates_df, rejected_df], ignore_index=True)
        
        # Sort by original index to preserve row order
        if "_original_index" in result_df.columns:
            result_df = result_df.sort_values("_original_index").reset_index(drop=True)
        
        # Step 6: Save output
        logger.info(f"Saving results to: {args.output}")
        save_csv(result_df, args.output)
        
        # Step 7: Print summary statistics
        logger.info("=" * 70)
        logger.info("SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Total articles processed: {len(result_df)}")
        logger.info(f"Articles passed triage (sent to LLM): {len(candidates_df)}")
        logger.info(f"Articles rejected at triage: {len(rejected_df)}")
        
        # Risk distribution
        if "risk_score" in result_df.columns:
            high_risk = len(result_df[result_df["risk_score"] >= 0.60])
            medium_risk = len(result_df[(result_df["risk_score"] >= 0.40) & (result_df["risk_score"] < 0.60)])
            low_risk = len(result_df[result_df["risk_score"] < 0.40])
            
            logger.info(f"High-risk articles (risk_score >= 0.60): {high_risk}")
            logger.info(f"Medium-risk articles (0.40 <= risk_score < 0.60): {medium_risk}")
            logger.info(f"Low-risk articles (risk_score < 0.40): {low_risk}")
        
        # Token usage and cost estimate
        if token_usage:
            logger.info("-" * 70)
            logger.info("API USAGE")
            logger.info(f"Prompt tokens: {token_usage['prompt_tokens']:,}")
            logger.info(f"Completion tokens: {token_usage['completion_tokens']:,}")
            logger.info(f"Total tokens: {token_usage['total_tokens']:,}")
            # gpt-4o pricing: $2.50/1M input, $10/1M output
            cost_input = (token_usage['prompt_tokens'] / 1_000_000) * 2.50
            cost_output = (token_usage['completion_tokens'] / 1_000_000) * 10.00
            total_cost = cost_input + cost_output
            logger.info(f"Estimated cost: ${total_cost:.4f} (input: ${cost_input:.4f}, output: ${cost_output:.4f})")
        
        logger.info("=" * 70)
        logger.info("Pipeline completed successfully")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()
