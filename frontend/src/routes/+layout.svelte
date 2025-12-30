<script lang="ts">
  import '../app.css';
  import Nav from '$lib/components/ui/Nav.svelte';

  let { children } = $props();
</script>

<svelte:head>
  <title>Synthesis Pool</title>
  <meta name="description" content="Personal data archaeology system" />
</svelte:head>

<div class="app">
  <!-- Breathing background -->
  <div class="background-breathing"></div>

  <!-- Navigation -->
  <Nav />

  <!-- Main content area -->
  <main class="main-content">
    {@render children()}
  </main>
</div>

<style>
  .app {
    display: flex;
    min-height: 100vh;
  }

  .main-content {
    flex: 1;
    margin-left: 240px;
    padding: var(--space-8);
    position: relative;
    z-index: 1;
  }

  @media (max-width: 1024px) {
    .main-content {
      margin-left: 0;
      padding: var(--space-4);
      padding-top: calc(var(--space-16) + var(--space-4));
    }
  }
</style>
