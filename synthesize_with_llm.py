#!/usr/bin/env python3
"""
Synthesis Pool Bacteria - LLM-powered synthesis generation.

The bacteria metabolizes memory matter into synthesis outputs using local Ollama.
Also handles person extraction and auto-tagging during synthesis.
"""

import json
import re
from datetime import datetime
from pathlib import Path
import pandas as pd

from llm import ollama
from llm.prompts.system import BACTERIA
from llm.prompts.synthesis import synthesis_prompt


DATA_DIR = Path(__file__).parent / "data"


def update_matter_with_people(matter_ids: list[str], people: list[str]) -> None:
    """Update memory matter tags with extracted people names."""
    if not people:
        return

    try:
        matter_file = DATA_DIR / "memory_matter.csv"
        df = pd.read_csv(matter_file)

        for matter_id in matter_ids:
            idx = df[df['id'] == matter_id].index
            if len(idx) == 0:
                continue

            # Get current tags
            current_tags = str(df.loc[idx[0], 'tags']) if pd.notna(df.loc[idx[0], 'tags']) else ''
            current_tags_list = [t.strip() for t in current_tags.split(',') if t.strip()]

            # Add new people if not already present
            updated = False
            for person in people:
                person = person.strip()
                if person and person.lower() not in [t.lower() for t in current_tags_list]:
                    current_tags_list.append(person)
                    updated = True

            if updated:
                df.loc[idx[0], 'tags'] = ','.join(current_tags_list)

        df.to_csv(matter_file, index=False)
        print(f"[bacteria] Updated tags for {len(matter_ids)} memories with people: {people}")

    except Exception as e:
        print(f"[bacteria] Failed to update matter tags: {e}")


def synthesize_matter(matter_ids: list[str]) -> dict:
    """
    The bacteria metabolizes memory matter into a synthesis output.

    Args:
        matter_ids: List of memory matter IDs to synthesize

    Returns:
        Dict with synthesis fields (type, label, description, application, concentration)
    """
    # Load memory matter
    matter_df = pd.read_csv(DATA_DIR / "memory_matter.csv")
    selected = matter_df[matter_df["id"].isin(matter_ids)]

    if selected.empty:
        raise ValueError(f"No matter found for IDs: {matter_ids}")

    # Build matter text for prompt
    matter_text = "\n\n".join([
        f"[{row['id']}] {row['timestamp_actual']} | Layers: {row['layers']} | "
        f"Toxicity: {row['toxicity']} | Nutrient: {row['nutrient_density']}\n"
        f"Content: {row['raw']}\n"
        f"Tags: {row['tags']}"
        for _, row in selected.iterrows()
    ])

    # Build prompt and call LLM
    user_prompt = synthesis_prompt(matter_text)

    print(f"[bacteria] Metabolizing {len(matter_ids)} matter entries...")
    response = ollama.chat(user_prompt, system=BACTERIA, max_tokens=500)

    # Parse JSON response
    try:
        # Try to extract JSON from response (in case LLM adds extra text)
        # First try markdown code blocks
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            response = response.split("```")[1].split("```")[0].strip()

        # Find JSON object by regex - more robust pattern
        json_match = re.search(r'\{[^{}]*"type"[^{}]*"concentration"[^{}]*\}', response, re.DOTALL)
        if json_match:
            response = json_match.group(0)
        else:
            # Try to find any JSON object
            json_match = re.search(r'\{(?:[^{}]|(?:\{[^{}]*\}))*\}', response, re.DOTALL)
            if json_match:
                response = json_match.group(0)

        synthesis = json.loads(response)

        # Validate required fields
        required = ["type", "concentration", "label", "description", "application"]
        if not all(k in synthesis for k in required):
            raise ValueError(f"Missing required fields. Got: {synthesis.keys()}")

        # Extract and process people if present
        people = synthesis.pop("people", [])
        if people and isinstance(people, list):
            # Filter out empty strings and normalize
            people = [p.strip() for p in people if p and isinstance(p, str) and p.strip()]
            if people:
                # Update source memories with extracted people
                update_matter_with_people(matter_ids, people)

        # Add metadata
        synthesis["derived_from"] = "|".join(matter_ids)
        synthesis["harvest_date"] = datetime.now().strftime("%Y-%m-%d")

        return synthesis

    except (json.JSONDecodeError, ValueError) as e:
        print(f"[error] Failed to parse synthesis response: {e}")
        print(f"Raw response:\n{response}")
        raise


def save_synthesis(synthesis: dict) -> str:
    """Save synthesis to CSV and return the new ID."""
    csv_path = DATA_DIR / "synthesis_outputs.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)
        last_id = df["id"].max()
        if pd.isna(last_id):
            next_num = 1
        else:
            next_num = int(last_id.split("_")[1]) + 1
    else:
        df = pd.DataFrame()
        next_num = 1

    synthesis_id = f"so_{next_num:03d}"

    new_row = {
        "id": synthesis_id,
        "type": synthesis["type"],
        "derived_from": synthesis["derived_from"],
        "concentration": synthesis["concentration"],
        "label": synthesis["label"],
        "description": synthesis["description"],
        "application": synthesis["application"],
        "harvest_date": synthesis["harvest_date"],
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(csv_path, index=False)

    return synthesis_id


def main():
    """CLI for bacteria-powered synthesis."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python synthesize_with_llm.py mm_001 mm_002 mm_003 ...")
        print("\nThe bacteria will metabolize the specified memory matter into a synthesis output.")
        sys.exit(1)

    matter_ids = sys.argv[1:]

    try:
        synthesis = synthesize_matter(matter_ids)

        print("\n[bacteria] SYNTHESIS COMPLETE:")
        print(f"   Type: {synthesis['type']}")
        print(f"   Concentration: {synthesis['concentration']}/5")
        print(f"   Label: {synthesis['label']}")
        print(f"   Description: {synthesis['description']}")
        print(f"   Application: {synthesis['application']}")

        synthesis_id = save_synthesis(synthesis)
        print(f"\n[ok] Harvested as {synthesis_id}")

    except Exception as e:
        print(f"\n[error] Synthesis failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
