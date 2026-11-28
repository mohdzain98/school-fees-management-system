/**
 * Dashboard charts drawn as plain SVG, with no chart library.
 *
 * Fetches /api/summary, then draws a donut of collected vs pending fees in
 * #fee-donut and a stacked horizontal bar per class in #class-bars. Colours
 * come from CSS classes so they follow the page theme; each segment has a
 * <title> so hovering shows its exact value.
 */
(() => {
  "use strict";

  const donutEl = document.getElementById("fee-donut");
  const barsEl = document.getElementById("class-bars");
  if (!donutEl) return;

  const NS = "http://www.w3.org/2000/svg";
  const inr = (n) => "₹" + Number(n).toLocaleString("en-IN");
  const compact = (n) =>
    "₹" + Intl.NumberFormat("en-IN", { notation: "compact", maximumFractionDigits: 1 }).format(n);

  function el(tag, attrs = {}, text) {
    const node = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function withTitle(node, text) {
    node.append(el("title", {}, text));
    return node;
  }

  /** SVG path for a ring segment between two angles (radians, 0 = 12 o'clock). */
  function arcPath(cx, cy, rOuter, rInner, start, end) {
    const pt = (r, a) => [cx + r * Math.sin(a), cy - r * Math.cos(a)];
    const large = end - start > Math.PI ? 1 : 0;
    const [x1, y1] = pt(rOuter, start);
    const [x2, y2] = pt(rOuter, end);
    const [x3, y3] = pt(rInner, end);
    const [x4, y4] = pt(rInner, start);
    return [
      `M${x1},${y1}`,
      `A${rOuter},${rOuter} 0 ${large} 1 ${x2},${y2}`,
      `L${x3},${y3}`,
      `A${rInner},${rInner} 0 ${large} 0 ${x4},${y4}`,
      "Z",
    ].join(" ");
  }

  function legend(items) {
    const wrap = document.createElement("div");
    wrap.className = "d-flex flex-wrap gap-3 small mt-2 justify-content-center";
    for (const [label, cls, value] of items) {
      const item = document.createElement("span");
      const swatch = document.createElement("span");
      swatch.className = "legend-swatch";
      swatch.style.background = `var(--${cls})`;
      item.append(swatch, `${label}${value === undefined ? "" : " " + inr(value)}`);
      wrap.append(item);
    }
    return wrap;
  }

  function drawDonut({ collected, pending }) {
    const total = collected + pending;
    const size = 200, c = size / 2, r = 90, inner = 62, gap = 0.015;
    const svg = el("svg", { viewBox: `0 0 ${size} ${size}`, role: "img",
      "aria-label": `Collected ${inr(collected)} of ${inr(total)}` });

    if (!total) {
      svg.append(el("circle", { cx: c, cy: c, r: (r + inner) / 2, fill: "none",
        stroke: "var(--bs-border-color)", "stroke-width": r - inner }));
    } else {
      const split = (collected / total) * 2 * Math.PI;
      const segments = [["collected", 0, split, collected], ["pending", split, 2 * Math.PI, pending]];
      for (const [name, start, end, value] of segments) {
        if (value === 0) continue;
        // a full ring can't be one arc; draw it as two halves
        const full = value === total;
        const parts = full ? [[0, Math.PI], [Math.PI, 2 * Math.PI]] : [[start + gap, end - gap]];
        for (const [a, b] of parts) {
          svg.append(withTitle(el("path", { d: arcPath(c, c, r, inner, a, b), class: `seg-${name}` }),
            `${name[0].toUpperCase() + name.slice(1)}: ${inr(value)}`));
        }
      }
    }

    const pct = total ? Math.round((collected / total) * 100) : 0;
    svg.append(el("text", { x: c, y: c + 4, "text-anchor": "middle", style: "font-size:28px;font-weight:600" }, `${pct}%`));
    svg.append(el("text", { x: c, y: c + 24, "text-anchor": "middle", class: "muted" }, "collected"));

    donutEl.replaceChildren(svg, legend([["Collected", "collected", collected], ["Pending", "pending", pending]]));
  }

  function drawBars(classes) {
    if (!barsEl) return;
    const rows = classes.filter((c) => c.total > 0);
    if (!rows.length) {
      barsEl.textContent = "No fees recorded yet.";
      return;
    }
    const width = 640, labelW = 80, valueW = 64, rowH = 24, barH = 14, top = 4;
    const plotW = width - labelW - valueW;
    const max = Math.max(...rows.map((r) => r.total));
    const height = top + rows.length * rowH;
    const x = (v) => (v / max) * plotW;

    const svg = el("svg", { viewBox: `0 0 ${width} ${height}`, role: "img",
      "aria-label": "Fees collected and pending by class" });

    // light gridlines at quarters of the largest class total
    const axis = el("g", { class: "axis" });
    for (let i = 1; i <= 4; i++) {
      const gx = labelW + (plotW * i) / 4;
      axis.append(el("line", { x1: gx, x2: gx, y1: 0, y2: height }));
    }
    svg.append(axis);

    rows.forEach((row, i) => {
      const y = top + i * rowH;
      const barY = y + (rowH - barH) / 2;
      svg.append(el("text", { x: labelW - 8, y: y + rowH / 2 + 4, "text-anchor": "end" }, row.name));
      svg.append(withTitle(el("rect", { x: labelW, y: barY, width: x(row.collected), height: barH,
        rx: 2, class: "seg-collected" }), `${row.name} collected: ${inr(row.collected)}`));
      svg.append(withTitle(el("rect", { x: labelW + x(row.collected), y: barY, width: x(row.pending),
        height: barH, rx: 2, class: "seg-pending" }), `${row.name} pending: ${inr(row.pending)}`));
      svg.append(el("text", { x: labelW + x(row.total) + 6, y: y + rowH / 2 + 4, class: "muted" },
        compact(row.total)));
    });

    barsEl.replaceChildren(svg, legend([["Collected", "collected"], ["Pending", "pending"]]));
  }

  fetch(donutEl.dataset.src)
    .then((res) => (res.ok ? res.json() : Promise.reject(res.statusText)))
    .then(({ classes, totals }) => {
      drawDonut(totals);
      drawBars(classes);
    })
    .catch(() => {
      donutEl.textContent = "Couldn't load chart data.";
    });
})();
