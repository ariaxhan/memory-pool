"""
Bacteria Discovery Engine - Autonomous synthesis cluster detection.

The bacteria autonomously discover synthesis opportunities by:
- Detecting tag co-occurrence clusters
- Finding temporal proximity groups
- Identifying layer-specific colonies
- Seeking high-nutrient matter
- Processing high-toxicity clusters
"""

import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from typing import List, Dict, Tuple
import itertools


DATA_DIR = Path(__file__).parent / "data"


def load_matter() -> pd.DataFrame:
    """Load memory matter."""
    return pd.read_csv(DATA_DIR / "memory_matter.csv")


def load_syntheses() -> pd.DataFrame:
    """Load existing syntheses."""
    path = DATA_DIR / "synthesis_outputs.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame(columns=["id", "type", "derived_from", "concentration", "label", "description", "application", "harvest_date"])


def get_unprocessed_matter(matter_df: pd.DataFrame, synthesis_df: pd.DataFrame) -> pd.DataFrame:
    """Get matter that hasn't been synthesized yet."""
    if synthesis_df.empty:
        return matter_df

    # Extract all matter IDs that have been used in syntheses
    used_ids = set()
    for derived in synthesis_df["derived_from"].dropna():
        ids = derived.replace(",", "|").split("|")
        used_ids.update(ids)

    # Return matter not yet processed
    return matter_df[~matter_df["id"].isin(used_ids)]


def discover_tag_clusters(matter_df: pd.DataFrame, min_shared_tags: int = 2, max_cluster_size: int = 4) -> List[List[str]]:
    """
    Bacteria discover clusters of memories with shared tags.

    Returns: List of matter ID clusters
    """
    clusters = []

    # Build tag index
    tag_index = defaultdict(list)
    for _, row in matter_df.iterrows():
        tags = [t.strip() for t in str(row["tags"]).split(",") if t.strip()]
        for tag in tags:
            tag_index[tag].append(row["id"])

    # Find clusters with shared tags (optimized - limit combinations)
    seen_combinations = set()

    for tag, matter_ids in tag_index.items():
        if len(matter_ids) >= 2:
            # Take only first 10 to avoid combinatorial explosion
            matter_ids = matter_ids[:10]

            # Group memories sharing this tag
            for cluster_size in range(2, min(max_cluster_size + 1, len(matter_ids) + 1)):
                # Limit combinations to first 20
                for i, combo in enumerate(itertools.combinations(matter_ids, cluster_size)):
                    if i >= 20:  # Stop after 20 combinations per size
                        break

                    combo_key = tuple(sorted(combo))
                    if combo_key not in seen_combinations:
                        # Check if they share enough tags
                        shared_tag_count = count_shared_tags(matter_df, list(combo))
                        if shared_tag_count >= min_shared_tags:
                            clusters.append(list(combo))
                            seen_combinations.add(combo_key)

    return clusters


def count_shared_tags(matter_df: pd.DataFrame, matter_ids: List[str]) -> int:
    """Count how many tags are shared across all matter entries."""
    tag_sets = []
    for mid in matter_ids:
        row = matter_df[matter_df["id"] == mid].iloc[0]
        tags = set(t.strip() for t in str(row["tags"]).split(",") if t.strip())
        tag_sets.append(tags)

    if not tag_sets:
        return 0

    # Count tags present in all entries
    shared = tag_sets[0]
    for tags in tag_sets[1:]:
        shared = shared.intersection(tags)

    return len(shared)


def discover_temporal_clusters(matter_df: pd.DataFrame, window_days: int = 7, max_cluster_size: int = 4) -> List[List[str]]:
    """
    Bacteria discover clusters of memories from similar time periods.

    Returns: List of matter ID clusters
    """
    clusters = []

    # Convert timestamps
    matter_df = matter_df.copy()
    matter_df["date"] = pd.to_datetime(matter_df["timestamp_actual"])
    matter_df = matter_df.sort_values("date")

    # Sliding window approach
    for i, row in matter_df.iterrows():
        window_end = row["date"] + timedelta(days=window_days)

        # Find memories in this window
        window_matter = matter_df[
            (matter_df["date"] >= row["date"]) &
            (matter_df["date"] <= window_end)
        ]

        if len(window_matter) >= 2:
            # Take up to max_cluster_size from this window
            cluster_ids = window_matter.head(max_cluster_size)["id"].tolist()
            if len(cluster_ids) >= 2:
                clusters.append(cluster_ids)

    # Deduplicate
    unique_clusters = []
    seen = set()
    for cluster in clusters:
        key = tuple(sorted(cluster))
        if key not in seen:
            unique_clusters.append(cluster)
            seen.add(key)

    return unique_clusters


def discover_layer_clusters(matter_df: pd.DataFrame, max_cluster_size: int = 4) -> List[List[str]]:
    """
    Bacteria discover clusters within specific life layers.

    Returns: List of matter ID clusters
    """
    clusters = []

    # Group by primary layer (first in pipe-separated list)
    for _, group in matter_df.groupby(matter_df["layers"].str.split("|").str[0]):
        if len(group) >= 2:
            # Create clusters of 2-4 from this layer (limit to avoid explosion)
            ids = group["id"].tolist()[:15]  # Limit to 15 per layer
            for cluster_size in range(2, min(max_cluster_size + 1, len(ids) + 1)):
                for i, combo in enumerate(itertools.combinations(ids, cluster_size)):
                    if i >= 15:  # Max 15 combinations per size
                        break
                    clusters.append(list(combo))

    return clusters


def discover_toxicity_clusters(matter_df: pd.DataFrame, min_toxicity: int = 4, max_cluster_size: int = 3) -> List[List[str]]:
    """
    Bacteria discover high-toxicity matter that needs processing into medicine.

    Returns: List of matter ID clusters
    """
    clusters = []

    # Get high-toxicity matter
    toxic_matter = matter_df[matter_df["toxicity"] >= min_toxicity]

    if len(toxic_matter) >= 2:
        # Group toxic matter (limit combinations)
        ids = toxic_matter["id"].tolist()[:12]  # Limit to 12
        for cluster_size in range(2, min(max_cluster_size + 1, len(ids) + 1)):
            for i, combo in enumerate(itertools.combinations(ids, cluster_size)):
                if i >= 15:  # Max 15 per size
                    break
                clusters.append(list(combo))

    return clusters


def discover_nutrient_clusters(matter_df: pd.DataFrame, min_nutrient: int = 4, max_cluster_size: int = 4) -> List[List[str]]:
    """
    Bacteria seek high-nutrient matter for synthesis into materials/fuel.

    Returns: List of matter ID clusters
    """
    clusters = []

    # Get high-nutrient matter
    nutrient_matter = matter_df[matter_df["nutrient_density"] >= min_nutrient]

    if len(nutrient_matter) >= 2:
        # Group by shared characteristics (limit combinations)
        ids = nutrient_matter["id"].tolist()[:12]  # Limit to 12
        for cluster_size in range(2, min(max_cluster_size + 1, len(ids) + 1)):
            for i, combo in enumerate(itertools.combinations(ids, cluster_size)):
                if i >= 15:  # Max 15 per size
                    break
                clusters.append(list(combo))

    return clusters


def rank_clusters(clusters: List[List[str]], matter_df: pd.DataFrame) -> List[Tuple[List[str], float]]:
    """
    Rank clusters by synthesis potential.

    Higher scores = better synthesis candidates
    Scoring factors:
    - Average nutrient density
    - Tag coherence
    - Toxicity (high toxicity = needs processing)
    - Smaller clusters (more precise)
    """
    scored_clusters = []

    for cluster in clusters:
        cluster_matter = matter_df[matter_df["id"].isin(cluster)]

        # Calculate scores
        avg_nutrient = cluster_matter["nutrient_density"].mean()
        avg_toxicity = cluster_matter["toxicity"].mean()
        shared_tags = count_shared_tags(matter_df, cluster)
        size_penalty = len(cluster) * 0.1  # Prefer smaller clusters

        # Combined score
        score = (
            avg_nutrient * 2.0 +          # Nutrient is important
            shared_tags * 1.5 +            # Tag coherence matters
            (avg_toxicity / 2) +           # High toxicity needs processing
            (4 - size_penalty)             # Smaller is better
        )

        scored_clusters.append((cluster, score))

    # Sort by score (descending)
    scored_clusters.sort(key=lambda x: x[1], reverse=True)

    return scored_clusters


def discover_synthesis_opportunities(limit: int = 20) -> List[Dict]:
    """
    Main bacteria discovery function.

    Returns: List of synthesis opportunities (clusters) ranked by priority
    """
    matter_df = load_matter()
    synthesis_df = load_syntheses()

    # Only look at unprocessed matter
    unprocessed = get_unprocessed_matter(matter_df, synthesis_df)

    if unprocessed.empty:
        return []

    print(f"🦠 Bacteria scanning {len(unprocessed)} unprocessed memories...")

    # Run all discovery mechanisms
    all_clusters = []

    # Tag-based discovery
    tag_clusters = discover_tag_clusters(unprocessed, min_shared_tags=2, max_cluster_size=4)
    all_clusters.extend(tag_clusters)
    print(f"   Found {len(tag_clusters)} tag clusters")

    # Temporal discovery
    temporal_clusters = discover_temporal_clusters(unprocessed, window_days=7, max_cluster_size=4)
    all_clusters.extend(temporal_clusters)
    print(f"   Found {len(temporal_clusters)} temporal clusters")

    # Layer discovery
    layer_clusters = discover_layer_clusters(unprocessed, max_cluster_size=4)
    all_clusters.extend(layer_clusters)
    print(f"   Found {len(layer_clusters)} layer clusters")

    # Toxicity processing
    toxicity_clusters = discover_toxicity_clusters(unprocessed, min_toxicity=4, max_cluster_size=3)
    all_clusters.extend(toxicity_clusters)
    print(f"   Found {len(toxicity_clusters)} toxicity clusters")

    # Nutrient seeking
    nutrient_clusters = discover_nutrient_clusters(unprocessed, min_nutrient=4, max_cluster_size=4)
    all_clusters.extend(nutrient_clusters)
    print(f"   Found {len(nutrient_clusters)} nutrient clusters")

    # Deduplicate
    unique_clusters = []
    seen = set()
    for cluster in all_clusters:
        key = tuple(sorted(cluster))
        if key not in seen:
            unique_clusters.append(cluster)
            seen.add(key)

    print(f"   Total unique clusters: {len(unique_clusters)}")

    # Rank clusters
    ranked = rank_clusters(unique_clusters, matter_df)

    # Return top opportunities with metadata
    opportunities = []
    for cluster, score in ranked[:limit]:
        cluster_matter = matter_df[matter_df["id"].isin(cluster)]

        # Determine likely synthesis type based on metadata
        avg_toxicity = cluster_matter["toxicity"].mean()
        avg_nutrient = cluster_matter["nutrient_density"].mean()

        if avg_toxicity >= 4:
            suggested_type = "medicine"  # Process toxicity into healing
        elif avg_nutrient >= 4:
            suggested_type = "material"  # High nutrient = building blocks
        elif avg_toxicity <= 2 and avg_nutrient >= 3:
            suggested_type = "fuel"      # Low toxicity, good nutrient = energy
        else:
            suggested_type = "unknown"

        opportunities.append({
            "matter_ids": cluster,
            "score": score,
            "size": len(cluster),
            "avg_toxicity": round(avg_toxicity, 1),
            "avg_nutrient": round(avg_nutrient, 1),
            "suggested_type": suggested_type,
            "shared_tags": count_shared_tags(matter_df, cluster),
            "preview": cluster_matter.iloc[0]["raw"][:100] + "..." if len(cluster_matter) > 0 else ""
        })

    return opportunities


if __name__ == "__main__":
    # Test discovery
    opportunities = discover_synthesis_opportunities(limit=10)

    print(f"\n🦠 BACTERIA DISCOVERED {len(opportunities)} SYNTHESIS OPPORTUNITIES:\n")

    for i, opp in enumerate(opportunities[:5], 1):
        print(f"{i}. Cluster of {opp['size']} memories (score: {opp['score']:.1f})")
        print(f"   IDs: {', '.join(opp['matter_ids'])}")
        print(f"   Toxicity: {opp['avg_toxicity']}/5 | Nutrient: {opp['avg_nutrient']}/5")
        print(f"   Suggested type: {opp['suggested_type']}")
        print(f"   Preview: {opp['preview']}")
        print()
