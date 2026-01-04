"""
Core functionality tests for Synthesis Pool.

Run with: python -m pytest tests/ -v
"""
import sys
import os
import tempfile
import shutil
from datetime import date
from pathlib import Path

# Add parent dir to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from models import (
    MemoryMatter, SynthesisOutput, PoolState,
    TimestampConfidence, DecayState, SynthesisType, PoolHealth
)


class TestMemoryMatter:
    """Test MemoryMatter model validation and conversion."""

    def test_valid_memory_creation(self):
        """Test creating a valid memory matter object."""
        memory = MemoryMatter(
            id="mm_001",
            timestamp_actual=date(2024, 12, 15),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="journal",
            source_date=date.today(),
            raw="Test memory content",
            layers="work|self",
            tags="test,validation",
            toxicity=3,
            nutrient_density=4,
            decay_state=DecayState.FRESH
        )
        assert memory.id == "mm_001"
        assert memory.toxicity == 3
        assert memory.nutrient_density == 4

    def test_string_to_enum_conversion(self):
        """Test that string values are converted to enums."""
        memory = MemoryMatter(
            id="mm_002",
            timestamp_actual="2024-12-15",
            timestamp_confidence="exact",
            source_type="recall",
            source_date="2024-12-20",
            raw="Test content",
            layers="self",
            tags="test",
            toxicity=2,
            nutrient_density=3,
            decay_state="fresh"
        )
        assert memory.timestamp_confidence == TimestampConfidence.EXACT
        assert memory.decay_state == DecayState.FRESH
        assert isinstance(memory.timestamp_actual, date)

    def test_invalid_toxicity_raises(self):
        """Test that invalid toxicity values raise ValueError."""
        with pytest.raises(ValueError, match="toxicity must be 0-5"):
            MemoryMatter(
                id="mm_003",
                timestamp_actual=date(2024, 12, 15),
                timestamp_confidence=TimestampConfidence.EXACT,
                source_type="journal",
                source_date=date.today(),
                raw="Test",
                layers="self",
                tags="",
                toxicity=6,  # Invalid
                nutrient_density=3,
                decay_state=DecayState.FRESH
            )

    def test_invalid_nutrient_raises(self):
        """Test that invalid nutrient density raises ValueError."""
        with pytest.raises(ValueError, match="nutrient_density must be 0-5"):
            MemoryMatter(
                id="mm_004",
                timestamp_actual=date(2024, 12, 15),
                timestamp_confidence=TimestampConfidence.EXACT,
                source_type="journal",
                source_date=date.today(),
                raw="Test",
                layers="self",
                tags="",
                toxicity=3,
                nutrient_density=-1,  # Invalid
                decay_state=DecayState.FRESH
            )

    def test_to_dict_and_from_dict(self):
        """Test round-trip conversion to/from dict."""
        original = MemoryMatter(
            id="mm_005",
            timestamp_actual=date(2024, 12, 15),
            timestamp_confidence=TimestampConfidence.MONTH,
            source_type="artifact",
            source_date=date(2024, 12, 20),
            raw="Test memory",
            layers="work|self|relational",
            tags="important,milestone",
            toxicity=1,
            nutrient_density=5,
            decay_state=DecayState.COMPOSTING,
            name="test name",
            pool_reaction="test reaction",
            linked_matter="mm_001,mm_002"
        )

        data = original.to_dict()
        restored = MemoryMatter.from_dict(data)

        assert restored.id == original.id
        assert restored.raw == original.raw
        assert restored.toxicity == original.toxicity
        assert restored.name == original.name


class TestSynthesisOutput:
    """Test SynthesisOutput model."""

    def test_valid_synthesis_creation(self):
        """Test creating a valid synthesis output."""
        synthesis = SynthesisOutput(
            id="so_001",
            type=SynthesisType.MEDICINE,
            derived_from="mm_001,mm_002",
            concentration=4,
            label="Test Insight",
            description="A test synthesis",
            application="For testing",
            harvest_date=date.today()
        )
        assert synthesis.id == "so_001"
        assert synthesis.type == SynthesisType.MEDICINE

    def test_invalid_concentration_raises(self):
        """Test that invalid concentration raises ValueError."""
        with pytest.raises(ValueError, match="concentration must be 1-5"):
            SynthesisOutput(
                id="so_002",
                type=SynthesisType.FUEL,
                derived_from="mm_001",
                concentration=0,  # Invalid
                label="Test",
                description="Test",
                application="Test",
                harvest_date=date.today()
            )

    def test_string_type_conversion(self):
        """Test string to enum conversion for type."""
        synthesis = SynthesisOutput(
            id="so_003",
            type="toxin",
            derived_from="mm_001",
            concentration=3,
            label="Warning Pattern",
            description="Something to avoid",
            application="Pattern awareness",
            harvest_date="2024-12-20"
        )
        assert synthesis.type == SynthesisType.TOXIN
        assert isinstance(synthesis.harvest_date, date)


class TestPoolState:
    """Test PoolState model."""

    def test_valid_pool_state(self):
        """Test creating a valid pool state."""
        state = PoolState(
            snapshot_date=date.today(),
            health=PoolHealth.THRIVING,
            matter_count=50,
            active_synthesis="Processing 3 entries",
            distress_signals="None",
            contamination="None"
        )
        assert state.health == PoolHealth.THRIVING
        assert state.matter_count == 50

    def test_string_health_conversion(self):
        """Test string to enum conversion for health."""
        state = PoolState(
            snapshot_date="2024-12-20",
            health="stressed",
            matter_count=25,
            active_synthesis="None",
            distress_signals="Timeline gaps detected",
            contamination="High toxicity"
        )
        assert state.health == PoolHealth.STRESSED
        assert isinstance(state.snapshot_date, date)


class TestEnumValues:
    """Test that all enum values are valid."""

    def test_timestamp_confidence_values(self):
        """Test all timestamp confidence values."""
        assert TimestampConfidence.EXACT.value == "exact"
        assert TimestampConfidence.MONTH.value == "month"
        assert TimestampConfidence.QUARTER.value == "quarter"
        assert TimestampConfidence.FUZZY.value == "fuzzy"

    def test_decay_state_values(self):
        """Test all decay state values."""
        assert DecayState.FRESH.value == "fresh"
        assert DecayState.COMPOSTING.value == "composting"
        assert DecayState.INERT.value == "inert"

    def test_synthesis_type_values(self):
        """Test all synthesis type values."""
        assert SynthesisType.MEDICINE.value == "medicine"
        assert SynthesisType.MATERIAL.value == "material"
        assert SynthesisType.FUEL.value == "fuel"
        assert SynthesisType.TOXIN.value == "toxin"
        assert SynthesisType.UNKNOWN.value == "unknown"

    def test_pool_health_values(self):
        """Test all pool health values."""
        assert PoolHealth.THRIVING.value == "thriving"
        assert PoolHealth.STRESSED.value == "stressed"
        assert PoolHealth.TRAUMATIZED.value == "traumatized"
        assert PoolHealth.DISSOCIATED.value == "dissociated"


class TestOperationsWithTempData:
    """Test operations using temporary data directory."""

    @pytest.fixture(autouse=True)
    def setup_temp_data(self, tmp_path, monkeypatch):
        """Set up temporary data directory for each test."""
        # Create temp data directory
        self.temp_data = tmp_path / "data"
        self.temp_data.mkdir()

        # Patch the operations module to use temp directory
        import operations
        monkeypatch.setattr(operations, "DATA_DIR", self.temp_data)
        monkeypatch.setattr(operations, "MEMORY_MATTER_CSV", self.temp_data / "memory_matter.csv")
        monkeypatch.setattr(operations, "SYNTHESIS_OUTPUTS_CSV", self.temp_data / "synthesis_outputs.csv")
        monkeypatch.setattr(operations, "POOL_STATES_CSV", self.temp_data / "pool_states.csv")

    def test_ensure_data_files_creates_csvs(self):
        """Test that ensure_data_files creates necessary CSV files."""
        import operations
        operations.ensure_data_files()

        assert (self.temp_data / "memory_matter.csv").exists()
        assert (self.temp_data / "synthesis_outputs.csv").exists()
        assert (self.temp_data / "pool_states.csv").exists()

    def test_get_next_id_sequential(self):
        """Test that IDs are generated sequentially."""
        import operations
        operations.ensure_data_files()

        # First ID should be 001
        first_id = operations.get_next_id("mm", self.temp_data / "memory_matter.csv")
        assert first_id == "mm_001"

    def test_feed_memory_creates_entry(self):
        """Test that feed_memory creates a new entry."""
        import operations

        memory = operations.feed_memory(
            timestamp_actual=date(2024, 12, 15),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="journal",
            raw="Test memory content",
            layers="work|self",
            tags="test",
            toxicity=2,
            nutrient_density=4,
            auto_name=False  # Skip LLM naming
        )

        assert memory.id == "mm_001"
        assert memory.raw == "Test memory content"

        # Verify it's in the CSV
        import pandas as pd
        df = pd.read_csv(self.temp_data / "memory_matter.csv")
        assert len(df) == 1
        assert df.iloc[0]['id'] == "mm_001"

    def test_query_memory_filters(self):
        """Test that query_memory filters correctly."""
        import operations

        # Create some test memories
        operations.feed_memory(
            timestamp_actual=date(2024, 1, 15),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="journal",
            raw="January entry",
            layers="work",
            tags="work,early",
            toxicity=1,
            nutrient_density=3,
            auto_name=False
        )

        operations.feed_memory(
            timestamp_actual=date(2024, 6, 15),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="recall",
            raw="June entry",
            layers="self",
            tags="personal,summer",
            toxicity=4,
            nutrient_density=5,
            auto_name=False
        )

        # Query by date
        result = operations.query_memory(date_after=date(2024, 3, 1))
        assert len(result) == 1
        assert result.iloc[0]['raw'] == "June entry"

        # Query by layer
        result = operations.query_memory(layers=["work"])
        assert len(result) == 1
        assert result.iloc[0]['raw'] == "January entry"

        # Query by min toxicity
        result = operations.query_memory(min_toxicity=3)
        assert len(result) == 1
        assert result.iloc[0]['toxicity'] == 4

    def test_harvest_synthesis_creates_entry(self):
        """Test that harvest_synthesis creates a new synthesis."""
        import operations

        synthesis = operations.harvest_synthesis(
            synthesis_type=SynthesisType.MEDICINE,
            derived_from="mm_001,mm_002",
            concentration=4,
            label="Test Insight",
            description="A healing insight",
            application="Apply when stressed"
        )

        assert synthesis.id == "so_001"
        assert synthesis.type == SynthesisType.MEDICINE

        # Verify it's in the CSV
        import pandas as pd
        df = pd.read_csv(self.temp_data / "synthesis_outputs.csv")
        assert len(df) == 1

    def test_observe_pool_empty(self):
        """Test observe_pool with empty pool."""
        import operations

        state = operations.observe_pool()

        assert state.health == PoolHealth.DISSOCIATED
        assert state.matter_count == 0
        assert "no data" in state.distress_signals.lower()

    def test_observe_pool_with_data(self):
        """Test observe_pool with some data."""
        import operations

        # Add some memories
        operations.feed_memory(
            timestamp_actual=date(2024, 12, 1),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="journal",
            raw="Good day",
            layers="self",
            tags="positive",
            toxicity=0,
            nutrient_density=5,
            auto_name=False
        )

        operations.feed_memory(
            timestamp_actual=date(2024, 12, 5),
            timestamp_confidence=TimestampConfidence.EXACT,
            source_type="journal",
            raw="Another good day",
            layers="self",
            tags="positive",
            toxicity=1,
            nutrient_density=4,
            auto_name=False
        )

        state = operations.observe_pool()

        assert state.matter_count == 2
        # With low toxicity and high nutrients, should be thriving
        assert state.health in [PoolHealth.THRIVING, PoolHealth.STRESSED]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
