"""
Visualization generators for the synthesis pool.
Outputs to /visualizations/ directory.
"""
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
from collections import Counter
from datetime import datetime
import networkx as nx

from operations import MEMORY_MATTER_CSV, SYNTHESIS_OUTPUTS_CSV, ensure_data_files


VIZ_DIR = Path("visualizations")


def ensure_viz_dir():
    """Create visualizations directory if it doesn't exist."""
    VIZ_DIR.mkdir(exist_ok=True)


def viz_timeline_density():
    """
    Timeline density — Events over time (histogram).
    Shows distribution of memory_matter entries across time.
    """
    ensure_data_files()
    ensure_viz_dir()
    
    df = pd.read_csv(MEMORY_MATTER_CSV)
    
    if len(df) == 0:
        print("No data to visualize")
        return
    
    df['timestamp_actual'] = pd.to_datetime(df['timestamp_actual'])
    
    # Create histogram
    fig = px.histogram(
        df,
        x='timestamp_actual',
        nbins=52,  # Weekly bins for a year
        title='Memory Matter Timeline Density',
        labels={'timestamp_actual': 'Date', 'count': 'Number of Entries'},
        color_discrete_sequence=['#6366f1']
    )
    
    fig.update_layout(
        template='plotly_white',
        hovermode='x unified',
        showlegend=False
    )
    
    output_path = VIZ_DIR / "timeline_density.html"
    fig.write_html(str(output_path))
    print(f"✓ Timeline density saved to {output_path}")
    
    return fig


def viz_layer_heatmap():
    """
    Layer heatmap — Layers × months matrix.
    Shows which life layers were active in which months.
    """
    ensure_data_files()
    ensure_viz_dir()
    
    df = pd.read_csv(MEMORY_MATTER_CSV)
    
    if len(df) == 0:
        print("No data to visualize")
        return
    
    df['timestamp_actual'] = pd.to_datetime(df['timestamp_actual'])
    df['month'] = df['timestamp_actual'].dt.to_period('M').astype(str)
    
    # Explode layers (pipe-separated)
    layer_data = []
    for _, row in df.iterrows():
        layers = str(row['layers']).split('|')
        for layer in layers:
            layer_data.append({
                'month': row['month'],
                'layer': layer.strip()
            })
    
    layer_df = pd.DataFrame(layer_data)
    
    # Create pivot table
    heatmap_data = layer_df.groupby(['month', 'layer']).size().reset_index(name='count')
    pivot = heatmap_data.pivot(index='layer', columns='month', values='count').fillna(0)
    
    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale='Viridis',
        hoverongaps=False,
        hovertemplate='Month: %{x}<br>Layer: %{y}<br>Count: %{z}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Layer Activity Heatmap',
        xaxis_title='Month',
        yaxis_title='Layer',
        template='plotly_white'
    )
    
    output_path = VIZ_DIR / "layer_heatmap.html"
    fig.write_html(str(output_path))
    print(f"✓ Layer heatmap saved to {output_path}")
    
    return fig


def viz_toxicity_nutrient_scatter():
    """
    Toxicity/nutrient scatter — Each memory_matter as a point.
    Shows relationship between toxicity and nutrient density.
    """
    ensure_data_files()
    ensure_viz_dir()
    
    df = pd.read_csv(MEMORY_MATTER_CSV)
    
    if len(df) == 0:
        print("No data to visualize")
        return
    
    df['timestamp_actual'] = pd.to_datetime(df['timestamp_actual'])
    
    # Create scatter plot
    fig = px.scatter(
        df,
        x='toxicity',
        y='nutrient_density',
        color='source_type',
        size='toxicity',
        hover_data=['id', 'timestamp_actual', 'layers'],
        title='Toxicity vs Nutrient Density',
        labels={
            'toxicity': 'Toxicity (0-5)',
            'nutrient_density': 'Nutrient Density (0-5)',
            'source_type': 'Source Type'
        },
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    
    fig.update_layout(
        template='plotly_white',
        hovermode='closest'
    )
    
    # Add quadrant lines
    fig.add_hline(y=2.5, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=2.5, line_dash="dash", line_color="gray", opacity=0.5)
    
    output_path = VIZ_DIR / "toxicity_nutrient_scatter.html"
    fig.write_html(str(output_path))
    print(f"✓ Toxicity/nutrient scatter saved to {output_path}")
    
    return fig


def viz_tag_cooccurrence():
    """
    Tag co-occurrence — Network visualization.
    Shows which tags appear together in memory_matter entries.
    """
    ensure_data_files()
    ensure_viz_dir()
    
    df = pd.read_csv(MEMORY_MATTER_CSV)
    
    if len(df) == 0:
        print("No data to visualize")
        return
    
    # Build co-occurrence matrix
    tag_pairs = []
    for tags_str in df['tags'].dropna():
        tags = [t.strip() for t in str(tags_str).split(',')]
        # Create pairs
        for i, tag1 in enumerate(tags):
            for tag2 in tags[i+1:]:
                tag_pairs.append((tag1, tag2))
    
    if not tag_pairs:
        print("No tag co-occurrences found")
        return
    
    pair_counts = Counter(tag_pairs)
    
    # Get all unique tags
    all_tags = set()
    for pair in tag_pairs:
        all_tags.update(pair)
    
    # Create network graph
    G = nx.Graph()
    
    # Add nodes
    for tag in all_tags:
        G.add_node(tag)
    
    # Add edges with weights
    for (tag1, tag2), count in pair_counts.items():
        G.add_edge(tag1, tag2, weight=count)
    
    # Layout
    pos = nx.spring_layout(G, k=0.5, iterations=50)
    
    # Create edge traces
    edge_traces = []
    for edge in G.edges(data=True):
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        weight = edge[2]['weight']
        
        edge_trace = go.Scatter(
            x=[x0, x1, None],
            y=[y0, y1, None],
            mode='lines',
            line=dict(width=weight, color='#888'),
            hoverinfo='none',
            showlegend=False
        )
        edge_traces.append(edge_trace)
    
    # Create node trace
    node_x = []
    node_y = []
    node_text = []
    node_size = []
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        # Size based on degree
        node_size.append(G.degree(node) * 10 + 20)
    
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=node_text,
        textposition='top center',
        marker=dict(
            size=node_size,
            color='#6366f1',
            line=dict(width=2, color='white')
        ),
        hoverinfo='text',
        showlegend=False
    )
    
    # Create figure
    fig = go.Figure(data=edge_traces + [node_trace])
    
    fig.update_layout(
        title='Tag Co-occurrence Network',
        showlegend=False,
        hovermode='closest',
        template='plotly_white',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    output_path = VIZ_DIR / "tag_cooccurrence.html"
    fig.write_html(str(output_path))
    print(f"✓ Tag co-occurrence network saved to {output_path}")
    
    return fig


def viz_synthesis_network():
    """
    Synthesis network — Graph of memory_matter → synthesis_output connections.
    Shows how raw memories are transformed into insights.
    """
    ensure_data_files()
    ensure_viz_dir()
    
    df_matter = pd.read_csv(MEMORY_MATTER_CSV)
    df_synthesis = pd.read_csv(SYNTHESIS_OUTPUTS_CSV)
    
    if len(df_synthesis) == 0:
        print("No synthesis outputs to visualize")
        return
    
    # Create network graph
    G = nx.DiGraph()
    
    # Add memory matter nodes
    for _, row in df_matter.iterrows():
        G.add_node(
            row['id'],
            node_type='matter',
            label=row['id'],
            toxicity=row['toxicity'],
            nutrient=row['nutrient_density']
        )
    
    # Add synthesis output nodes and edges
    for _, row in df_synthesis.iterrows():
        G.add_node(
            row['id'],
            node_type='synthesis',
            label=row['label'],
            type=row['type']
        )
        
        # Add edges from source matter
        source_ids = [s.strip() for s in str(row['derived_from']).split(',')]
        for source_id in source_ids:
            if source_id in G.nodes():
                G.add_edge(source_id, row['id'])
    
    if len(G.nodes()) == 0:
        print("No nodes to visualize")
        return
    
    # Layout
    pos = nx.spring_layout(G, k=1, iterations=50)
    
    # Create edge trace
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode='lines',
        line=dict(width=1, color='#888'),
        hoverinfo='none',
        showlegend=False
    )
    
    # Create node traces (separate for matter and synthesis)
    matter_x = []
    matter_y = []
    matter_text = []
    matter_color = []
    
    synthesis_x = []
    synthesis_y = []
    synthesis_text = []
    
    for node, data in G.nodes(data=True):
        x, y = pos[node]
        
        if data['node_type'] == 'matter':
            matter_x.append(x)
            matter_y.append(y)
            matter_text.append(data['label'])
            matter_color.append(data['toxicity'])
        else:
            synthesis_x.append(x)
            synthesis_y.append(y)
            synthesis_text.append(data['label'])
    
    matter_trace = go.Scatter(
        x=matter_x,
        y=matter_y,
        mode='markers',
        name='Memory Matter',
        marker=dict(
            size=15,
            color=matter_color,
            colorscale='Reds',
            showscale=True,
            colorbar=dict(title='Toxicity'),
            line=dict(width=1, color='white')
        ),
        text=matter_text,
        hoverinfo='text'
    )
    
    synthesis_trace = go.Scatter(
        x=synthesis_x,
        y=synthesis_y,
        mode='markers+text',
        name='Synthesis Output',
        marker=dict(
            size=25,
            color='#10b981',
            symbol='diamond',
            line=dict(width=2, color='white')
        ),
        text=synthesis_text,
        textposition='top center',
        hoverinfo='text'
    )
    
    # Create figure
    fig = go.Figure(data=[edge_trace, matter_trace, synthesis_trace])
    
    fig.update_layout(
        title='Synthesis Network: Memory Matter → Insights',
        showlegend=True,
        hovermode='closest',
        template='plotly_white',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    output_path = VIZ_DIR / "synthesis_network.html"
    fig.write_html(str(output_path))
    print(f"✓ Synthesis network saved to {output_path}")
    
    return fig


def viz_all():
    """Generate all visualizations."""
    print("Generating all visualizations...")
    viz_timeline_density()
    viz_layer_heatmap()
    viz_toxicity_nutrient_scatter()
    viz_tag_cooccurrence()
    viz_synthesis_network()
    print("\n✓ All visualizations generated!")

