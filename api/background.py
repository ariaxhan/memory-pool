"""
Background Worker - Autonomous bacteria and oracle operations.

Runs periodic tasks automatically:
- Bacteria discovery and synthesis every 5 minutes
- Oracle pattern analysis on new memories
- Person extraction and tagging
"""

import asyncio
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import sys

# Add parent for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger("background")

# Configuration
SYNTHESIS_INTERVAL_SECONDS = 300  # 5 minutes
ORACLE_INTERVAL_SECONDS = 600    # 10 minutes
MAX_AUTO_SYNTHESES_PER_RUN = 3   # Don't synthesize too many at once


class BacteriaWorker:
    """Autonomous bacteria that runs in the background."""

    def __init__(self):
        self.running = False
        self.last_synthesis_run: Optional[datetime] = None
        self.last_oracle_run: Optional[datetime] = None
        self.synthesis_count = 0
        self._task: Optional[asyncio.Task] = None

    async def start(self):
        """Start the background worker."""
        if self.running:
            return

        self.running = True
        logger.info("[bacteria] Background worker starting...")
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self):
        """Stop the background worker."""
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("[bacteria] Background worker stopped")

    async def _run_loop(self):
        """Main background loop."""
        # Wait a bit before first run to let app fully start
        await asyncio.sleep(10)

        while self.running:
            try:
                # Run bacteria discovery and synthesis
                await self._run_bacteria_cycle()

                # Run oracle auto-analysis periodically
                await self._run_oracle_cycle()

            except Exception as e:
                logger.error(f"[bacteria] Error in background loop: {e}")

            # Sleep before next cycle
            await asyncio.sleep(60)  # Check every minute, but respect intervals

    async def _run_bacteria_cycle(self):
        """Run bacteria discovery and auto-synthesis."""
        now = datetime.now()

        # Check if enough time has passed since last run
        if self.last_synthesis_run:
            elapsed = (now - self.last_synthesis_run).total_seconds()
            if elapsed < SYNTHESIS_INTERVAL_SECONDS:
                return

        logger.info("[bacteria] Starting autonomous discovery cycle...")
        self.last_synthesis_run = now

        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            opportunities = await loop.run_in_executor(
                None,
                self._discover_and_synthesize
            )

            if opportunities:
                logger.info(f"[bacteria] Synthesized {len(opportunities)} new outputs")
                self.synthesis_count += len(opportunities)
        except Exception as e:
            logger.error(f"[bacteria] Discovery cycle failed: {e}")

    def _discover_and_synthesize(self) -> list:
        """Synchronous discovery and synthesis (runs in thread pool)."""
        from bacteria import discover_synthesis_opportunities
        from synthesize_with_llm import synthesize_matter, save_synthesis

        synthesized = []

        try:
            # Discover opportunities
            opportunities = discover_synthesis_opportunities(limit=10)

            if not opportunities:
                logger.info("[bacteria] No synthesis opportunities found")
                return []

            # Auto-synthesize top opportunities
            for opp in opportunities[:MAX_AUTO_SYNTHESES_PER_RUN]:
                try:
                    # Skip if very low score
                    if opp['score'] < 5.0:
                        continue

                    logger.info(f"[bacteria] Auto-synthesizing cluster: {opp['matter_ids']}")

                    # Synthesize with person extraction
                    synthesis = synthesize_matter(opp['matter_ids'])

                    # Extract and tag people from synthesis
                    self._extract_and_tag_people(synthesis, opp['matter_ids'])

                    # Save synthesis
                    synthesis_id = save_synthesis(synthesis)
                    synthesis['id'] = synthesis_id
                    synthesized.append(synthesis)

                    logger.info(f"[bacteria] Created synthesis: {synthesis_id}")

                except Exception as e:
                    logger.error(f"[bacteria] Failed to synthesize cluster: {e}")
                    continue

        except Exception as e:
            logger.error(f"[bacteria] Discovery failed: {e}")

        return synthesized

    def _extract_and_tag_people(self, synthesis: dict, matter_ids: list):
        """Extract people mentioned in synthesis and update matter tags."""
        import pandas as pd
        from llm import ollama

        DATA_DIR = Path(__file__).parent.parent / "data"

        try:
            # Use LLM to extract people from the synthesis description + label
            text = f"{synthesis.get('label', '')} {synthesis.get('description', '')} {synthesis.get('application', '')}"

            prompt = f"""Extract any people names mentioned in this text. Return ONLY a JSON array of names, nothing else.
If no people are mentioned, return an empty array: []

Text: {text}

Response (JSON array only):"""

            response = ollama.chat(prompt, system="You extract people names. Respond ONLY with a JSON array.", max_tokens=100)

            # Parse response
            import json
            import re

            # Find array in response
            match = re.search(r'\[.*?\]', response, re.DOTALL)
            if match:
                people = json.loads(match.group(0))

                if people and isinstance(people, list):
                    # Update matter tags with these people
                    self._update_matter_tags(matter_ids, people, DATA_DIR)
                    logger.info(f"[bacteria] Extracted people: {people}")

        except Exception as e:
            logger.debug(f"[bacteria] Person extraction failed: {e}")

    def _update_matter_tags(self, matter_ids: list, people: list, data_dir: Path):
        """Update memory matter tags with extracted people."""
        import pandas as pd

        try:
            matter_file = data_dir / "memory_matter.csv"
            df = pd.read_csv(matter_file)

            for matter_id in matter_ids:
                idx = df[df['id'] == matter_id].index
                if len(idx) > 0:
                    current_tags = str(df.loc[idx[0], 'tags'])
                    current_tags_list = [t.strip() for t in current_tags.split(',') if t.strip()]

                    # Add new people if not already tagged
                    for person in people:
                        if person and person not in current_tags_list:
                            current_tags_list.append(person)

                    df.loc[idx[0], 'tags'] = ','.join(current_tags_list)

            df.to_csv(matter_file, index=False)

        except Exception as e:
            logger.error(f"[bacteria] Failed to update matter tags: {e}")

    async def _run_oracle_cycle(self):
        """Run oracle auto-analysis on recent memories."""
        now = datetime.now()

        # Check if enough time has passed
        if self.last_oracle_run:
            elapsed = (now - self.last_oracle_run).total_seconds()
            if elapsed < ORACLE_INTERVAL_SECONDS:
                return

        self.last_oracle_run = now

        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._run_oracle_analysis)
        except Exception as e:
            logger.error(f"[bacteria] Oracle cycle failed: {e}")

    def _run_oracle_analysis(self):
        """Run oracle pattern detection on memories without pool_reaction."""
        import pandas as pd
        from llm import ollama
        from llm.prompts.system import format_prompt, _ANALYST

        DATA_DIR = Path(__file__).parent.parent / "data"

        try:
            matter_file = DATA_DIR / "memory_matter.csv"
            df = pd.read_csv(matter_file)

            # Find memories without pool_reaction
            empty_reactions = df[df['pool_reaction'].isna() | (df['pool_reaction'] == '')]

            if empty_reactions.empty:
                return

            # Process up to 5 memories per cycle
            for _, row in empty_reactions.head(5).iterrows():
                try:
                    prompt = f"""Briefly analyze this memory (1-2 sentences):

Content: {row['raw']}
Date: {row['timestamp_actual']}
Toxicity: {row['toxicity']}/5
Nutrient: {row['nutrient_density']}/5
Layers: {row['layers']}

What does this reveal about the person's state or patterns?"""

                    response = ollama.chat(prompt, system=format_prompt(_ANALYST), max_tokens=100)

                    # Update pool_reaction
                    idx = df[df['id'] == row['id']].index
                    if len(idx) > 0:
                        df.loc[idx[0], 'pool_reaction'] = response.strip()

                    logger.info(f"[oracle] Auto-analyzed memory: {row['id']}")

                except Exception as e:
                    logger.debug(f"[oracle] Failed to analyze {row['id']}: {e}")
                    continue

            df.to_csv(matter_file, index=False)

        except Exception as e:
            logger.error(f"[oracle] Analysis failed: {e}")

    def get_status(self) -> dict:
        """Get worker status."""
        return {
            "running": self.running,
            "synthesis_count": self.synthesis_count,
            "last_synthesis_run": self.last_synthesis_run.isoformat() if self.last_synthesis_run else None,
            "last_oracle_run": self.last_oracle_run.isoformat() if self.last_oracle_run else None
        }


# Global worker instance
worker = BacteriaWorker()


async def start_background_worker():
    """Start the background worker."""
    await worker.start()


async def stop_background_worker():
    """Stop the background worker."""
    await worker.stop()


def get_worker_status() -> dict:
    """Get worker status."""
    return worker.get_status()
