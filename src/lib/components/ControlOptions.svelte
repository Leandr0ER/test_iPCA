<script>
  import { createEventDispatcher } from 'svelte';

  /** @type {string[]} */
  export let dimensions = [];
  /** @type {Record<string, number>} */
  export let weights = {}; 
  
  const dispatch = createEventDispatcher();

  // Reset all sliders to 100% and notify the parent layer
  function restoreInitial() {
    dimensions.forEach(d => weights[d] = 1.0);
    weights = weights; 
    dispatch('update');
  }
</script>

<section class="options-container">
  <h4>Control Options (F)</h4>
  <div class="button-group">
    <!-- Utility buttons for state management -->
    <button on:click={restoreInitial}>Restore Initial Data</button>
    <button on:click={() => dispatch('clearSelection')}>Unselect All Items</button>
  </div>

  <div class="check-group">
    <label>
      <!-- Toggle for the historical path visualization in Projection View -->
      <input type="checkbox" on:change={(e) => dispatch('toggleTrails', e.currentTarget.checked)} />
      Enable Trails
    </label>
    <label>
      <!-- Visual stability toggle (stub for future logic) -->
      <input type="checkbox" checked disabled />
      No Flipping
    </label>
  </div>

  <div class="method-selector">
    <p>Methods:</p>
    <label>
      <input type="radio" name="method" value="pca" checked /> PCA CALC
    </label>
    <label title="Online SVD is for massive streaming data (not active in this prototype)">
      <input type="radio" name="method" value="svd" disabled /> OnlineSVD
    </label>
  </div>
</section>

<style>
  .options-container {
    padding: 10px;
    height: 100%;
    display: flex;
    flex-direction: column;
    gap: 10px;
    font-size: 12px;
    color: #333;
  }

  h4 {
    margin: 0 0 5px 0;
    font-size: 13px;
    border-bottom: 1px solid #ddd;
    padding-bottom: 5px;
  }

  .button-group {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  button {
    cursor: pointer;
    background: #f8f8f8;
    border: 1px solid #bbb;
    padding: 4px;
    border-radius: 3px;
    font-size: 11px;
    transition: background 0.2s;
  }

  button:hover {
    background: #eee;
  }

  .check-group, .method-selector {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  p { margin: 5px 0 2px 0; font-weight: bold; }
</style>