<script>
  import { createEventDispatcher } from 'svelte';

  /** @type {string[]} */
  export let dimensions = [];
  /** @type {Record<string, number>} */
  export let weights = {}; // Importance factor from 0.0 to 1.0
  
  const dispatch = createEventDispatcher();

  // Notify the parent orchestration layer to trigger a new PCA calculation
  function handleInput() {
    dispatch('update');
  }
</script>

<section class="sliders-container">
  <h4>Dimension Sliders (E)</h4>
  <div class="sliders-list">
    {#each dimensions as dim}
      <div class="slider-row">
        <!-- Label displays the dimension name, with ellipsis if too long -->
        <span class="label" title={dim}>{dim}</span>
        <input 
          type="range" 
          min="0" 
          max="1" 
          step="0.01" 
          class="h-slider"
          bind:value={weights[dim]} 
          on:input={handleInput}
        />
        <!-- Real-time percentage feedback for the weight -->
        <span class="value">{Math.round(weights[dim] * 100)}%</span>
      </div>
    {/each}
  </div>
</section>

<style>
  .sliders-container {
    padding: 10px;
    height: 100%;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  h4 {
    margin: 0 0 10px 0;
    font-size: 13px;
    border-bottom: 1px solid #ddd;
    padding-bottom: 5px;
    color: #333;
  }

  .sliders-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    overflow-y: auto;
    flex-grow: 1;
    padding-right: 5px;
  }

  .slider-row {
    display: flex;
    align-items: center;
    gap: 8px;
    width: 100%;
  }

  .label {
    font-weight: bold;
    font-size: 11px;
    color: #444;
    width: 80px;
    min-width: 80px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .h-slider {
    flex-grow: 1;
    cursor: pointer;
    height: 14px;
  }

  .value {
    color: #666;
    font-size: 11px;
    min-width: 35px;
    text-align: right;
  }

  /* Custom scrollbar styling for a cleaner look */
  .sliders-list::-webkit-scrollbar {
    width: 4px;
  }
  .sliders-list::-webkit-scrollbar-track {
    background: #f1f1f1;
  }
  .sliders-list::-webkit-scrollbar-thumb {
    background: #ccc;
    border-radius: 2px;
  }
</style>