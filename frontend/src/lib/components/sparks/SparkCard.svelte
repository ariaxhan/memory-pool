<script lang="ts">
  import { formatRelativeDate, truncate } from '$lib/utils/format';

  let {
    spark,
    onClick
  }: {
    spark: any;
    onClick: () => void;
  } = $props();

  const statusColors: Record<string, string> = {
    raw: 'var(--text-muted)',
    challenged: 'var(--glow-amber)',
    validated: 'var(--glow-teal)',
    killed: 'var(--glow-coral)',
    building: 'var(--glow-cyan)',
    shipped: 'var(--glow-purple)'
  };

  const statusColor = $derived(statusColors[spark.status] || statusColors.raw);
</script>

<article
  class="spark-card"
  onclick={onClick}
  role="button"
  tabindex="0"
>
  <div class="card-header">
    <span class="spark-id mono">{spark.id}</span>
    <span
      class="status-badge"
      style="--status-color: {statusColor}"
    >
      {spark.status}
    </span>
    <span class="spark-date mono muted">{formatRelativeDate(spark.created_at)}</span>
  </div>

  <h3 class="spark-title">{spark.title || 'Untitled Spark'}</h3>
  <p class="spark-content">{truncate(spark.content, 150)}</p>

  <div class="card-footer">
    <div class="metadata">
      {#if spark.domain}
        <span class="domain-tag">{spark.domain}</span>
      {/if}
      {#if spark.author}
        <span class="author mono">{spark.author}</span>
      {/if}
    </div>
  </div>
</article>

<style>
  .spark-card {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .spark-card:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
    transform: translateY(-2px);
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
  }

  .spark-id {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .status-badge {
    font-size: 10px;
    padding: 3px 8px;
    background: color-mix(in srgb, var(--status-color) 15%, transparent);
    border: 1px solid color-mix(in srgb, var(--status-color) 30%, transparent);
    border-radius: var(--radius-sm);
    color: var(--status-color);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .spark-date {
    font-size: var(--text-xs);
    margin-left: auto;
  }

  .spark-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin: var(--space-2) 0;
  }

  .spark-content {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-3);
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .metadata {
    display: flex;
    gap: var(--space-2);
    align-items: center;
  }

  .domain-tag {
    font-size: 10px;
    padding: 2px 6px;
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    text-transform: capitalize;
  }

  .author {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }
</style>
