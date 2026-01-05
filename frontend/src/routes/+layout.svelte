<script lang="ts">
  import '../app.css';
  import { onMount } from 'svelte';
  import Nav from '$lib/components/ui/Nav.svelte';
  import { ViewSwitcher, WaterView, ScrollView, DepthView } from '$lib/components/views';
  import EasterEggs from '$lib/components/easter/EasterEggs.svelte';
  import { views } from '$lib/state/views.svelte';

  let { children } = $props();

  // Dynamic title based on view
  let title = $derived(`Synthesis Pool - ${views.info.name}`);

  onMount(() => {
    // Console welcome art
    console.log('%c' + `
    ███████╗██╗   ██╗███╗   ██╗████████╗██╗  ██╗███████╗███████╗██╗███████╗
    ██╔════╝╚██╗ ██╔╝████╗  ██║╚══██╔══╝██║  ██║██╔════╝██╔════╝██║██╔════╝
    ███████╗ ╚████╔╝ ██╔██╗ ██║   ██║   ███████║█████╗  ███████╗██║███████╗
    ╚════██║  ╚██╔╝  ██║╚██╗██║   ██║   ██╔══██║██╔══╝  ╚════██║██║╚════██║
    ███████║   ██║   ██║ ╚████║   ██║   ██║  ██║███████╗███████║██║███████║
    ╚══════╝   ╚═╝   ╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝╚══════╝
                            ██████╗  ██████╗  ██████╗ ██╗
                            ██╔══██╗██╔═══██╗██╔═══██╗██║
                            ██████╔╝██║   ██║██║   ██║██║
                            ██╔═══╝ ██║   ██║██║   ██║██║
                            ██║     ╚██████╔╝╚██████╔╝███████╗
                            ╚═╝      ╚═════╝  ╚═════╝ ╚══════╝
    `, 'color: #5ccfe6; font-family: monospace;');

    console.log('%cPersonal data archaeology system', 'color: #a09a8c; font-style: italic;');
    console.log('%c---', 'color: #454240;');
    console.log('%cTip: There are secrets hidden in the depths. Keep exploring.', 'color: #454240;');
  });
</script>

<svelte:head>
  <title>{title}</title>
  <meta name="description" content="Personal data archaeology system" />
</svelte:head>

<div class="app" data-view={views.current}>
  <!-- Breathing background (only for atlas) -->
  {#if views.current === 'atlas'}
    <div class="background-breathing"></div>
  {/if}

  <!-- Navigation (only for atlas view) -->
  {#if views.current === 'atlas'}
    <Nav />
  {/if}

  <!-- Main content area -->
  {#if views.current === 'atlas'}
    <main class="main-content">
      {@render children()}
    </main>
  {:else if views.current === 'water'}
    <div class="fullscreen-view">
      <WaterView />
    </div>
  {:else if views.current === 'scroll'}
    <div class="fullscreen-view">
      <ScrollView />
    </div>
  {:else if views.current === 'depth'}
    <div class="fullscreen-view">
      <DepthView />
    </div>
  {/if}

  <!-- View switcher (always visible) -->
  <ViewSwitcher />

  <!-- Easter eggs (always active) -->
  <EasterEggs />
</div>

<style>
  .app {
    display: flex;
    min-height: 100vh;
    position: relative;
  }

  .main-content {
    flex: 1;
    margin-left: 240px;
    padding: var(--space-8);
    position: relative;
    z-index: 1;
  }

  .fullscreen-view {
    position: fixed;
    inset: 0;
    z-index: 10;
  }

  @media (max-width: 1024px) {
    .main-content {
      margin-left: 0;
      padding: var(--space-4);
      padding-top: calc(var(--space-16) + var(--space-4));
    }
  }
</style>
