#!/usr/bin/env python3
"""
Synthesis Pool Bacteria - LLM-powered synthesis generation.

The bacteria metabolizes memory matter into synthesis outputs using local Ollama.
"""

import json
import requests
from datetime import datetime
from pathlib import Path
import pandas as pd
from constants import BACTERIA_SYSTEM_PROMPT


# Configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"  # Change to whatever model you have pulled
DATA_DIR = Path(__file__).parent / "data"


def call_ollama(prompt: str, system: str = None) -> str:
    """Call Ollama API - dead simple."""
    # Inject current datetime context into system prompt
    datetime_context = f"Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    messages = []
    if system:
        messages.append({"role": "system", "content": f"{datetime_context}\n\n{system}"})
    else:
        messages.append({"role": "system", "content": datetime_context})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 500,
        }
    }

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=60)
        resp.raise_for_status()
        result = resp.json()
        return result["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(f"Ollama failed: {e}")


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

    # Build prompt
    matter_text = "\n\n".join([
        f"[{row['id']}] {row['timestamp_actual']} | Layers: {row['layers']} | "
        f"Toxicity: {row['toxicity']} | Nutrient: {row['nutrient_density']}\n"
        f"Content: {row['raw']}\n"
        f"Tags: {row['tags']}"
        for _, row in selected.iterrows()
    ])

    system_prompt = BACTERIA_SYSTEM_PROMPT

    user_prompt = f"""Synthesize these memory entries into a single output:

{matter_text}

Extract the core pattern or insight. What medicine, material, fuel, or toxin emerges from this matter?"""

    # Call Ollama
    print(f"🦠 Bacteria metabolizing {len(matter_ids)} matter entries...")
    response = call_ollama(user_prompt, system_prompt)

    # Parse JSON response
    try:
        # Try to extract JSON from response (in case LLM adds extra text)
        import re

        # First try markdown code blocks
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            response = response.split("```")[1].split("```")[0].strip()

        # Find JSON object by regex - more robust pattern
        # This will match a JSON object even if there's text before/after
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

        # Add metadata
        synthesis["derived_from"] = "|".join(matter_ids)
        synthesis["harvest_date"] = datetime.now().strftime("%Y-%m-%d")

        return synthesis

    except (json.JSONDecodeError, ValueError) as e:
        print(f"❌ Failed to parse synthesis response: {e}")
        print(f"Raw response:\n{response}")
        raise


def save_synthesis(synthesis: dict) -> str:
    """Save synthesis to CSV and return the new ID."""
    # Load existing syntheses
    csv_path = DATA_DIR / "synthesis_outputs.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)
        # Get next ID
        last_id = df["id"].max()
        if pd.isna(last_id):
            next_num = 1
        else:
            next_num = int(last_id.split("_")[1]) + 1
    else:
        df = pd.DataFrame()
        next_num = 1

    synthesis_id = f"so_{next_num:03d}"

    # Create new row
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

    # Append and save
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
        # Synthesize
        synthesis = synthesize_matter(matter_ids)

        print("\n🦠 SYNTHESIS COMPLETE:")
        print(f"   Type: {synthesis['type']}")
        print(f"   Concentration: {synthesis['concentration']}/5")
        print(f"   Label: {synthesis['label']}")
        print(f"   Description: {synthesis['description']}")
        print(f"   Application: {synthesis['application']}")

        # Save
        synthesis_id = save_synthesis(synthesis)
        print(f"\n✅ Harvested as {synthesis_id}")

    except Exception as e:
        print(f"\n❌ Synthesis failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
