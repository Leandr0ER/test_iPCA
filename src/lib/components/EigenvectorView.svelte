<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';

  /** @type {{ projection: number[][], eigenvectors: number[][], eigenvalues: number[], explainedVariance: number[] }} */
  export let pcaResults = { projection: [], eigenvectors: [], eigenvalues: [], explainedVariance: [] };
  /** @type {any[]} */
  export let data = []; // Needed for categorical coloring consistent with other views
  /** @type {Set<number>} */
  export let selectedIndices = new Set();

  /** @type {SVGSVGElement} */
  let svg;
  let margin = { top: 30, right: 50, bottom: 20, left: 120 };

  // Re-draw the PC hierarchy whenever PCA results or selection changes
  $: if (svg && pcaResults.projection.length && (selectedIndices || true)) {
    draw();
  }

  // Handle responsive resizing of the container
  onMount(() => {
    const observer = new ResizeObserver(() => {
      if (svg && pcaResults.projection.length) draw();
    });
    observer.observe(/** @type {Element} */ (svg.parentElement));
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
    
    // Non-uniform vertical scaling:
    // We space the PC axes based on their eigenvalues.
    // This visually separates dominant components from noise.
    const totalEigenvalue = d3.sum(pcaResults.eigenvalues);
    let currentY = 0;
    const pcPositions = pcaResults.eigenvalues.map((val, i) => {
      const pos = currentY;
      if (i < numPCs - 1) {
        // Step size is proportional to this component's eigenvalue
        currentY += (val / totalEigenvalue) * height;
      } else {
        currentY = height;
      }
      return pos;
    });

    // Dynamic horizontal scale based on projected data spread
    const xExtent = d3.extent(pcaResults.projection.flat());
    const x = d3.scaleLinear().domain(/** @type {[number, number]} */ (xExtent || [0, 0])).nice().range([0, width]);

    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

    const lineGenerator = d3.line()
      .x((/** @type {any} */ d) => x(d.value))
      .y((/** @type {any} */ d) => d.yPos);

    // Format projection rows for D3 line generator
    const pathsData = pcaResults.projection.map((row, i) => {
      return {
        id: i,
        classLabel: data[i]?.species || data[i]?.class || "default",
        path: row.map((val, j) => ({ value: val, yPos: pcPositions[j] }))
      };
    });

    // Render the data paths through the eigenspace
    g.select(".lines")
      .selectAll("path")
      .data(pathsData, (/** @type {any} */ d) => d.id)
      .join("path")
      .attr("d", (/** @type {any} */ d) => lineGenerator(d.path))
      .attr("fill", "none")
      .attr("stroke", (/** @type {any} */ d) => {
        if (selectedIndices.has(d.id)) return "#ff3e00"; 
        return colorScale(d.classLabel);
      })
      .attr("stroke-width", (/** @type {any} */ d) => selectedIndices.has(d.id) ? 2 : 0.8)
      .attr("opacity", (/** @type {any} */ d) => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.05 : 0.3);

    // Draw the horizontal axis for each PC
    g.select(".axes")
      .selectAll("g.axis")
      .data(pcPositions)
      .join("g")
      .attr("class", "axis")
      .attr("transform", (/** @type {any} */ d) => `translate(0,${d})`)
      .each(/** @this {any} */ function() { 
        d3.select(this).call(d3.axisBottom(x).ticks(0)); 
      });

    // Mathematical labels showing Eigenvalue and % of Variance
    g.select(".labels")
      .selectAll("text")
      .data(pcPositions)
      .join("text")
      .attr("x", -10)
      .attr("y", (/** @type {any} */ d) => d + 4)
      .attr("text-anchor", "end")
      .style("font-size", "10px")
      .style("font-weight", "bold")
      .text((/** @type {any} */ d, /** @type {number} */ i) => {
        const val = pcaResults.eigenvalues[i].toFixed(2);
        const perc = (pcaResults.explainedVariance[i] * 100).toFixed(2);
        return `${val} (${perc}%)`;
      });

    // Only show numeric ticks on the top and bottom axes to keep it clean
    g.select(".axes")
      .selectAll("g.axis")
      .each(/** @this {any} */ function(/** @type {any} */ d, /** @type {number} */ i) {
        if (i === 0 || i === numPCs - 1) {
          d3.select(this).call(d3.axisBottom(x).tickValues(x.domain()).tickFormat(d3.format(".2f")));
        } else {
          d3.select(this).call(d3.axisBottom(x).tickValues([]));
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