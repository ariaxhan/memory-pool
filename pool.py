#!/usr/bin/env python3
"""
Synthesis Pool — CLI Interface
Personal data archaeology system using synthesis pool metaphor.
"""
import click
from datetime import datetime
from pathlib import Path

from models import TimestampConfidence, DecayState, SynthesisType
from operations import (
    feed_memory, observe_pool, harvest_synthesis, query_memory,
    ensure_data_files
)
from viz import (
    viz_timeline_density, viz_layer_heatmap, viz_toxicity_nutrient_scatter,
    viz_tag_cooccurrence, viz_synthesis_network, viz_all
)
from predict import PoolPredictor


@click.group()
def cli():
    """
    Synthesis Pool — Personal data archaeology system.
    
    The pool is a living memory substrate that metabolizes raw inputs
    (journals, recall, artifacts, fiction) into usable outputs (patterns, insights, resolutions).
    """
    ensure_data_files()


@cli.command()
@click.option('--date', 'timestamp_actual', required=True, help='When event occurred (YYYY-MM-DD)')
@click.option('--confidence', type=click.Choice(['exact', 'month', 'quarter', 'fuzzy']), default='exact', help='Timestamp confidence')
@click.option('--source', 'source_type', required=True, help='Source type (accepts any string)')
@click.option('--raw', required=True, help='The actual content/description')
@click.option('--layers', required=True, help='Pipe-separated layers (e.g., work|self|relational)')
@click.option('--tags', required=True, help='Comma-separated tags')
@click.option('--toxicity', type=click.IntRange(0, 5), required=True, help='Toxicity level (0-5)')
@click.option('--nutrient', 'nutrient_density', type=click.IntRange(0, 5), required=True, help='Nutrient density (0-5)')
@click.option('--decay', 'decay_state', type=click.Choice(['fresh', 'composting', 'inert']), default='fresh', help='Decay state')
@click.option('--reaction', 'pool_reaction', default=None, help='Pool reaction (optional)')
@click.option('--linked', 'linked_matter', default=None, help='Linked matter IDs (comma-separated, optional)')
def feed(timestamp_actual, confidence, source_type, raw, layers, tags, toxicity, nutrient_density, decay_state, pool_reaction, linked_matter):
    """
    FEED — Add new memory_matter entry to the pool.
    
    Example:
        pool.py feed --date 2024-12-15 --source journal --raw "Difficult conversation with manager" 
                     --layers work|self --tags conflict,growth --toxicity 4 --nutrient 3
    """
    try:
        # Parse date
        date_obj = datetime.strptime(timestamp_actual, '%Y-%m-%d').date()
        
        # Convert enums
        confidence_enum = TimestampConfidence(confidence)
        decay_enum = DecayState(decay_state)
        
        # Feed memory
        memory = feed_memory(
            timestamp_actual=date_obj,
            timestamp_confidence=confidence_enum,
            source_type=source_type,  # Now accepts any string
            raw=raw,
            layers=layers,
            tags=tags,
            toxicity=toxicity,
            nutrient_density=nutrient_density,
            decay_state=decay_enum,
            pool_reaction=pool_reaction,
            linked_matter=linked_matter
        )
        
        click.echo(f"✓ Memory fed to pool: {memory.id}")
        click.echo(f"  Date: {memory.timestamp_actual}")
        click.echo(f"  Source: {memory.source_type.value}")
        click.echo(f"  Toxicity: {memory.toxicity} | Nutrient: {memory.nutrient_density}")
        
    except Exception as e:
        click.echo(f"✗ Error feeding memory: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--verbose', '-v', is_flag=True, help='Show detailed analysis')
def observe(verbose):
    """
    OBSERVE — Generate pool_state snapshot.
    
    Analyzes current pool health, detects distress signals, and saves snapshot.
    """
    try:
        state = observe_pool()
        
        click.echo("=" * 60)
        click.echo(f"POOL STATE SNAPSHOT — {state.snapshot_date}")
        click.echo("=" * 60)
        click.echo(f"Health: {state.health.value.upper()}")
        click.echo(f"Matter Count: {state.matter_count}")
        click.echo(f"\nActive Synthesis:")
        click.echo(f"  {state.active_synthesis}")
        click.echo(f"\nDistress Signals:")
        click.echo(f"  {state.distress_signals}")
        click.echo(f"\nContamination:")
        click.echo(f"  {state.contamination}")
        click.echo("=" * 60)
        
        if verbose:
            click.echo("\n[Snapshot saved to data/pool_states.csv]")
        
    except Exception as e:
        click.echo(f"✗ Error observing pool: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--type', 'synthesis_type', type=click.Choice(['medicine', 'material', 'fuel', 'toxin', 'unknown']), required=True, help='Synthesis type')
@click.option('--from', 'derived_from', required=True, help='Source memory_matter IDs (comma-separated)')
@click.option('--concentration', type=click.IntRange(1, 5), required=True, help='Potency (1-5)')
@click.option('--label', required=True, help='Short name for this insight')
@click.option('--description', required=True, help='What this actually is')
@click.option('--application', required=True, help='What it\'s FOR')
def harvest(synthesis_type, derived_from, concentration, label, description, application):
    """
    HARVEST — Create synthesis_output from memory matter.
    
    Example:
        pool.py harvest --type medicine --from mm_001,mm_004 --concentration 4 
                        --label "Boundary Protocol" --description "Framework for work boundaries" 
                        --application "Prevent burnout in future roles"
    """
    try:
        # Convert enum
        type_enum = SynthesisType(synthesis_type)
        
        # Harvest synthesis
        synthesis = harvest_synthesis(
            synthesis_type=type_enum,
            derived_from=derived_from,
            concentration=concentration,
            label=label,
            description=description,
            application=application
        )
        
        click.echo(f"✓ Synthesis harvested: {synthesis.id}")
        click.echo(f"  Type: {synthesis.type.value}")
        click.echo(f"  Label: {synthesis.label}")
        click.echo(f"  Concentration: {synthesis.concentration}/5")
        click.echo(f"  Derived from: {synthesis.derived_from}")
        click.echo(f"  Application: {synthesis.application}")
        
    except Exception as e:
        click.echo(f"✗ Error harvesting synthesis: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--after', 'date_after', default=None, help='Filter by date after (YYYY-MM-DD)')
@click.option('--before', 'date_before', default=None, help='Filter by date before (YYYY-MM-DD)')
@click.option('--layer', 'layers', multiple=True, help='Filter by layer (can specify multiple)')
@click.option('--tag', 'tags', multiple=True, help='Filter by tag (can specify multiple)')
@click.option('--min-toxicity', type=click.IntRange(0, 5), default=None, help='Minimum toxicity')
@click.option('--max-toxicity', type=click.IntRange(0, 5), default=None, help='Maximum toxicity')
@click.option('--min-nutrient', type=click.IntRange(0, 5), default=None, help='Minimum nutrient density')
@click.option('--max-nutrient', type=click.IntRange(0, 5), default=None, help='Maximum nutrient density')
@click.option('--source', 'source_type', type=click.Choice(['journal', 'recall', 'artifact', 'external', 'fiction']), default=None, help='Filter by source type')
@click.option('--limit', type=int, default=None, help='Limit number of results')
def query(date_after, date_before, layers, tags, min_toxicity, max_toxicity, min_nutrient, max_nutrient, source_type, limit):
    """
    QUERY — Filter/search memory_matter.
    
    Example:
        pool.py query --layer work --after 2025-01-01 --min-toxicity 3
    """
    try:
        # Parse dates
        date_after_obj = datetime.strptime(date_after, '%Y-%m-%d').date() if date_after else None
        date_before_obj = datetime.strptime(date_before, '%Y-%m-%d').date() if date_before else None
        
        # Query
        results = query_memory(
            date_after=date_after_obj,
            date_before=date_before_obj,
            layers=list(layers) if layers else None,
            tags=list(tags) if tags else None,
            min_toxicity=min_toxicity,
            max_toxicity=max_toxicity,
            min_nutrient=min_nutrient,
            max_nutrient=max_nutrient,
            source_type=source_type  # Now accepts any string
        )
        
        if len(results) == 0:
            click.echo("No matching entries found.")
            return
        
        # Apply limit
        if limit:
            results = results.head(limit)
        
        click.echo(f"Found {len(results)} matching entries:\n")
        
        for _, row in results.iterrows():
            click.echo(f"[{row['id']}] {row['timestamp_actual']}")
            click.echo(f"  Source: {row['source_type']} | Layers: {row['layers']}")
            click.echo(f"  Toxicity: {row['toxicity']} | Nutrient: {row['nutrient_density']}")
            click.echo(f"  Tags: {row['tags']}")
            click.echo(f"  Raw: {row['raw'][:100]}{'...' if len(row['raw']) > 100 else ''}")
            click.echo()
        
    except Exception as e:
        click.echo(f"✗ Error querying memory: {e}", err=True)
        raise click.Abort()


@cli.group()
def viz():
    """Generate visualizations."""
    pass


@viz.command()
def timeline():
    """Generate timeline density visualization."""
    try:
        viz_timeline_density()
    except Exception as e:
        click.echo(f"✗ Error generating timeline: {e}", err=True)
        raise click.Abort()


@viz.command()
def heatmap():
    """Generate layer heatmap visualization."""
    try:
        viz_layer_heatmap()
    except Exception as e:
        click.echo(f"✗ Error generating heatmap: {e}", err=True)
        raise click.Abort()


@viz.command()
def scatter():
    """Generate toxicity/nutrient scatter plot."""
    try:
        viz_toxicity_nutrient_scatter()
    except Exception as e:
        click.echo(f"✗ Error generating scatter plot: {e}", err=True)
        raise click.Abort()


@viz.command()
def tags():
    """Generate tag co-occurrence network."""
    try:
        viz_tag_cooccurrence()
    except Exception as e:
        click.echo(f"✗ Error generating tag network: {e}", err=True)
        raise click.Abort()


@viz.command()
def network():
    """Generate synthesis network visualization."""
    try:
        viz_synthesis_network()
    except Exception as e:
        click.echo(f"✗ Error generating synthesis network: {e}", err=True)
        raise click.Abort()


@viz.command()
def all():
    """Generate all visualizations."""
    try:
        viz_all()
    except Exception as e:
        click.echo(f"✗ Error generating visualizations: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--target', type=click.Choice(['pool_health', 'synthesis_type', 'all']), required=True, help='Model to train')
def train(target):
    """
    TRAIN — Train predictive models.

    Example:
        pool.py train --target all
        pool.py train --target pool_health
    """
    try:
        predictor = PoolPredictor()

        if target in ['pool_health', 'all']:
            click.echo("Training pool health model...")
            result = predictor.train_pool_health()

            if result['success']:
                click.echo(f"✓ Pool health model trained")
                click.echo(f"  Samples: {result['samples']}")
                if result['accuracy']:
                    click.echo(f"  Accuracy: {result['accuracy']:.2%}")
                click.echo(f"  Model saved: {result['model_path']}")
            else:
                click.echo(f"✗ {result['error']}", err=True)
                if target == 'pool_health':
                    raise click.Abort()

        if target in ['synthesis_type', 'all']:
            click.echo("\nTraining synthesis type model...")
            result = predictor.train_synthesis_type()

            if result['success']:
                click.echo(f"✓ Synthesis type model trained")
                click.echo(f"  Samples: {result['samples']}")
                if result['accuracy']:
                    click.echo(f"  Accuracy: {result['accuracy']:.2%}")
                click.echo(f"  Model saved: {result['model_path']}")
            else:
                click.echo(f"✗ {result['error']}", err=True)
                if target == 'synthesis_type':
                    raise click.Abort()

    except Exception as e:
        click.echo(f"✗ Error training model: {e}", err=True)
        raise click.Abort()


@cli.group()
def predict():
    """Predict pool health and synthesis types."""
    pass


@predict.command()
@click.option('--days-back', type=int, default=7, help='Days of history to analyze')
def health(days_back):
    """
    Predict next week's pool health from recent memories.

    Example:
        pool.py predict health
        pool.py predict health --days-back 14
    """
    try:
        predictor = PoolPredictor()
        result = predictor.predict_health(days_back=days_back)

        if result['success']:
            click.echo("=" * 60)
            click.echo(f"POOL HEALTH PREDICTION (analyzing {days_back} days)")
            click.echo("=" * 60)
            click.echo(f"Predicted Health: {result['prediction'].upper()}")
            click.echo(f"Confidence: {result['confidence']:.1%}")
            click.echo(f"\nMemories Analyzed: {result['memory_count']}")
            click.echo(f"\nProbabilities:")
            for health, prob in sorted(result['probabilities'].items(), key=lambda x: x[1], reverse=True):
                click.echo(f"  {health}: {prob:.1%}")
            click.echo("\nFeatures:")
            for feat, val in result['features'].items():
                click.echo(f"  {feat}: {val:.2f}")
            click.echo("=" * 60)
        else:
            click.echo(f"✗ {result['error']}", err=True)
            raise click.Abort()

    except Exception as e:
        click.echo(f"✗ Error predicting health: {e}", err=True)
        raise click.Abort()


@predict.command()
@click.argument('matter_ids')
def synthesis(matter_ids):
    """
    Predict synthesis type from memory matter IDs.

    Example:
        pool.py predict synthesis mm_001,mm_004,mm_009
    """
    try:
        # Parse comma-separated IDs
        ids = [id.strip() for id in matter_ids.split(',')]

        predictor = PoolPredictor()
        result = predictor.predict_synthesis(matter_ids=ids)

        if result['success']:
            click.echo("=" * 60)
            click.echo(f"SYNTHESIS TYPE PREDICTION")
            click.echo("=" * 60)
            click.echo(f"Input Matter IDs: {', '.join(result['matter_ids'])}")
            click.echo(f"Found: {len(result['found_ids'])}/{len(result['matter_ids'])} IDs")
            click.echo(f"\nPredicted Type: {result['prediction'].upper()}")
            click.echo(f"Confidence: {result['confidence']:.1%}")
            click.echo(f"\nProbabilities:")
            for syn_type, prob in sorted(result['probabilities'].items(), key=lambda x: x[1], reverse=True):
                click.echo(f"  {syn_type}: {prob:.1%}")
            click.echo("\nFeatures:")
            for feat, val in result['features'].items():
                if isinstance(val, (int, float)):
                    click.echo(f"  {feat}: {val:.2f}")
                else:
                    click.echo(f"  {feat}: {val}")
            click.echo("=" * 60)
        else:
            click.echo(f"✗ {result['error']}", err=True)
            raise click.Abort()

    except Exception as e:
        click.echo(f"✗ Error predicting synthesis: {e}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--force', is_flag=True, help='Force rebuild even if already indexed')
@click.option('--status', is_flag=True, help='Show embedding status only')
def embed(force, status):
    """
    EMBED -- Build or rebuild the semantic search index.

    Creates vector embeddings for all memory matter entries.
    Required for semantic search functionality.

    Example:
        pool.py embed           # Build initial index
        pool.py embed --force   # Force rebuild
        pool.py embed --status  # Show sync status
    """
    try:
        from embeddings import embeddings

        if status:
            # Show status only
            sync_status = embeddings.get_sync_status()
            click.echo("=" * 60)
            click.echo("EMBEDDING INDEX STATUS")
            click.echo("=" * 60)
            click.echo(f"Initialized: {sync_status.get('initialized', False)}")
            click.echo(f"Indexed entries: {sync_status.get('indexed_count', 0)}")
            click.echo(f"CSV entries: {sync_status.get('csv_count', 0)}")
            click.echo(f"In sync: {sync_status.get('in_sync', False)}")
            if sync_status.get('error'):
                click.echo(f"Error: {sync_status['error']}")
            click.echo("=" * 60)
            return

        sync_status = embeddings.get_sync_status()

        if sync_status.get('initialized') and sync_status.get('in_sync') and not force:
            click.echo(f"Index already in sync ({sync_status['indexed_count']} entries)")
            click.echo("Use --force to rebuild anyway")
            return

        click.echo("Building semantic search index...")
        click.echo("This may take a minute for large datasets...")
        click.echo("(First run will download embedding model ~80MB)")
        click.echo()

        with click.progressbar(length=100, label='Indexing') as bar:
            last_pct = 0

            def progress(current, total):
                nonlocal last_pct
                if total > 0:
                    pct = int(current / total * 100)
                    if pct > last_pct:
                        bar.update(pct - last_pct)
                        last_pct = pct

            result = embeddings.rebuild_index(progress)
            # Fill remaining progress
            bar.update(100 - last_pct)

        if result['success']:
            click.echo(f"\n[OK] Indexed {result['indexed']} of {result['total']} memories")
            if result['errors']:
                click.echo(f"  Warnings: {len(result['errors'])} entries failed")
                for err in result['errors'][:3]:
                    click.echo(f"    - {err.get('id', 'unknown')}: {err.get('error', 'unknown error')}")
        else:
            click.echo(f"\n[FAIL] Indexing failed", err=True)
            for err in result.get('errors', [])[:5]:
                click.echo(f"  {err.get('error', 'unknown error')}", err=True)

    except ImportError as e:
        click.echo("[FAIL] Embedding dependencies not installed", err=True)
        click.echo("  Run: pip install chromadb sentence-transformers", err=True)
        raise click.Abort()
    except Exception as e:
        click.echo(f"[FAIL] Error building index: {e}", err=True)
        raise click.Abort()


if __name__ == '__main__':
    cli()

