"""
CSV I/O utilities for loading input data and saving enriched output.
"""

import os
import logging
import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["pubDate", "link", "content", "source_id"]


def load_csv(path: str) -> pd.DataFrame:
    """
    Load input CSV and validate required columns exist.
    
    Args:
        path: Path to the input CSV file
        
    Returns:
        DataFrame with the loaded data
        
    Raises:
        FileNotFoundError: If the CSV file does not exist
        ValueError: If required columns are missing
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input CSV not found: {path}")
    
    df = pd.read_csv(path)
    
    # Validate required columns
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Input CSV missing required columns: {missing_cols}. "
            f"Expected columns: {REQUIRED_COLUMNS}"
        )
    
    # Add index to preserve original row order
    df["_original_index"] = df.index
    
    logger.info(f"Loaded {len(df)} rows from {path}")
    return df


def save_csv(df: pd.DataFrame, path: str) -> None:
    """
    Save DataFrame to CSV, creating output directory if needed.
    
    Args:
        df: DataFrame to save
        path: Output path for the CSV file
    """
    # Create output directory if it doesn't exist
    output_dir = os.path.dirname(path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        logger.info(f"Created output directory: {output_dir}")
    
    # Remove internal tracking column before saving
    output_df = df.copy()
    if "_original_index" in output_df.columns:
        output_df = output_df.drop(columns=["_original_index"])
    
    # Define output column order
    output_columns = [
        "pubDate", "link", "content", "source_id",
        "event_labels", "risk_score", "confidence", "rationale", "keywords_detected"
    ]
    
    # Ensure all output columns exist
    for col in output_columns:
        if col not in output_df.columns:
            output_df[col] = ""
    
    # Reorder columns
    output_df = output_df[output_columns]
    
    output_df.to_csv(path, index=False)
    logger.info(f"Saved {len(output_df)} rows to {path}")
