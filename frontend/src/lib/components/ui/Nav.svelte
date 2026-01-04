<script lang="ts">
  import { page } from '$app/stores';

  const navItems = [
    { path: '/', label: 'Observe', icon: '◉', description: 'Pool state' },
    { path: '/handbook', label: 'Handbook', icon: '◖', description: 'Learn the system' },
    { path: '/ingest', label: 'Ingest', icon: '◍', description: 'Raw text parsing' },
    { path: '/chat', label: 'Chat', icon: '◌', description: 'Memory companion' },
    { path: '/oracle', label: 'Oracle', icon: '◎', description: 'Deep analysis' },
    { path: '/pool-states', label: 'History', icon: '◫', description: 'Pool evolution' },
    { path: '/matter', label: 'Matter', icon: '◈', description: 'Memory matter' },
    { path: '/synthesize', label: 'Synthesize', icon: '◇', description: 'Outputs' },
    { path: '/bacteria', label: 'Bacteria', icon: '◐', description: 'Auto-synthesis' },
    { path: '/insights', label: 'Insights', icon: '◆', description: 'Analysis history' },
    { path: '/visualize', label: 'Visualize', icon: '◑', description: 'Charts' },
    { path: '/predict', label: 'Predict', icon: '◬', description: 'ML predictions' },
    { path: '/vision', label: 'Vision', icon: '▣', description: 'Image synthesis' },
    { path: '/import', label: 'Import', icon: '↓', description: 'Feed data' },
    { path: '/spotify', label: 'Sonic', icon: '♪', description: 'Listening analysis' },
    { path: '/settings', label: 'Settings', icon: '◧', description: 'Configuration' },
  ];

  let isCollapsed = $state(false);
  let isMobileOpen = $state(false);
</script>

<nav class="nav" class:collapsed={isCollapsed}>
  <!-- Logo/Title -->
  <div class="nav-header">
    <div class="logo">
      <span class="logo-icon animate-breathe">◉</span>
      {#if !isCollapsed}
        <div class="logo-text">
          <span class="logo-title">Synthesis Pool</span>
          <span class="logo-subtitle mono">v0.1</span>
        </div>
      {/if}
    </div>
  </div>

  <!-- Navigation items -->
  <div class="nav-items">
    {#each navItems as item}
      <a
        href={item.path}
        class="nav-item"
        class:active={$page.url.pathname === item.path}
        title={isCollapsed ? item.label : ''}
      >
        <span class="nav-icon">{item.icon}</span>
        {#if !isCollapsed}
          <div class="nav-text">
            <span class="nav-label">{item.label}</span>
            <span class="nav-description">{item.description}</span>
          </div>
        {/if}
      </a>
    {/each}
  </div>

  <!-- Collapse toggle -->
  <button
    class="collapse-toggle"
    onclick={() => isCollapsed = !isCollapsed}
    aria-label={isCollapsed ? 'Expand navigation' : 'Collapse navigation'}
  >
    <span class="collapse-icon">{isCollapsed ? '→' : '←'}</span>
  </button>
</nav>

<!-- Mobile hamburger -->
<button
  class="mobile-toggle"
  onclick={() => isMobileOpen = !isMobileOpen}
  aria-label="Toggle navigation"
>
  <span class="hamburger-icon">☰</span>
</button>

{#if isMobileOpen}
  <div class="mobile-overlay" onclick={() => isMobileOpen = false}></div>
{/if}

<style>
  .nav {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    width: 240px;
    background: var(--void-1);
    border-right: 1px solid var(--border-subtle);
    display: flex;
    flex-direction: column;
    z-index: 50;
    transition: width var(--duration-normal) var(--ease-water);
  }

  .nav.collapsed {
    width: 72px;
  }

  .nav-header {
    padding: var(--space-6);
    border-bottom: 1px solid var(--border-subtle);
  }

  .logo {
    display: flex;
    align-items: center;
    gap: var(--space-3);
  }

  .logo-icon {
    font-size: var(--text-2xl);
    color: var(--glow-cyan);
    text-shadow: var(--shadow-glow-sm) var(--glow-cyan);
  }

  .logo-text {
    display: flex;
    flex-direction: column;
  }

  .logo-title {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
    white-space: nowrap;
  }

  .logo-subtitle {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .nav-items {
    flex: 1;
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    overflow-y: auto;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    border-radius: var(--radius-md);
    text-decoration: none;
    color: var(--text-secondary);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .nav-item:hover {
    background: var(--surface-1);
    color: var(--text-primary);
  }

  .nav-item.active {
    background: var(--surface-2);
    color: var(--glow-cyan);
  }

  .nav-item.active .nav-icon {
    text-shadow: var(--shadow-glow-sm) var(--glow-cyan);
  }

  .nav-icon {
    font-size: var(--text-lg);
    width: 24px;
    text-align: center;
    flex-shrink: 0;
  }

  .nav-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .nav-label {
    font-size: var(--text-sm);
    font-weight: 500;
  }

  .nav-description {
    font-size: var(--text-xs);
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .collapse-toggle {
    margin: var(--space-4);
    padding: var(--space-2);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .collapse-toggle:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .collapse-icon {
    font-size: var(--text-sm);
  }

  .mobile-toggle {
    display: none;
    position: fixed;
    top: var(--space-4);
    left: var(--space-4);
    z-index: 60;
    padding: var(--space-2) var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    cursor: pointer;
  }

  .hamburger-icon {
    font-size: var(--text-lg);
  }

  .mobile-overlay {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.6);
    z-index: 40;
  }

  @media (max-width: 1024px) {
    .nav {
      transform: translateX(-100%);
    }

    .mobile-toggle {
      display: block;
    }

    .mobile-overlay {
      display: block;
    }
  }
</style>
