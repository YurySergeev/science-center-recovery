// Charts for the write-up, drawn from results/*.json (the same files the sandbox reads).
// Every number in the text is already in the HTML; this only draws. Colors come from CSS classes on the
// site's tokens (style.css), so a Drive/Sport shift needs no redraw.

const SVG_NS = 'http://www.w3.org/2000/svg';
const CLASS = { Grew: 'grew', Recovered: 'recovered', 'Still below': 'below' };
const $ = (id) => document.getElementById(id);
const fy = (year) => `FY${String(year % 100).padStart(2, '0')}`;

const load = (name) =>
  fetch(`results/${name}.json`).then((r) => {
    if (!r.ok) throw new Error(`results/${name}.json: ${r.status}`);
    return r.json();
  });

function el(tag, attrs, parent) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (parent) parent.appendChild(node);
  return node;
}

// Points [[x, y], ...] with null y values split into separate strokes
function pathData(points) {
  let d = '';
  let penDown = false;
  for (const [x, y] of points) {
    if (y == null) { penDown = false; continue; }
    d += `${penDown ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
    penDown = true;
  }
  return d;
}

// Line drawings trace themselves once they scroll into view (site.css: .draw / .is-in)
function drawWhenSeen(svg) {
  svg.classList.add('draw');
  if (!('IntersectionObserver' in window)) { svg.classList.add('is-in'); return; }
  const observer = new IntersectionObserver((entries) => {
    if (entries.some((e) => e.isIntersecting)) {
      requestAnimationFrame(() => requestAnimationFrame(() => svg.classList.add('is-in')));
      observer.disconnect();
    }
  }, { threshold: 0.3 });
  observer.observe(svg);
}

// The whole field's median index as one thin line along the bottom of the hero
function heroLine(overview) {
  const svg = $('hero-line');
  const values = overview.field.median;
  const W = 1440;
  const H = 120;
  const PAD = 10;
  const top = Math.max(...values.filter((v) => v != null));
  const low = Math.min(...values.filter((v) => v != null));
  const y = (v) => (v == null ? null : PAD + ((top - v) / (top - low || 1)) * (H - 2 * PAD));
  const x = (i) => (i / (values.length - 1)) * W;
  el('path', { class: 'base', d: `M0 ${y(1).toFixed(1)}H${W}` }, svg);
  el('path', { class: 'line', d: pathData(values.map((v, i) => [x(i), y(v)])), pathLength: '1' }, svg);
  svg.classList.add('draw');
  requestAnimationFrame(() => requestAnimationFrame(() => svg.classList.add('is-in')));
}

// One median line per pattern, optionally continued by dashed forecasts, labeled at the right end
function lineChart(svg, years, series, ahead) {
  const W = 560;
  const H = 300;
  const M = { left: 36, right: 116, top: 14, bottom: 30 };
  const allYears = ahead ? years.concat(ahead.years) : years;
  const values = series.flatMap((s) => s.values.concat(s.ahead || [])).filter((v) => v != null);
  const yMax = Math.ceil(Math.max(2, ...values) * 2) / 2;
  const x = (year) => M.left + ((year - allYears[0]) / (allYears.at(-1) - allYears[0])) * (W - M.left - M.right);
  const y = (v) => M.top + (1 - v / yMax) * (H - M.top - M.bottom);

  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.replaceChildren();
  if (ahead) {
    el('rect', { class: 'ahead-band', x: x(years.at(-1)), y: M.top, width: x(allYears.at(-1)) - x(years.at(-1)),
      height: H - M.top - M.bottom }, svg);
  }
  for (let v = 0.5; v <= yMax; v += 0.5) {
    el('line', { class: v === 1 ? 'base' : 'grid', x1: M.left, x2: W - M.right, y1: y(v), y2: y(v) }, svg);
    el('text', { class: 'tick', x: M.left - 8, y: y(v) + 4, 'text-anchor': 'end' }, svg).textContent = v.toFixed(1);
  }
  allYears.forEach((year, i) => {
    if (allYears.length > 7 && i % 3 !== 0 && i !== allYears.length - 1) return;   // every third year on long axes
    el('text', { class: 'tick', x: x(year), y: H - 8, 'text-anchor': 'middle' }, svg).textContent = fy(year);
  });

  const ends = [];
  for (const s of series) {
    const cls = CLASS[s.label] || 'below';
    el('path', { class: `series ${cls}`, d: pathData(s.values.map((v, i) => [x(years[i]), v == null ? null : y(v)])),
      pathLength: '1' }, svg);
    let lastX = x(years.at(-1));
    let lastV = s.values.at(-1);
    if (ahead && s.ahead) {
      const pts = [[x(years.at(-1)), y(s.values.at(-1))]].concat(
        s.ahead.map((v, i) => [x(ahead.years[i]), v == null ? null : y(v)]));
      el('path', { class: `series series--ahead ${cls}`, d: pathData(pts) }, svg);
      lastX = x(ahead.years.at(-1));
      lastV = s.ahead.at(-1);
    }
    el('circle', { class: `dot ${cls}`, cx: lastX, cy: y(lastV), r: 3.5 }, svg);
    ends.push({ cls, label: `${s.label} · ${s.n}`, x: lastX, y: y(lastV) });
  }
  // labels at the line ends, pushed apart when two ends are close
  ends.sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) ends[i].y = Math.max(ends[i].y, ends[i - 1].y + 16);
  for (const e of ends) {
    el('text', { class: `label ${e.cls}`, x: e.x + 10, y: e.y + 4 }, svg).textContent = e.label;
  }
  drawWhenSeen(svg);
}

async function main() {
  const [overview, forecast] = await Promise.all([load('overview'), load('forecast')]);
  heroLine(overview);

  const years = overview.years;
  const series = overview.patterns.map((p) => ({ label: p.label, n: p.n, values: p.median }));
  lineChart($('patterns-chart'), years, series);

  const run = forecast.runs[forecast.default];
  const aheadYears = [...new Set(run.forecast.map((f) => f.fy))].sort();
  const withAhead = series.map((s) => ({
    ...s,
    ahead: aheadYears.map((year) => run.forecast.find((f) => f.pattern === s.label && f.fy === year)?.median ?? null),
  }));
  lineChart($('forecast-chart'), years, withAhead, { years: aheadYears });
}

main().catch((error) => {
  // the text and numbers are all in the HTML; only the drawings are missing
  console.error(error);
  for (const id of ['patterns-chart', 'forecast-chart']) $(id).closest('figure').classList.add('no-chart');
});
