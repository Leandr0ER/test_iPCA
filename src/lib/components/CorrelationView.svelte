<script>
  import * as d3 from 'd3';
  /** @type {any[]} */
  export let data = [];
  /** @type {string[]} */
  export let dimensions = [];
  export let selectedIndices = new Set();

  let svg;
  let margin = { top: 20, right: 20, bottom: 20, left: 20 };

  import { onMount } from 'svelte';

  // Función para calcular Pearson (se mantiene igual)
  function calculateCorrelation(x, y) {
    const n = x.length;
    const muX = d3.mean(x);
    const muY = d3.mean(y);
    const num = d3.sum(x.map((xi, i) => (xi - muX) * (y[i] - muY)));
    const den = Math.sqrt(d3.sum(x.map(xi => (xi - muX) ** 2)) * d3.sum(y.map(yi => (yi - muY) ** 2)));
    return num / den;
  }

  $: if (svg && data.length && dimensions.length && (selectedIndices || true)) {
    draw();
  }

  onMount(() => {
    const observer = new ResizeObserver(() => {
      if (svg && data.length && dimensions.length) draw();
    });
    observer.observe(svg.parentElement);
    return () => observer.disconnect();
  });

  function draw() {
    const rect = svg.getBoundingClientRect();
    const size = Math.min(rect.width, rect.height) - margin.top - margin.bottom;
    const n = dimensions.length;
    if (n === 0 || size <= 0) return;
    
    const cellSize = size / n;

    const g = d3.select(svg)
      .select(".matrix-content")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    const corrColorScale = d3.scaleLinear()
      .domain([-1, 0, 1])
      .range(["#377eb8", "#ffffff", "#e41a1c"]); 

    const classColorScale = d3.scaleOrdinal(d3.schemeCategory10);

    // Limpiar previo
    g.selectAll("*").remove();

    dimensions.forEach((dimY, i) => {
      dimensions.forEach((dimX, j) => {
        const cell = g.append("g")
          .attr("transform", `translate(${j * cellSize}, ${i * cellSize})`);

        // 1. DIAGONAL: Nombres de dimensiones
        if (i === j) {
          cell.append("rect")
            .attr("width", cellSize).attr("height", cellSize)
            .attr("fill", "#f5f5f5").attr("stroke", "#ddd");
          cell.append("text")
            .attr("x", cellSize / 2).attr("y", cellSize / 2)
            .attr("text-anchor", "middle").attr("dy", ".35em")
            .style("font-size", `${Math.max(6, cellSize / 6)}px`)
            .text(dimX);
        } 
        // 2. TRIÁNGULO INFERIOR: Coeficientes de Correlación 
        else if (i > j) {
          const corr = calculateCorrelation(data.map(d => d[dimX]), data.map(d => d[dimY]));
          cell.append("rect")
            .attr("width", cellSize).attr("height", cellSize)
            .attr("fill", corrColorScale(corr)).attr("stroke", "#ddd");
          cell.append("text")
            .attr("x", cellSize / 2).attr("y", cellSize / 2)
            .attr("text-anchor", "middle").attr("dy", ".35em")
            .style("fill", Math.abs(corr) > 0.5 ? "white" : "black")
            .style("font-size", `${Math.max(6, cellSize / 5)}px`)
            .text(corr.toFixed(2));
        } 
        // 3. TRIÁNGULO SUPERIOR: Scatter Plots
        else {
          cell.append("rect")
            .attr("width", cellSize).attr("height", cellSize)
            .attr("fill", "white").attr("stroke", "#ddd");

          const x = d3.scaleLinear().domain(d3.extent(data, d => d[dimX])).range([2, cellSize - 2]);
          const y = d3.scaleLinear().domain(d3.extent(data, d => d[dimY])).range([cellSize - 2, 2]);

          cell.selectAll("circle")
            .data(data)
            .join("circle")
            .attr("cx", d => x(d[dimX]))
            .attr("cy", d => y(d[dimY]))
            .attr("r", Math.max(0.5, cellSize / 40))
            .attr("fill", d => {
              if (selectedIndices.has(d.id)) return "#ff3e00";
              const label = d.species || d.class || "default";
              return classColorScale(label);
            })
            .attr("opacity", d => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.2 : 0.6);
        }
      });
    });
  }
</script>

<div class="view-container">
  <h3>Correlation View (D)</h3>
  <svg bind:this={svg} width="100%" height="100%">
    <g class="matrix-content"></g>
  </svg>
</div>

<style>
  .view-container {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
  }
  h3 { margin: 5px; font-size: 0.9rem; color: #666; text-align: center; }
  svg { flex-grow: 1; }
</style>