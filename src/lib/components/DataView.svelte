<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';
  
  /** @type {any[]} */
  export let data = []; // Normalized data items
  /** @type {string[]} */
  export let dimensions = []; // Original attribute names
  /** @type {Set<number>} */
  export let selectedIndices = new Set();

  /** @type {SVGSVGElement} */
  let svg;
  let margin = { top: 30, right: 10, bottom: 20, left: 10 };

  // Trigger re-draw on data, selection, or dimension changes
  $: if (svg && data.length && dimensions.length && (selectedIndices || true)) {
    draw();
  }

  // Handle responsive layout changes
  onMount(() => {
    const observer = new ResizeObserver(() => {
      if (svg && data.length && dimensions.length) draw();
    });
    observer.observe(/** @type {Element} */ (svg.parentElement));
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

    // Ensure a clean slate for new datasets (e.g. switching from 4 to 13 dimensions)
    g.select(".lines").selectAll("*").remove();
    g.select(".axes").selectAll("*").remove();

    // Map attribute names to horizontal points
    const x = d3.scalePoint().range([0, width]).padding(0.5).domain(dimensions);

    // Calculate Y scales for each dimension independently to maximize visual spread
    /** @type {Record<string, any>} */
    const y = {};
    dimensions.forEach(name => {
      const extent = d3.extent(data, (/** @type {any} */ d) => d[name]);
      y[name] = d3.scaleLinear()
        .domain(/** @type {[number, number]} */ (extent || [0, 0]))
        .range([height, 0]);
    });

    const line = d3.line()
      .x((/** @type {any} */ d) => /** @type {number} */ (x(d.name)))
      .y((/** @type {any} */ d) => y[d.name](d.value));

    /** @param {any} d */
    function path(d) {
      return line(dimensions.map(p => ({ name: p, value: d[p] })));
    }

    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

    // Render parallel coordinate lines
    g.select(".lines")
      .selectAll("path")
      .data(data, (/** @type {any} */ d) => d.id)
      .join("path")
      .attr("d", (/** @type {any} */ d) => path(d))
      .attr("fill", "none")
      .attr("stroke", (/** @type {any} */ d) => {
        // Highlight selection in red, otherwise use class-based color
        if (selectedIndices.has(d.id)) return "#ff3e00";
        const label = d.species || d.class || "default";
        return colorScale(label);
      })
      .attr("stroke-width", (/** @type {any} */ d) => selectedIndices.has(d.id) ? 2.0 : 0.8)
      .attr("opacity", (/** @type {any} */ d) => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.05 : 0.4);

    // Render vertical axes for each dimension
    g.select(".axes")
      .selectAll("g")
      .data(dimensions)
      .join("g")
      .attr("transform", (/** @type {any} */ d) => `translate(${x(d)},0)`)
      .each(/** @this {any} */ function(/** @type {any} */ d) { 
        // Visual auto-scaling: we display a -1 to 1 range for better comparison
        // regardless of the actual data units.
        const displayScale = d3.scaleLinear().domain([-1, 1]).range([height, 0]);
        d3.select(this).call(d3.axisLeft(displayScale).tickValues([-1, 1])); 
      })
      // Axis labels with smart rotation for dense datasets (like Wine)
      .selectAll("text.label")
      .data((/** @type {any} */ d) => [d])
      .join("text")
      .attr("class", "label")
      .attr("y", -12)
      .attr("transform", dimensions.length > 8 ? "rotate(-20)" : "rotate(0)")
      .style("text-anchor", dimensions.length > 8 ? "end" : "middle")
      .style("fill", "#333")
      .style("font-weight", "bold")
      .style("font-size", dimensions.length > 10 ? "8px" : "10px")
      .text((/** @type {any} */ d) => d);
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
  /* Ensure axes stand out against the background */
  :global(.axes path, .axes line) {
    stroke: #000;
  }
</style>