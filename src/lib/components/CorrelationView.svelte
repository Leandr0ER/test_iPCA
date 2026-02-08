<script>
  import * as d3 from 'd3';
  import { onMount } from 'svelte';

  /** @type {any[]} */
  export let data = [];
  /** @type {string[]} */
  export let dimensions = [];
  /** @type {Set<number>} */
  export let selectedIndices = new Set();

  /** @type {SVGSVGElement} */
  let svg;
  let margin = { top: 20, right: 20, bottom: 20, left: 20 };

  /**
   * Calculate Pearson correlation coefficient between two numeric arrays
   * @param {number[]} x
   * @param {number[]} y
   */
  function calculateCorrelation(x, y) {
    const muX = /** @type {number} */ (d3.mean(x));
    const muY = /** @type {number} */ (d3.mean(y));
    const num = d3.sum(x.map((xi, i) => (xi - muX) * (y[i] - muY)));
    const den = Math.sqrt(d3.sum(x.map(xi => (xi - muX) ** 2)) * d3.sum(y.map(yi => (yi - muY) ** 2)));
    return num / den;
  }

  // Trigger re-draw when data, dimensions, or selection changes
  $: if (svg && data.length && dimensions.length && (selectedIndices || true)) {
    draw();
  }

  // Monitor container size to ensure the matrix fills the square area
  onMount(() => {
    const observer = new ResizeObserver(() => {
      if (svg && data.length && dimensions.length) draw();
    });
    observer.observe(/** @type {Element} */ (svg.parentElement));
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

    // Color maps: blue for negative, red for positive correlation
    const corrColorScale = d3.scaleLinear()
      .domain([-1, 0, 1])
      .range(["#377eb8", "#ffffff", "#e41a1c"]); 

    const classColorScale = d3.scaleOrdinal(d3.schemeCategory10);

    g.selectAll("*").remove();

    // Nested loops to build the N x N matrix
    dimensions.forEach((dimY, i) => {
      dimensions.forEach((dimX, j) => {
        const cell = g.append("g")
          .attr("transform", `translate(${j * cellSize}, ${i * cellSize})`)
          .style("cursor", "help")
          .on("mouseover", (/** @type {MouseEvent} */ event) => {
            // Interactive tooltip with collision detection to stay within bounds
            const tooltip = d3.select("#corr-tooltip");
            const container = /** @type {HTMLElement} */ (svg.parentElement);
            const [ptrX, ptrY] = d3.pointer(event, container);
            
            let content = "";
            if (i === j) {
              content = `Dimension:<br/><span class="zoom-val">${dimX}</span>`;
            } else if (i > j) {
              const corr = calculateCorrelation(data.map(d => d[dimX]), data.map(d => d[dimY]));
              content = `${dimX} vs ${dimY}<br/><span class="zoom-val">${corr.toFixed(3)}</span>`;
            } else {
              content = `Scatter Plot:<br/>${dimX} (x) vs ${dimY} (y)`;
            }
            
            tooltip.html(content).style("opacity", 1);
            
            const node = /** @type {HTMLElement} */ (tooltip.node());
            const tw = node.offsetWidth;
            const th = node.offsetHeight;
            const cw = container.clientWidth;
            const ch = container.clientHeight;

            // Push tooltip to the opposite side of the cursor if it hits a wall
            let xPos = ptrX + 15;
            let yPos = ptrY - 15;
            if (xPos + tw > cw) xPos = ptrX - tw - 15;
            if (yPos + th > ch) yPos = ptrY - th - 15;
            if (yPos < 0) yPos = 10;

            tooltip.style("left", xPos + "px").style("top", yPos + "px");
          })
          .on("mousemove", (/** @type {MouseEvent} */ event) => {
            const tooltip = d3.select("#corr-tooltip");
            const container = /** @type {HTMLElement} */ (svg.parentElement);
            const [ptrX, ptrY] = d3.pointer(event, container);
            
            const node = /** @type {HTMLElement} */ (tooltip.node());
            const tw = node.offsetWidth;
            const th = node.offsetHeight;
            const cw = container.clientWidth;
            const ch = container.clientHeight;

            let xPos = ptrX + 15;
            let yPos = ptrY - 15;
            if (xPos + tw > cw) xPos = ptrX - tw - 15;
            if (yPos + th > ch) yPos = ptrY - th - 15;
            if (yPos < 0) yPos = 10;

            tooltip.style("left", xPos + "px").style("top", yPos + "px");
          })
          .on("mouseout", () => {
            d3.select("#corr-tooltip").style("opacity", 0);
          });

        // 1. DIAGONAL: Variable Names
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
        // 2. LOWER TRIANGLE: Heatmap of Pearson coefficients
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
        // 3. UPPER TRIANGLE: Small Multiples (Scatter Plots)
        else {
          cell.append("rect")
            .attr("width", cellSize).attr("height", cellSize)
            .attr("fill", "white").attr("stroke", "#ddd");

          const xExtent = d3.extent(data, (/** @type {any} */ d) => d[dimX]);
          const yExtent = d3.extent(data, (/** @type {any} */ d) => d[dimY]);

          const x = d3.scaleLinear().domain(/** @type {[number, number]} */ (xExtent || [0, 0])).range([2, cellSize - 2]);
          const y = d3.scaleLinear().domain(/** @type {[number, number]} */ (yExtent || [0, 0])).range([cellSize - 2, 2]);

          cell.selectAll("circle")
            .data(data)
            .join("circle")
            .attr("cx", (/** @type {any} */ d) => x(d[dimX]))
            .attr("cy", (/** @type {any} */ d) => y(d[dimY]))
            .attr("r", Math.max(0.5, cellSize / 40))
            .attr("fill", (/** @type {any} */ d) => {
              if (selectedIndices.has(d.id)) return "#ff3e00";
              const label = d.species || d.class || "default";
              return classColorScale(label);
            })
            .attr("opacity", (/** @type {any} */ d) => selectedIndices.size > 0 && !selectedIndices.has(d.id) ? 0.2 : 0.6);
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
  <div id="corr-tooltip" class="tooltip"></div>
</div>

<style>
  .view-container {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    position: relative;
  }
  h3 { margin: 5px; font-size: 0.9rem; color: #666; text-align: center; }
  svg { flex-grow: 1; }

  /* Boundary-aware tooltip styles */
  .tooltip {
    position: absolute;
    background: rgba(255, 255, 255, 0.95);
    border: 1px solid #333;
    padding: 10px;
    border-radius: 4px;
    pointer-events: none;
    font-size: 14px;
    box-shadow: 4px 4px 12px rgba(0,0,0,0.2);
    opacity: 0;
    z-index: 1000;
    text-align: center;
    min-width: 120px;
  }
  
  :global(.tooltip .zoom-val) {
    display: block;
    font-size: 24px;
    font-weight: bold;
    margin-top: 5px;
  }
</style>