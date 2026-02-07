<script>
  import { onMount, tick } from 'svelte';
  import { browser } from '$app/environment';
  import { PCA } from 'ml-pca';
  
  // ... (importaciones se mantienen iguales)
  import ProjectionView from '$lib/components/ProjectionView.svelte';
  import EigenvectorView from '$lib/components/EigenvectorView.svelte';
  import DataView from '$lib/components/DataView.svelte';
  import CorrelationView from '$lib/components/CorrelationView.svelte';
  import Controls from '$lib/components/Controls.svelte';

  // ... (estado global se mantiene igual)
  /** @type {any[]} */
  let rawData = [];           // Datos originales del JSON
  /** @type {any[]} */
  let processedData = [];     // Datos con coordenadas PC1, PC2 para visualización [cite: 48]
  /** @type {string[]} */
  let dimensions = [];        // Nombres de las columnas numéricas [cite: 117, 120]
  /** @type {Record<string, number>} */
  let weights = {};           // Pesos de los sliders (0.0 a 1.0) [cite: 106, 135]
  let selectedIndices = new Set(); // Índices seleccionados para Brushing & Linking [cite: 113, 150]
  let currentDataset = 'iris'; // Dataset activo
  /** @type {{ projection: number[][], eigenvectors: number[][], eigenvalues: number[] }} */
  let pcaResults = { projection: [], eigenvectors: [], eigenvalues: [] };

  /**
   * Carga el dataset seleccionado y prepara las dimensiones
   * @param {string} name
   */
  async function loadDataset(name) {
    if (!browser || !name) return;
    try {
      const res = await fetch(`/data/${name}.json`);
      const data = await res.json();
      
      // ... (resto de la función)
      // Filtrar solo llaves numéricas
      const newDimensions = Object.keys(data[0]).filter(k => 
        !['species', 'class', 'sequenceName', 'id'].includes(k)
      );
      
      dimensions = newDimensions;
      rawData = data;
      
      /** @type {Record<string, number>} */
      const newWeights = {};
      dimensions.forEach(d => newWeights[d] = 1.0);
      weights = newWeights;
      
      selectedIndices = new Set();
      
      await tick(); // Esperar a que Svelte procese el cambio de dimensiones
      runPCA();
    } catch (e) {
      console.error("Error cargando el dataset:", e);
    }
  }

  // Cargar automáticamente cuando cambie el dataset (solo en el navegador)
  $: if (browser && currentDataset) {
    loadDataset(currentDataset);
  }

  /**
   * Ejecuta el cálculo de PCA aplicando los pesos de los sliders [cite: 143, 181]
   */
  function runPCA() {
    if (!rawData.length || !dimensions.length) return;

    // Aplicar pesos a la matriz de datos original [cite: 170]
    const matrix = rawData.map(row => 
      dimensions.map(d => row[d] * (weights[d] || 0))
    );
    
    // PCA
    const pca = new PCA(matrix);
    const projection = pca.predict(matrix).to2DArray();

    pcaResults = {
      projection: projection,
      eigenvectors: pca.getEigenvectors().to2DArray(),
      eigenvalues: pca.getExplainedVariance() 
    };

    // Preparar datos para las vistas reactivas
    processedData = rawData.map((d, i) => ({
      ...d,
      pc1: projection[i][0],
      pc2: projection[i][1],
      id: i
    }));
  }

  onMount(() => {
    // La carga inicial la maneja el bloque reactivo $:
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
    <section class="row">
      <div class="cell view-a">
        <ProjectionView data={processedData} bind:selectedIndices />
      </div>
      <div class="cell view-b">
        <EigenvectorView {pcaResults} data={processedData} bind:selectedIndices />
      </div>
    </section>

    <section class="row">
      <div class="cell view-c">
        <DataView data={processedData} {dimensions} bind:selectedIndices />
      </div>
      <div class="cell view-d">
        <CorrelationView data={processedData} {dimensions} bind:selectedIndices />
      </div>
    </section>

    <footer class="footer-controls">
      <div class="cell view-e-f">
        <Controls 
          {dimensions} 
          bind:weights 
          on:update={runPCA} 
          on:clearSelection={() => selectedIndices = new Set()} 
        />
      </div>
    </footer>
  </main>
</div>

<style>
  :global(body) {
    margin: 0;
    padding: 0;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #d0d0d0;
  }

  .dashboard-root {
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
  }

  .top-bar {
    background: #333;
    color: white;
    padding: 10px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .top-bar h1 {
    font-size: 1.2rem;
    margin: 0;
  }

  .grid-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 8px;
    flex-grow: 1;
    overflow: hidden;
  }

  .row {
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 8px;
    flex: 1;
    min-height: 0; /* Importante para que el scroll funcione en los hijos */
  }

  .footer-controls {
    height: 200px;
  }

  .cell {
    background: white;
    border: 1px solid #999;
    border-radius: 2px;
    box-shadow: 1px 1px 3px rgba(0,0,0,0.1);
    position: relative;
    overflow: hidden;
  }

  .dataset-selector select {
    padding: 4px 8px;
    border-radius: 4px;
    cursor: pointer;
  }
</style>