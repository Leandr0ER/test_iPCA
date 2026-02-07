<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';
  
  /** @type {any[]} */
  export let data = []; // Datos procesados
  /** @type {string[]} */
  export let dimensions = []; // Nombres de las dimensiones originales
  export let selectedIndices = new Set();

  let svg;
  let margin = { top: 30, right: 10, bottom: 20, left: 10 };

  // Reactividad para redibujar al cambiar datos, dimensiones o selección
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
    const width = rect.width - margin.left - margin.right;
    const height = rect.height - margin.top - margin.bottom;
    
    if (width <= 0 || height <= 0 || dimensions.length === 0) return;

    const g = d3.select(svg)
      .select(".content")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // Limpiar elementos previos para asegurar que no se mezclen dimensiones de distintos datasets
    g.select(".lines").selectAll("*").remove();
    g.select(".axes").selectAll("*").remove();

    // Escala X para posicionar los ejes de las dimensiones
    const x = d3.scalePoint().range([0, width]).padding(0.5).domain(dimensions);

    // Escalas Y: una para cada dimensión
    const y = {};
    dimensions.forEach(name => {
      y[name] = d3.scaleLinear()
        .domain(d3.extent(data, d => d[name]))
        .range([height, 0]);
    });

    // Generador de líneas
    const line = d3.line()
      .x((d, i) => x(d.name))
      .y((d, i) => y[d.name](d.value));

    // Función para transformar cada fila de datos en un formato para d3.line
    function path(d) {
      return line(dimensions.map(p => ({ name: p, value: d[p] })));
    }

    // Escala de colores categórica (consistente con otras vistas)
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

    // Dibujar las líneas de datos
    g.select(".lines")
      .selectAll("path")
      .data(data, d => d.id)
      .join("path")
      .attr("d", path)
      .attr("fill", "none")
      .attr("stroke", d => {
        if (selectedIndices.has(d.id)) return "#ff3e00";
        const label = d.species || d.class || "default";
        return colorScale(label);
      })
      .attr("stroke-width", d => selectedIndices.has(d.id) ? 2.0 : 0.8)
      .attr("opacity", d => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.05 : 0.4);

    // Dibujar los ejes verticales
    g.select(".axes")
      .selectAll("g")
      .data(dimensions)
      .join("g")
      .attr("transform", d => `translate(${x(d)},0)`)
      .each(function(d) { 
        // Re-escala visual: mostramos de -1 a 1 para aumentar la legibilidad (auto-scaling)
        // aunque el dominio interno de y[d] sea el extent real de los datos.
        const displayScale = d3.scaleLinear().domain([-1, 1]).range([height, 0]);
        d3.select(this).call(d3.axisLeft(displayScale).ticks(5)); 
      })
      // Etiquetas de los ejes
      .selectAll("text.label")
      .data(d => [d])
      .join("text")
      .attr("class", "label")
      .attr("y", -12)
      .attr("transform", dimensions.length > 8 ? "rotate(-20)" : "rotate(0)")
      .style("text-anchor", dimensions.length > 8 ? "end" : "middle")
      .style("fill", "#333")
      .style("font-weight", "bold")
      .style("font-size", dimensions.length > 10 ? "8px" : "10px")
      .text(d => d);
  }
</script>

<div class="view-container">
  <h3>Data View (C)</h3>
  <svg bind:this={svg}>
    <g class="content">
      <g class="lines"></g>
      <g class="axes"></g>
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
  :global(.axes path, .axes line) {
    stroke: #ccc;
  }
</style>