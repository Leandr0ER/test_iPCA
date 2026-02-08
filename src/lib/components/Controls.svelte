<script>
  import { createEventDispatcher } from 'svelte';

  /** @type {string[]} */
  export let dimensions = [];
  /** @type {Record<string, number>} */
  export let weights = {}; // Importance multiplier for each dimension (0.0 to 1.0)
  
  const dispatch = createEventDispatcher();

  /**
   * Resets all sliders to their maximum contribution level (100%)
   * and triggers a global PCA recalculation.
   */
  function restoreInitial() {
    dimensions.forEach(d => weights[d] = 1.0);
    weights = weights; // Force Svelte to recognize the internal object mutation
    dispatch('update');
  }

  /**
   * Notifies the parent orchestration layer that a slider has moved,
   * triggering a real-time update of the projection and eigenspace.
   */
  function handleInput() {
    dispatch('update');
  }
</script>

<aside class="controls-panel">
  <section class="dimension-sliders">
    <h4>Dimension Sliders (E)</h4>
    <div class="sliders-grid">
      {#each dimensions as dim}
        <div class="slider-item">
          <div class="slider-track">
            <!-- 
              Using vertical sliders to allow simultaneous comparison 
              of multiple dimensions in a compact horizontal row.
            -->
            <input 
              type="range" 
              min="0" 
              max="1" 
              step="0.01" 
              style="appearance: slider-vertical; width: 8px; height: 100%;"
              bind:value={weights[dim]} 
              on:input={handleInput}
            />
          </div>
          <span class="label" title={dim}>{dim}</span>
          <span class="value">{Math.round(weights[dim] * 100)}%</span>
        </div>
      {/each}
    </div>
  </section>

  <hr />

  <section class="options-panel">
    <h4>Control Options (F)</h4>
    <div class="button-group">
      <button on:click={restoreInitial}>Restore Initial Data</button>
      <button on:click={() => dispatch('clearSelection')}>Unselect All Items</button>
    </div>

    <div class="check-group">
      <label>
        <input 
          type="checkbox" 
          on:change={(e) => dispatch('toggleTrails', (/** @type {HTMLInputElement} */ (e.currentTarget)).checked)} 
        />
        Enable Trails
      </label>
      <label>
        <input type="checkbox" checked disabled />
        No Flipping
      </label>
    </div>

    <div class="method-selector">
      <p>Methods:</p>
      <label>
        <input type="radio" name="method" value="pca" checked /> PCA CALC
      </label>
      <label title="Online SVD is reserved for large-scale streaming data">
        <input type="radio" name="method" value="svd" disabled /> OnlineSVD
      </label>
    </div>
  </section>
</aside>

<style>
  .controls-panel {
    padding: 15px;
    display: flex;
    flex-direction: column;
    gap: 15px;
    height: 100%;
    font-family: sans-serif;
    font-size: 12px;
    color: #333;
  }

  h4 {
    margin: 0 0 10px 0;
    font-size: 13px;
    border-bottom: 1px solid #ddd;
    padding-bottom: 5px;
  }

  .sliders-grid {
    display: flex;
    gap: 10px;
    overflow-x: auto;
    padding-bottom: 10px;
  }

  .slider-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    min-width: 50px;
  }

  .slider-track {
    height: 120px;
    display: flex;
    align-items: center;
  }

  .label {
    margin-top: 8px;
    font-weight: bold;
    text-align: center;
    max-width: 60px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .value {
    color: #666;
    font-size: 10px;
  }

  .button-group {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-bottom: 15px;
  }

  button {
    cursor: pointer;
    background: #f8f8f8;
    border: 1px solid #bbb;
    padding: 5px;
    border-radius: 3px;
    transition: background 0.2s;
  }

  button:hover {
    background: #eee;
  }

  .check-group, .method-selector {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-bottom: 10px;
  }

  hr {
    border: 0;
    border-top: 1px solid #ccc;
    margin: 5px 0;
  }
</style>