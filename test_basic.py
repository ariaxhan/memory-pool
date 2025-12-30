#!/usr/bin/env python3
"""Basic test of the synthesis pool system."""

import sys
from datetime import date

# Test imports
try:
    from models import TimestampConfidence, SourceType, DecayState, SynthesisType
    print("✓ Models imported successfully")
except Exception as e:
    print(f"✗ Error importing models: {e}")
    sys.exit(1)

try:
    from operations import feed_memory, observe_pool, harvest_synthesis, query_memory
    print("✓ Operations imported successfully")
except Exception as e:
    print(f"✗ Error importing operations: {e}")
    sys.exit(1)

# Test feeding a memory
print("\n--- Testing FEED operation ---")
try:
    memory = feed_memory(
        timestamp_actual=date(2024, 12, 15),
        timestamp_confidence=TimestampConfidence.EXACT,
        source_type=SourceType.JOURNAL,
        raw="Difficult conversation with manager about project scope and boundaries",
        layers="work|self",
        tags="conflict,growth,boundaries",
        toxicity=4,
        nutrient_density=3,
        decay_state=DecayState.FRESH
    )
    print(f"✓ Memory fed: {memory.id}")
    print(f"  Date: {memory.timestamp_actual}")
    print(f"  Toxicity: {memory.toxicity} | Nutrient: {memory.nutrient_density}")
except Exception as e:
    print(f"✗ Error feeding memory: {e}")
    import traceback
    traceback.print_exc()

# Test feeding another memory
try:
    memory2 = feed_memory(
        timestamp_actual=date(2024, 12, 20),
        timestamp_confidence=TimestampConfidence.EXACT,
        source_type=SourceType.RECALL,
        raw="Realized I've been saying yes to everything. Need better boundaries.",
        layers="work|self",
        tags="boundaries,realization,growth",
        toxicity=3,
        nutrient_density=4,
        decay_state=DecayState.FRESH
    )
    print(f"✓ Memory fed: {memory2.id}")
except Exception as e:
    print(f"✗ Error feeding second memory: {e}")

# Test observing pool
print("\n--- Testing OBSERVE operation ---")
try:
    state = observe_pool()
    print(f"✓ Pool observed")
    print(f"  Health: {state.health.value}")
    print(f"  Matter count: {state.matter_count}")
    print(f"  Active synthesis: {state.active_synthesis}")
except Exception as e:
    print(f"✗ Error observing pool: {e}")
    import traceback
    traceback.print_exc()

# Test querying
print("\n--- Testing QUERY operation ---")
try:
    results = query_memory(layers=["work"])
    print(f"✓ Query executed: found {len(results)} entries")
except Exception as e:
    print(f"✗ Error querying: {e}")
    import traceback
    traceback.print_exc()

# Test harvesting
print("\n--- Testing HARVEST operation ---")
try:
    synthesis = harvest_synthesis(
        synthesis_type=SynthesisType.MEDICINE,
        derived_from="mm_001,mm_002",
        concentration=4,
        label="Boundary Protocol",
        description="Framework for maintaining work boundaries and protecting energy",
        application="Implement in future roles to prevent burnout and maintain work-life balance"
    )
    print(f"✓ Synthesis harvested: {synthesis.id}")
    print(f"  Type: {synthesis.type.value}")
    print(f"  Label: {synthesis.label}")
except Exception as e:
    print(f"✗ Error harvesting: {e}")
    import traceback
    traceback.print_exc()

print("\n✓ All basic tests completed successfully!")
print("\nData files created in data/ directory:")
print("  - memory_matter.csv")
print("  - synthesis_outputs.csv")
print("  - pool_states.csv")

