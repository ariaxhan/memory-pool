#!/usr/bin/env python3
"""
Generate historical pool state snapshots to create temporal diversity.

This script helps solve the ML limitation where all pool states are from the same date.
It creates snapshots showing what the pool looked like at different points in time.

Usage:
    python generate_historical_states.py --start 2024-01-01 --end 2025-12-31 --frequency monthly
    python generate_historical_states.py --start 2024-01-01 --end 2025-12-31 --frequency weekly
"""
import click
import pandas as pd
from datetime import datetime, timedelta, date
from pathlib import Path
from collections import Counter

from models import PoolHealth, PoolState

DATA_DIR = Path(__file__).parent / "data"
MEMORY_MATTER_CSV = DATA_DIR / "memory_matter.csv"
POOL_STATES_CSV = DATA_DIR / "pool_states.csv"


def analyze_pool_at_date(target_date: date, df: pd.DataFrame) -> PoolState:
    """
    Analyze what the pool looked like at a specific date in the past.
    Only considers memories that occurred (timestamp_actual) before or on target_date.
    """
    # Filter to memories that occurred before or on target_date
    df_filtered = df[df['timestamp_actual'] <= pd.Timestamp(target_date)]
    
    if len(df_filtered) == 0:
        return PoolState(
            snapshot_date=target_date,
            health=PoolHealth.DISSOCIATED,
            matter_count=0,
            active_synthesis="None - pool was empty",
            distress_signals="No data in pool at this date",
            contamination="None"
        )
    
    matter_count = len(df_filtered)
    
    # Analyze toxicity/nutrient distributions
    avg_toxicity = df_filtered['toxicity'].mean()
    avg_nutrient = df_filtered['nutrient_density'].mean()
    
    # Detect health state (thresholds calibrated to actual data distribution)
    # Data ranges: toxicity 0-5 (median=2.0), nutrient 0-5 (median=4.0)
    if avg_toxicity > 2.5:
        health = PoolHealth.TRAUMATIZED  # High stress/pain
    elif avg_toxicity >= 1.8 or (avg_nutrient <= 4.0 and avg_toxicity >= 1.5):
        health = PoolHealth.STRESSED  # Moderate difficulty or mixed state
    elif avg_nutrient > 4.0 and avg_toxicity < 1.8:
        health = PoolHealth.THRIVING  # High insight, low pain
    else:
        health = PoolHealth.STRESSED  # Default cautious state
    
    # Detect distress signals
    distress_signals = []
    
    # Check for timeline gaps
    df_sorted = df_filtered.sort_values('timestamp_actual')
    dates = df_sorted['timestamp_actual'].dt.date.tolist()
    if len(dates) > 1:
        gaps = []
        for i in range(1, len(dates)):
            delta = (dates[i] - dates[i-1]).days
            if delta > 30:  # More than a month gap
                gaps.append(f"{dates[i-1]} to {dates[i]} ({delta} days)")
        if gaps:
            distress_signals.append(f"Timeline gaps: {'; '.join(gaps[:3])}")
    
    # Check for layer imbalances
    all_layers = []
    for layers_str in df_filtered['layers'].dropna():
        all_layers.extend(layers_str.split('|'))
    layer_counts = Counter(all_layers)
    if layer_counts:
        max_layer = max(layer_counts.values())
        min_layer = min(layer_counts.values())
        if max_layer > min_layer * 3:
            distress_signals.append(f"Layer imbalance: {dict(layer_counts)}")
    
    # Check for high toxicity concentration
    high_tox_count = len(df_filtered[df_filtered['toxicity'] >= 4])
    if high_tox_count > matter_count * 0.3:
        distress_signals.append(f"High toxicity: {high_tox_count}/{matter_count} entries >= 4")
    
    # Active synthesis (recent high-nutrient entries relative to target_date)
    week_before = target_date - timedelta(days=7)
    recent = df_filtered[df_filtered['timestamp_actual'] >= pd.Timestamp(week_before)]
    if len(recent) > 0:
        high_nutrient = recent[recent['nutrient_density'] >= 4]
        if len(high_nutrient) > 0:
            active_synthesis = f"Processing {len(high_nutrient)} high-nutrient entries from past week"
        else:
            active_synthesis = f"Integrating {len(recent)} recent entries"
    else:
        active_synthesis = "No recent activity"
    
    # Contamination detection
    contamination = []
    if avg_toxicity > 3.5:
        contamination.append(f"High average toxicity: {avg_toxicity:.2f}")
    if avg_nutrient < 2:
        contamination.append(f"Low nutrient density: {avg_nutrient:.2f}")
    
    return PoolState(
        snapshot_date=target_date,
        health=health,
        matter_count=matter_count,
        active_synthesis=active_synthesis,
        distress_signals='; '.join(distress_signals) if distress_signals else "None detected",
        contamination='; '.join(contamination) if contamination else "None detected"
    )


def generate_date_range(start_date: date, end_date: date, frequency: str):
    """Generate dates between start and end based on frequency."""
    dates = []
    current = start_date
    
    if frequency == 'daily':
        delta = timedelta(days=1)
    elif frequency == 'weekly':
        delta = timedelta(weeks=1)
    elif frequency == 'monthly':
        # Approximate monthly as 30 days
        delta = timedelta(days=30)
    else:
        raise ValueError(f"Invalid frequency: {frequency}")
    
    while current <= end_date:
        dates.append(current)
        current += delta
    
    return dates


@click.command()
@click.option('--start', 'start_date_str', required=True, help='Start date (YYYY-MM-DD)')
@click.option('--end', 'end_date_str', required=True, help='End date (YYYY-MM-DD)')
@click.option('--frequency', type=click.Choice(['daily', 'weekly', 'monthly']), default='monthly', help='Snapshot frequency')
@click.option('--dry-run', is_flag=True, help='Preview without saving')
@click.option('--clear-existing', is_flag=True, help='Clear existing pool states before generating')
def generate_historical_states(start_date_str, end_date_str, frequency, dry_run, clear_existing):
    """
    Generate historical pool state snapshots to create temporal diversity.

    This analyzes what the pool looked like at different points in time based on
    when memories actually occurred (timestamp_actual), showing pool evolution
    across your life timeline.

    Examples:
        # Generate monthly snapshots for 2024
        python generate_historical_states.py --start 2024-01-01 --end 2024-12-31 --frequency monthly
        
        # Generate weekly snapshots for last 6 months
        python generate_historical_states.py --start 2024-07-01 --end 2024-12-31 --frequency weekly
        
        # Preview without saving
        python generate_historical_states.py --start 2024-01-01 --end 2024-12-31 --frequency monthly --dry-run
    """
    # Parse dates
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    
    click.echo(f"Generating historical pool states from {start_date} to {end_date} ({frequency})")
    
    # Load memory matter
    if not MEMORY_MATTER_CSV.exists():
        click.echo("Error: memory_matter.csv not found. Feed some memories first.", err=True)
        return
    
    df = pd.read_csv(MEMORY_MATTER_CSV)
    df['timestamp_actual'] = pd.to_datetime(df['timestamp_actual'])
    df['source_date'] = pd.to_datetime(df['source_date'])
    
    if len(df) == 0:
        click.echo("Error: No memories in pool. Feed some memories first.", err=True)
        return
    
    click.echo(f"Loaded {len(df)} memories from pool")
    
    # Generate date range
    dates = generate_date_range(start_date, end_date, frequency)
    click.echo(f"Will generate {len(dates)} snapshots")
    
    if dry_run:
        click.echo("\n[DRY RUN - Not saving to CSV]\n")
    
    # Generate snapshots
    new_states = []
    for target_date in dates:
        state = analyze_pool_at_date(target_date, df)
        new_states.append(state)
        
        if dry_run or len(new_states) <= 5:  # Show first 5 or all if dry run
            click.echo(f"\n{target_date}: {state.health.value} | {state.matter_count} memories")
            if state.distress_signals != "None detected":
                click.echo(f"  Distress: {state.distress_signals[:100]}...")
    
    if not dry_run:
        # Load existing states
        if POOL_STATES_CSV.exists():
            existing_df = pd.read_csv(POOL_STATES_CSV)
            if clear_existing:
                click.echo(f"\nClearing {len(existing_df)} existing pool states")
                existing_df = pd.DataFrame()
        else:
            existing_df = pd.DataFrame()
        
        # Convert new states to DataFrame
        new_df = pd.DataFrame([state.to_dict() for state in new_states])
        
        # Combine and deduplicate by snapshot_date (keep newest)
        if not existing_df.empty:
            combined = pd.concat([existing_df, new_df], ignore_index=True)
            combined = combined.drop_duplicates(subset=['snapshot_date'], keep='last')
        else:
            combined = new_df
        
        # Sort by date
        combined = combined.sort_values('snapshot_date')
        
        # Save
        combined.to_csv(POOL_STATES_CSV, index=False)
        click.echo(f"\n✓ Saved {len(new_states)} new pool states to {POOL_STATES_CSV}")
        click.echo(f"  Total pool states: {len(combined)}")
    else:
        click.echo(f"\n[DRY RUN] Would have saved {len(new_states)} pool states")
        click.echo("Run without --dry-run to save to CSV")


if __name__ == '__main__':
    generate_historical_states()

