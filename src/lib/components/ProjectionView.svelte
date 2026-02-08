<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';

  /** @type {any[]} */
  export let data = []; // Processed rows with pc1, pc2 and id
  /** @type {Set<number>} */
  export let selectedIndices = new Set();
  /** @type {Record<number, {pc1: number, pc2: number}[]>} */
  export let trails = {}; // Historical path coordinates

  /** @type {SVGSVGElement} */
  let svg;
  let margin = { top: 20, right: 20, bottom: 35, left: 45 };
  
  // Keep the drawing in sync with selection and data updates
  $: if (svg && data.length && (selectedIndices || true) && (trails || true)) {
    draw();
  }

  function draw() {
    const width = svg.clientWidth - margin.left - margin.right;
    const height = svg.clientHeight - margin.top - margin.bottom;

    if (width <= 0 || height <= 0) return;

    const g = d3.select(svg)
      .select(".chart-area")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // Map PC coordinates to the available SVG space
    const x = d3.scaleLinear()
      .domain(/** @type {[number, number]} */ (d3.extent(data, (/** @type {any} */ d) => d.pc1) || [0, 0])).nice()
      .range([0, width]);

    const y = d3.scaleLinear()
      .domain(/** @type {[number, number]} */ (d3.extent(data, (/** @type {any} */ d) => d.pc2) || [0, 0])).nice()
      .range([height, 0]);

    // Refresh axis visuals
    /** @type {any} */
    const xAxis = d3.axisBottom(x).ticks(5);
    g.select(".x-axis")
      .attr("transform", `translate(0,${height})`)
      .call(xAxis);
    
    /** @type {any} */
    const yAxis = d3.axisLeft(y).ticks(5);
    g.select(".y-axis")
      .call(yAxis);

    // Static labels for the Principal Components
    g.selectAll(".axis-label").remove();
    
    g.append("text")
      .attr("class", "axis-label")
      .attr("x", width / 2)
      .attr("y", height + margin.bottom - 5)
      .attr("text-anchor", "middle")
      .style("font-size", "12px")
      .style("font-weight", "bold")
      .text("PC1");

    g.append("text")
      .attr("class", "axis-label")
      .attr("transform", "rotate(-90)")
      .attr("x", -height / 2)
      .attr("y", -margin.left + 15)
      .attr("text-anchor", "middle")
      .style("font-size", "12px")
      .style("font-weight", "bold")
      .text("PC2");

    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

    // --- Trail rendering logic ---
    // We draw paths behind the dots to show where points have traveled
    const trailsGroup = g.select(".trails-layer");
    trailsGroup.selectAll("*").remove();

    if (trails && Object.keys(trails).length > 0) {
      const lineGen = d3.line()
        .x((/** @type {any} */ d) => x(d.pc1))
        .y((/** @type {any} */ d) => y(d.pc2))
        .curve(d3.curveMonotoneX);

      Object.entries(trails).forEach(([id, path]) => {
        const currentItem = data.find(d => d.id == id);
        const color = currentItem ? colorScale(currentItem.species || currentItem.class || "default") : "#999";

        trailsGroup.append("path")
          .datum(path)
          .attr("d", lineGen)
          .attr("fill", "none")
          .attr("stroke", color)
          .attr("stroke-width", 1.5)
          .attr("opacity", 0.6)
          .style("pointer-events", "none"); 
      });
    }

    // --- Main data point rendering ---
    const dotsGroup = g.select(".dots");
    
    dotsGroup.selectAll("circle")
      .data(data, (/** @type {any} */ d) => d.id)
      .join("circle")
      .attr("cx", (/** @type {any} */ d) => x(d.pc1))
      .attr("cy", (/** @type {any} */ d) => y(d.pc2))
      .attr("r", 4)
      .attr("fill", (/** @type {any} */ d) => {
        // Highlight selection in red, otherwise use categorical color
        if (selectedIndices.has(d.id)) return "#ff3e00"; 
        const label = d.species || d.class || "default";
        return colorScale(label);
      })
      .attr("stroke", (/** @type {any} */ d) => selectedIndices.has(d.id) ? "black" : "none")
      .attr("stroke-width", 1)
      .attr("opacity", (/** @type {any} */ d) => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.3 : 0.8)
      .style("cursor", "pointer")
      .on("mouseover", (/** @type {MouseEvent} */ event, /** @type {any} */ d) => {
        // Simple info tooltip showing original dimension values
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
      .on("mousemove", (/** @type {MouseEvent} */ event) => {
        d3.select("#tooltip")
          .style("left", (event.pageX + 10) + "px")
          .style("top", (event.pageY - 10) + "px");
      })
      .on("mouseout", () => {
        d3.select("#tooltip").style("opacity", 0);
      })
      .on("click", (/** @type {any} */ event, /** @type {any} */ d) => {
        // Toggle item selection for Brushing & Linking
        if (selectedIndices.has(d.id)) {
          selectedIndices.delete(d.id);
        } else {
          selectedIndices.add(d.id);
        }
        selectedIndices = selectedIndices; 
      });

    // We don't use standard D3 brush here to favor direct point interaction
    g.select(".brush-layer").selectAll("*").remove();
  }
</script>

<div class="view-container">
  <h3>Projection View (A)</h3>
  <svg bind:this={svg}>
    <g class="chart-area">
      <!-- Layering matters: trails stay behind interactive dots -->
      <g class="x-axis"></g>
      <g class="y-axis"></g>
      <g class="trails-layer"></g>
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