#!/usr/bin/env python3
"""
Backfill LLM-generated names for existing memory matter entries.

Usage:
    python backfill_names.py           # Process all entries without names
    python backfill_names.py --dry-run # Preview what would be generated
    python backfill_names.py --force   # Regenerate names for ALL entries
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from llm import generate_matter_name, ollama


DATA_DIR = Path(__file__).parent / "data"
MEMORY_MATTER_CSV = DATA_DIR / "memory_matter.csv"


def backfill_names(dry_run: bool = False, force: bool = False) -> dict:
    """
    Generate names for memory matter entries missing them.

    Args:
        dry_run: If True, don't save changes, just preview
        force: If True, regenerate names for ALL entries

    Returns:
        Stats dict with processed/skipped/failed counts
    """
    if not MEMORY_MATTER_CSV.exists():
        print("[error] memory_matter.csv not found")
        return {"processed": 0, "skipped": 0, "failed": 0}

    # Check Ollama availability
    if not ollama.is_available():
        print("[error] Ollama not available. Start with: ollama serve")
        return {"processed": 0, "skipped": 0, "failed": 0}

    df = pd.read_csv(MEMORY_MATTER_CSV)

    # Add name column if missing
    if 'name' not in df.columns:
        df['name'] = ''
        print("[info] Added 'name' column to CSV")

    stats = {"processed": 0, "skipped": 0, "failed": 0}

    for idx, row in df.iterrows():
        matter_id = row['id']
        current_name = row.get('name', '')

        # Skip if already has name (unless force)
        if current_name and not force:
            stats["skipped"] += 1
            continue

        raw = row.get('raw', '')
        tags = row.get('tags', '')
        layers = row.get('layers', '')

        if not raw:
            print(f"[skip] {matter_id}: no raw content")
            stats["skipped"] += 1
            continue

        try:
            print(f"[{matter_id}] Generating name...", end=" ", flush=True)
            name = generate_matter_name(raw, tags, layers, fallback="")

            if name:
                print(f"'{name}'")
                if not dry_run:
                    df.at[idx, 'name'] = name
                stats["processed"] += 1
            else:
                print("(no name generated)")
                stats["failed"] += 1

            # Rate limit to avoid overwhelming Ollama
            time.sleep(0.5)

        except Exception as e:
            print(f"[error] {matter_id}: {e}")
            stats["failed"] += 1

    # Save if not dry run
    if not dry_run and stats["processed"] > 0:
        # Ensure column order matches schema
        columns = [
            'id', 'timestamp_actual', 'timestamp_confidence', 'source_type',
            'source_date', 'raw', 'layers', 'tags', 'toxicity', 'nutrient_density',
            'decay_state', 'name', 'pool_reaction', 'linked_matter'
        ]
        # Only include columns that exist
        columns = [c for c in columns if c in df.columns]
        df = df[columns]
        df.to_csv(MEMORY_MATTER_CSV, index=False)
        print(f"\n[saved] Updated {MEMORY_MATTER_CSV}")

    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Backfill LLM-generated names for memory matter"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be generated without saving"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate names for ALL entries, not just missing ones"
    )
    args = parser.parse_args()

    if args.dry_run:
        print("[DRY RUN] No changes will be saved\n")

    if args.force:
        print("[FORCE] Regenerating ALL names\n")

    stats = backfill_names(dry_run=args.dry_run, force=args.force)

    print(f"\nResults:")
    print(f"  Processed: {stats['processed']}")
    print(f"  Skipped:   {stats['skipped']}")
    print(f"  Failed:    {stats['failed']}")


if __name__ == "__main__":
    main()
