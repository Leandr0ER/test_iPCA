<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';

  /** @type {{ projection: number[][], eigenvectors: number[][], eigenvalues: number[] }} */
  export let pcaResults = { projection: [], eigenvectors: [], eigenvalues: [] };
  /** @type {any[]} */
  export let data = [];
  export let selectedIndices = new Set();

  let svg;
  let margin = { top: 30, right: 50, bottom: 20, left: 100 };

  $: if (svg && pcaResults.projection.length && (selectedIndices || true)) {
    draw();
  }

  onMount(() => {
    const observer = new ResizeObserver(() => {
      if (svg && pcaResults.projection.length) draw();
    });
    observer.observe(svg.parentElement);
    return () => observer.disconnect();
  });

  function draw() {
    const rect = svg.getBoundingClientRect();
    const width = rect.width - margin.left - margin.right;
    const height = rect.height - margin.top - margin.bottom;

    if (width <= 0 || height <= 0 || pcaResults.eigenvalues.length === 0) return;

    const g = d3.select(svg)
      .select(".content")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    const numPCs = pcaResults.eigenvalues.length;
    
    // Escala vertical: La distancia entre ejes varía según sus autovalores (weights)
    // El paper indica que el espacio debe separar los autovectores según su peso matemático.
    const totalVariance = d3.sum(pcaResults.eigenvalues);
    let currentY = 0;
    const pcPositions = pcaResults.eigenvalues.map((val, i) => {
      const pos = currentY;
      if (i < numPCs - 1) {
        // El salto hacia el siguiente eje es proporcional a la varianza de este componente
        currentY += (val / totalVariance) * height;
      } else {
        // El último eje llega al final
        currentY = height;
      }
      return pos;
    });

    // Escala horizontal dinámica basada en el rango de los datos proyectados
    const xExtent = d3.extent(pcaResults.projection.flat());
    const x = d3.scaleLinear().domain(xExtent).nice().range([0, width]);

    // Escala de colores categórica (consistente con otras vistas)
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

    // Líneas de datos en el espacio de autovectores
    const lineGenerator = d3.line()
      .x(d => x(d.value))
      .y(d => d.yPos);

    const pathsData = pcaResults.projection.map((row, i) => {
      return {
        id: i,
        classLabel: data[i]?.species || data[i]?.class || "default",
        path: row.map((val, j) => ({ value: val, yPos: pcPositions[j] }))
      };
    });

    g.select(".lines")
      .selectAll("path")
      .data(pathsData, d => d.id)
      .join("path")
      .attr("d", d => lineGenerator(d.path))
      .attr("fill", "none")
      .attr("stroke", d => {
        if (selectedIndices.has(d.id)) return "#ff3e00"; // Resaltado Svelte
        return colorScale(d.classLabel);
      })
      .attr("stroke-width", d => selectedIndices.has(d.id) ? 2 : 0.8)
      .attr("opacity", d => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.05 : 0.3);

    // Dibujar los ejes horizontales para cada PC
    g.select(".axes")
      .selectAll("g.axis")
      .data(pcPositions)
      .join("g")
      .attr("class", "axis")
      .attr("transform", (d) => `translate(0,${d})`)
      .each(function() { d3.select(this).call(d3.axisBottom(x).ticks(0)); });

    // Etiquetas de los componentes (PC1, PC2...) 
    g.select(".labels")
      .selectAll("text")
      .data(pcPositions)
      .join("text")
      .attr("x", -10)
      .attr("y", d => d + 4)
      .attr("text-anchor", "end")
      .style("font-size", "10px")
      .style("font-weight", "bold")
      .text((d, i) => {
        const variance = (pcaResults.eigenvalues[i] * 100).toFixed(1);
        return `PC${i + 1} (${variance}%)`;
      });

    // Añadir etiquetas de valores en los ejes (opcional, para mayor precisión)
    g.select(".axes")
      .selectAll("g.axis")
      .each(function(d, i) {
        // Solo mostrar etiquetas de valores en el primer y último eje para no saturar
        if (i === 0 || i === numPCs - 1) {
          d3.select(this).call(d3.axisBottom(x).ticks(3));
        } else {
          d3.select(this).call(d3.axisBottom(x).ticks(0));
        }
      });
  }
</script>

<div class="view-container">
  <h3>Eigenvector View (B)</h3>
  <svg bind:this={svg}>
    <g class="content">
      <g class="lines"></g>
      <g class="axes"></g>
      <g class="labels"></g>
    </g>
  </svg>
</div>

<style>
  .view-container {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
  }
  h3 {
    margin: 5px;
    font-size: 0.9rem;
    color: #666;
    text-align: center;
  }
  svg {
    flex-grow: 1;
    width: 100%;
    height: 100%;
  }
  :global(.axis line, .axis path) {
    stroke: #ccc;
  }
</style>