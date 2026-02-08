<script>
  import { onMount, tick } from 'svelte';
  import { browser } from '$app/environment';
  import { base } from '$app/paths';
  import { PCA } from 'ml-pca';
  
  // View components for the coordinated layout
  import ProjectionView from '$lib/components/ProjectionView.svelte';
  import EigenvectorView from '$lib/components/EigenvectorView.svelte';
  import DataView from '$lib/components/DataView.svelte';
  import CorrelationView from '$lib/components/CorrelationView.svelte';
  import DimensionSliders from '$lib/components/DimensionSliders.svelte';
  import ControlOptions from '$lib/components/ControlOptions.svelte';

  // Global state management for the dashboard
  /** @type {any[]} */
  let rawData = [];           // Unmodified source data
  /** @type {any[]} */
  let processedData = [];     // Data enriched with PC1/PC2 coordinates for drawing
  /** @type {string[]} */
  let dimensions = [];        // List of numerical columns currently being analyzed
  /** @type {Record<string, number>} */
  let weights = {};           // Slider values (0.0 to 1.0) that scale each dimension
  let selectedIndices = new Set(); // Global selection for Brushing & Linking
  let currentDataset = 'iris'; // Currently active JSON source
  let showTrails = false;     // Toggle for the history paths in Projection View
  /** @type {Record<number, {pc1: number, pc2: number}[]>} */
  let trails = {};            // Buffer to store coordinate history

  /** @type {{ projection: number[][], eigenvectors: number[][], eigenvalues: number[], explainedVariance: number[] }} */
  let pcaResults = { projection: [], eigenvectors: [], eigenvalues: [], explainedVariance: [] };

  /**
   * Fetch data and prepare it for analysis.
   * We filter out non-numerical metadata like IDs or labels.
   * @param {string} name
   */
  async function loadDataset(name) {
    if (!browser || !name) return;
    try {
      const res = await fetch(`${base}/data/${name}.json`);
      const data = await res.json();
      
      // Auto-detect numerical columns. We skip common label names.
      const newDimensions = Object.keys(data[0]).filter(k => 
        !['species', 'class', 'sequenceName', 'id'].includes(k)
      );
      
      dimensions = newDimensions;
      rawData = data;
      
      // Reset analysis parameters for the new data structure
      /** @type {Record<string, number>} */
      const newWeights = {};
      dimensions.forEach(d => newWeights[d] = 1.0);
      weights = newWeights;
      
      selectedIndices = new Set();
      trails = {}; 
      
      // We need to wait for Svelte to propagate the dimension changes to child components
      await tick(); 
      runPCA();
    } catch (e) {
      console.error("Failed to load dataset:", e);
    }
  }

  // Reactive trigger: Load data whenever the dropdown selection changes
  $: if (browser && currentDataset) {
    loadDataset(currentDataset);
  }

  /**
   * The core mathematical engine.
   * We perform manual standardization (Z-score) before applying weights.
   * This prevents the PCA library from neutralizing our slider adjustments.
   */
  function runPCA() {
    if (!rawData.length || !dimensions.length) return;
    
    // Convert source objects to a raw numerical matrix
    const matrixData = rawData.map(row => dimensions.map(d => row[d]));
    
    const numRows = matrixData.length;
    const numCols = dimensions.length;
    /** @type {number[][]} */
    const weightedMatrix = [];

    // Manual Normalization + Weighting logic
    for (let j = 0; j < numCols; j++) {
      const colValues = matrixData.map(row => row[j]);
      const mean = colValues.reduce((a, b) => a + b, 0) / numRows;
      const std = Math.sqrt(colValues.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / numRows) || 1;
      const weight = weights[dimensions[j]] || 0;

      for (let i = 0; i < numRows; i++) {
        if (!weightedMatrix[i]) weightedMatrix[i] = [];
        // Standardize (Z-score) and then apply the user's importance weight
        weightedMatrix[i][j] = ((matrixData[i][j] - mean) / std) * weight;
      }
    }
    
    try {
      // Calculate PCA without internal scaling since we did it manually
      const pca = new PCA(weightedMatrix, { center: false, scale: false });
      const projection = pca.predict(weightedMatrix).to2DArray();

      pcaResults = {
        projection: projection,
        eigenvectors: pca.getEigenvectors().to2DArray(),
        eigenvalues: pca.getEigenvalues(),
        explainedVariance: pca.getExplainedVariance() 
      };

      // Map PC results back to our data items for reactive views
      processedData = rawData.map((d, i) => ({
        ...d,
        pc1: projection[i][0],
        pc2: projection[i][1],
        id: i
      }));

      // If trails are active, record the new position for selected points
      if (showTrails && selectedIndices.size > 0) {
        projection.forEach((coords, i) => {
          if (selectedIndices.has(i)) {
            if (!trails[i]) trails[i] = [];
            trails[i].push({ pc1: coords[0], pc2: coords[1] });
          }
        });
        trails = trails;
      } else if (!showTrails) {
        trails = {};
      }

    } catch (err) {
      console.error("PCA Calculation failed:", err);
    }
  }

  onMount(() => {
    // Initial bootstrap is handled by the reactive block above
  });
</script>

<svelte:head>
  <title>iPCA Dashboard - Interactive Visual Analytics</title>
</svelte:head>

<div class="dashboard-root">
  <header class="top-bar">
    <h1>iPCA: An Interactive System for PCA-based Visual Analytics</h1>
    <div class="dataset-selector">
      <label for="ds">Dataset:</label>
      <select id="ds" bind:value={currentDataset}>
        <option value="iris">Iris (150 items x 4D)</option>
        <option value="ecoli">E. coli (336 items x 7D)</option>
        <option value="wine">Wine (179 items x 13D)</option>
      </select>
    </div>
  </header>

  <main class="grid-container">
    <!-- Left Column: Mathematical structure (Ranking of importance) -->
    <section class="cell view-b">
      <EigenvectorView {pcaResults} data={processedData} bind:selectedIndices />
    </section>

    <!-- Center Column: Core Visualizations (Projected clusters and Parallel Coordinates) -->
    <section class="cell view-a">
      <ProjectionView data={processedData} bind:selectedIndices {trails} />
    </section>
    <section class="cell view-c">
      <DataView data={processedData} {dimensions} bind:selectedIndices />
    </section>

    <!-- Right Column: Interactive parameters and local relationships -->
    <section class="cell view-e">
      <DimensionSliders {dimensions} bind:weights on:update={runPCA} />
    </section>
    <section class="cell view-d">
      <CorrelationView data={processedData} {dimensions} bind:selectedIndices />
    </section>
    <section class="cell view-f">
      <ControlOptions 
        {dimensions} 
        bind:weights 
        on:update={runPCA} 
        on:clearSelection={() => { selectedIndices = new Set(); trails = {}; }}
        on:toggleTrails={(e) => { showTrails = e.detail; if (!showTrails) trails = {}; }}
      />
    </section>
  </main>
</div>

<style>
  :global(body) {
    margin: 0;
    padding: 0;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    overflow: hidden;
  }

  /* Full-viewport dashboard container */
  .dashboard-root {
    height: 100vh;
    display: flex;
    flex-direction: column;
    background-color: #2b2b2b;
    box-sizing: border-box;
  }

  .top-bar {
    background: #333;
    color: white;
    padding: 10px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 50px;
    border-bottom: 1px solid #444;
    box-sizing: border-box;
  }

  .top-bar h1 {
    font-size: 1.1rem;
    margin: 0;
  }

  /* 3-column grid layout inspired by the original iPCA research paper */
  .grid-container {
    display: grid;
    /* Math (Left) | Analysis (Center) | Params (Right) */
    grid-template-columns: 0.7fr 1.4fr 320px;
    grid-template-rows: 1fr auto 1fr;
    grid-template-areas: 
      "eigenvector projection sliders"
      "eigenvector projection options"
      "eigenvector dataview    correlation";
    gap: 10px;
    padding: 10px;
    flex-grow: 1;
    overflow: hidden;
    height: calc(100vh - 50px);
    box-sizing: border-box;
  }

  /* Grid area assignments */
  .view-b { grid-area: eigenvector; }
  .view-a { grid-area: projection; }
  .view-c { grid-area: dataview; }
  .view-e { grid-area: sliders; }
  .view-f { grid-area: options; }
  .view-d { grid-area: correlation; }

  /* Generic cell styling for visualization containers */
  .cell {
    background: #ffffff;
    border-radius: 4px;
    border: 1px solid #444;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    position: relative;
  }

  .dataset-selector select {
    padding: 4px 8px;
    border-radius: 4px;
    cursor: pointer;
    background: #444;
    color: white;
    border: 1px solid #666;
  }
</style>