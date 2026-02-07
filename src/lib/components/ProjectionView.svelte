<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';

  /** @type {any[]} */
  export let data = []; // Datos procesados con pc1, pc2 e id
  export let selectedIndices = new Set();

  let svg;
  let margin = { top: 20, right: 20, bottom: 35, left: 45 };
  
  // Reactividad: Redibujar cuando los datos o la selección cambien
  $: if (svg && data.length && (selectedIndices || true)) {
    draw();
  }

  function draw() {
    const width = svg.clientWidth - margin.left - margin.right;
    const height = svg.clientHeight - margin.top - margin.bottom;

    const g = d3.select(svg)
      .select(".chart-area")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // Escalas dinámicas basadas en los resultados del PCA
    const x = d3.scaleLinear()
      .domain(d3.extent(data, d => d.pc1)).nice()
      .range([0, width]);

    const y = d3.scaleLinear()
      .domain(d3.extent(data, d => d.pc2)).nice()
      .range([height, 0]);

    // Ejes
    g.select(".x-axis")
      .attr("transform", `translate(0,${height})`)
      .call(d3.axisBottom(x).ticks(5));
    
    g.select(".y-axis")
      .call(d3.axisLeft(y).ticks(5));

    // Escala de colores categórica para las clases
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

    // Puntos (Data Items)
    const points = g.select(".dots")
      .selectAll("circle")
      .data(data, d => d.id)
      .join("circle")
      .attr("cx", d => x(d.pc1))
      .attr("cy", d => y(d.pc2))
      .attr("r", 4)
      .attr("fill", d => {
        if (selectedIndices.has(d.id)) return "#ff3e00"; // Resaltado Svelte
        // Obtener la etiqueta de clase (Iris: species, Ecoli/Wine: class)
        const label = d.species || d.class || "default";
        return colorScale(label);
      })
      .attr("stroke", d => selectedIndices.has(d.id) ? "black" : "none")
      .attr("stroke-width", 1)
      .attr("opacity", d => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.3 : 0.8)
      .style("cursor", "pointer")
      .on("mouseover", (event, d) => {
        const tooltip = d3.select("#tooltip");
        tooltip.style("opacity", 1)
               .style("left", (event.pageX + 10) + "px")
               .style("top", (event.pageY - 10) + "px")
               .html(`
                 <strong>ID:</strong> ${d.id}<br/>
                 ${Object.entries(d)
                   .filter(([key]) => !['pc1', 'pc2', 'id'].includes(key))
                   .map(([key, val]) => `<strong>${key}:</strong> ${val}`)
                   .join('<br/>')}
               `);
      })
      .on("mousemove", (event) => {
        d3.select("#tooltip")
          .style("left", (event.pageX + 10) + "px")
          .style("top", (event.pageY - 10) + "px");
      })
      .on("mouseout", () => {
        d3.select("#tooltip").style("opacity", 0);
      })
      .on("click", (event, d) => {
        if (selectedIndices.has(d.id)) {
          selectedIndices.delete(d.id);
        } else {
          selectedIndices.add(d.id);
        }
        selectedIndices = selectedIndices; // Disparar reactividad en Svelte
      });

    // Limpiar capa de brush si existía
    g.select(".brush-layer").selectAll("*").remove();
  }
</script>

<div class="view-container">
  <h3>Projection View (A)</h3>
  <svg bind:this={svg}>
    <g class="chart-area">
      <g class="x-axis"></g>
      <g class="y-axis"></g>
      <g class="dots"></g>
      <g class="brush-layer"></g>
    </g>
  </svg>
  <div id="tooltip" class="tooltip"></div>
</div>

<style>
  .view-container {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    position: relative;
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
  .tooltip {
    position: fixed;
    background: rgba(255, 255, 255, 0.9);
    border: 1px solid #ccc;
    padding: 8px;
    border-radius: 4px;
    pointer-events: none;
    font-size: 11px;
    box-shadow: 2px 2px 6px rgba(0,0,0,0.1);
    opacity: 0;
    z-index: 1000;
  }
</style>