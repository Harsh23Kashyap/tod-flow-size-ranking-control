import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Cell {
  domain: string; model: string; n_turns: number;
  compliance: number; uniform_graph: number; size_only: number; uniform_raw: number; interaction: number;
  gt_size: number; size_compliance: number; size_uniform_graph: number; size_size_only: number; size_uniform_raw: number;
}
interface Primary { n_domains: number; mean: number; ci95_t: [number, number]; ci90_t: [number, number]; ci95_bootstrap: [number, number]; positive_domains: number; verdict: string }
type Data = StudyData & { cells: Cell[]; cohort: string[]; per_domain_interaction: number[]; primary: Primary };

const PREFS_KEY = "study-104-bench";
const MODELS: Record<string, string> = { "gpt-turbo": "GPT-3.5", "flan-t5-xxl": "FLAN-T5-xxl" };
const SAVED = { domain: "Buses_1", model: "gpt-turbo" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const f3 = (x: number) => x.toFixed(3);
const sgn4 = (x: number) => (x >= 0 ? "+" : "\u2212") + Math.abs(x).toFixed(4);

function claimText(d: Data, id: string): string {
  const c = d.claims.find((k) => k.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.text;
}
const cite = (d: Data, id: string) => `<p class="claim" data-claim="${id}">${esc(claimText(d, id))} <span class="cid">${id}</span></p>`;

function findCell(d: Data, domain: string, model: string): Cell | undefined {
  return d.cells.find((c) => c.domain === domain && c.model === model);
}

// The rule square: four ranking rules for one cell, graph row in ballpoint, no-graph row in graphite.
function ruleSquare(c: Cell, title: string): string {
  const rules = [
    { key: "A", name: "Compliance", row: "With graph", col: "Largest set", f1: c.compliance, size: c.size_compliance, ink: "ink" },
    { key: "B", name: "Uniform", row: "With graph", col: "Uniform pooling", f1: c.uniform_graph, size: c.size_uniform_graph, ink: "ink" },
    { key: "C", name: "Size-only", row: "No graph", col: "Largest set", f1: c.size_only, size: c.size_size_only, ink: "lead" },
    { key: "D", name: "Uniform", row: "No graph", col: "Uniform pooling", f1: c.uniform_raw, size: c.size_uniform_raw, ink: "lead" },
  ];
  const maxSize = 3;
  const cells = rules.map((r) => {
    const gt = (c.gt_size / maxSize) * 100;
    const sz = (Math.min(r.size, maxSize) / maxSize) * 100;
    return `<div class="rule rule-${r.ink}" data-rule="${r.key}">
      <p class="rule-head"><span class="rule-key">${r.key}</span> ${r.name}</p>
      <p class="rule-f1"><span class="num">${f3(r.f1)}</span> <span class="unit">F1</span></p>
      <svg class="bar" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect class="bar-bg" x="0" y="0" width="100" height="8"/><rect class="bar-fill" x="0" y="0" width="${(r.f1 * 100).toFixed(2)}" height="8"/></svg>
      <svg class="size" viewBox="0 0 100 14" preserveAspectRatio="none" aria-hidden="true" focusable="false"><line class="size-axis" x1="0" y1="7" x2="100" y2="7"/><line class="size-gt" x1="${gt.toFixed(2)}" y1="0" x2="${gt.toFixed(2)}" y2="14"/><rect class="size-tick" x="${(sz - 1.2).toFixed(2)}" y="2" width="2.4" height="10"/></svg>
      <p class="rule-size">chosen set <span class="num">${f3(r.size)}</span> acts, ground truth <span class="num">${f3(c.gt_size)}</span></p>
    </div>`;
  });
  const label = `${title}: A ${f3(c.compliance)}, B ${f3(c.uniform_graph)}, C ${f3(c.size_only)}, D ${f3(c.uniform_raw)} F1; interaction ${sgn4(c.interaction)}`;
  return `<figure class="square" aria-label="${esc(label)}">
    <figcaption><span class="mono">${esc(c.domain)}</span>, ${MODELS[c.model]}, <span class="num">${c.n_turns}</span> system turns</figcaption>
    <div class="square-axes" aria-hidden="true"><span></span><span>Largest set</span><span>Uniform pooling</span></div>
    <div class="square-body">
      <p class="row-label" aria-hidden="true">With graph</p>${cells[0]}${cells[1]}
      <p class="row-label" aria-hidden="true">No graph</p>${cells[2]}${cells[3]}
    </div>
    <p class="square-foot">Interaction (A minus B) minus (C minus D): <span class="num strong">${sgn4(c.interaction)}</span></p>
  </figure>`;
}

// The one measured chart: per-domain interaction for both models, the per-domain mean in the accent, the 95% t band.
function chart(d: Data): string {
  const vals = d.cells.map((c) => c.interaction);
  const lo = Math.min(...vals, d.primary.ci95_t[0]) - 0.01;
  const hi = Math.max(...vals, d.primary.ci95_t[1]) + 0.01;
  const W = 640, rowH = 28, top = 28, left = 132, right = 16;
  const H = top + d.cohort.length * rowH + 28;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const band = `<rect class="ci" x="${x(d.primary.ci95_t[0]).toFixed(1)}" y="${top - 8}" width="${(x(d.primary.ci95_t[1]) - x(d.primary.ci95_t[0])).toFixed(1)}" height="${d.cohort.length * rowH + 8}"/>`;
  const zero = `<line class="zero" x1="${x(0).toFixed(1)}" y1="${top - 12}" x2="${x(0).toFixed(1)}" y2="${H - 24}"/>`;
  const rows = d.cohort.map((dom, i) => {
    const y = top + i * rowH + rowH / 2;
    const g = findCell(d, dom, "gpt-turbo"), f = findCell(d, dom, "flan-t5-xxl");
    const m = d.per_domain_interaction[i];
    const marks = [
      g ? `<circle class="m-gpt" cx="${x(g.interaction).toFixed(1)}" cy="${y}" r="5"/>` : "",
      f ? `<rect class="m-flan" x="${(x(f.interaction) - 4.5).toFixed(1)}" y="${y - 4.5}" width="9" height="9"/>` : "",
      `<line class="m-mean" x1="${x(m).toFixed(1)}" y1="${y - 9}" x2="${x(m).toFixed(1)}" y2="${y + 9}"/>`,
    ].join("");
    return `<g><text class="lab" x="${left - 10}" y="${y + 4}" text-anchor="end">${esc(dom)}</text><line class="row" x1="${left}" y1="${y}" x2="${W - right}" y2="${y}"/>${marks}</g>`;
  }).join("");
  const tickVals: number[] = [];
  for (let t = Math.ceil(lo / 0.05) * 0.05; t <= hi + 1e-9; t += 0.05) tickVals.push(Math.round(t * 100) / 100);
  const ticks = tickVals.map((t) => `<text class="tick" x="${x(t).toFixed(1)}" y="${H - 8}" text-anchor="middle">${t === 0 ? "0" : (t < 0 ? "\u2212" : "+") + Math.abs(t).toFixed(2)}</text>`).join("");
  const desc = d.cohort.map((dom, i) => `${dom} ${sgn4(d.per_domain_interaction[i])}`).join("; ");
  return `<div class="scroll-region" role="region" aria-label="Per-domain interaction chart, scrolls sideways" tabindex="0">
    <svg class="chart" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="chart-title chart-desc">
      <title id="chart-title">Per-domain interaction on the 13 SGD evaluation domains</title>
      <desc id="chart-desc">Mean over both base models per domain: ${esc(desc)}</desc>
      ${band}${zero}${rows}${ticks}
    </svg></div>
    <ul class="legend">
      <li><span class="key key-mean" aria-hidden="true"></span>Per-domain mean over both base models</li>
      <li><span class="key key-gpt" aria-hidden="true"></span>GPT-3.5</li>
      <li><span class="key key-flan" aria-hidden="true"></span>FLAN-T5-xxl</li>
      <li><span class="key key-ci" aria-hidden="true"></span>95% t interval of the mean over domains</li>
    </ul>`;
}

let playback: Playback | undefined;

function render(d: Data): void {
  const prefs = readPrefs(PREFS_KEY, { domain: SAVED.domain, model: SAVED.model, compare: "Hotels_1" });
  const state = {
    domain: d.cohort.includes(String(prefs.domain)) ? String(prefs.domain) : SAVED.domain,
    model: String(prefs.model) in MODELS ? String(prefs.model) : SAVED.model,
    compare: d.cohort.includes(String(prefs.compare)) ? String(prefs.compare) : "Hotels_1",
  };
  const saved = findCell(d, SAVED.domain, SAVED.model)!;

  app.innerHTML = `
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Do graphs help TOD-Flow choose better dialogue actions?</h1>
      <p class="dek">TOD-Flow learns which dialogue acts may follow which, uses that graph to repair the act sets a language model samples for the next system turn, and then keeps the largest repaired set. We asked whether keeping the largest set helps just as much when no graph is applied.</p>
      <h2 class="kicker">What the paper reports, SGD</h2>
      <p>With graph repair and Compliance ranking, the paper reports next-act F1 of 83.1 for FLAN-T5-xxl and 89.2 for GPT-3.5 on Schema-Guided Dialogue. Its released files reproduce those figures (see the paper half below).</p>
      <h2 class="kicker">Our no-graph control, 13 SGD domains</h2>
      ${cite(d, "C1")}
      ${cite(d, "C3")}
      <p><a class="action" href="#bench">Open the domain bench</a></p>
    </div>
    <div class="lead-figure">
      <p class="fig-label">Saved example from the bench</p>
      ${ruleSquare(saved, "Saved example")}
      <p class="fig-note">Ballpoint row: graph applied. Graphite row: same samples, no graph. The tick marks the chosen set's mean size; the upright line marks the ground-truth mean size.</p>
    </div>
  </section>

  <div class="halves">
    <section class="half" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: TOD-Flow on Schema-Guided Dialogue</h2>
      <h3>What it set out to do</h3>
      <p>Predict the dialogue acts of the next system turn in task-oriented dialogue, and make those predictions follow the structure of the task, such as asking for a date before booking.</p>
      <h3>Its method, in plain terms</h3>
      <p>From annotated dialogues it infers a graph of conditions: which acts can happen, which should happen and which should not, given the acts so far. A language model samples several candidate act sets for the next turn. The graph repairs each candidate, adding acts that should happen and dropping acts that are not allowed. The Compliance rule then keeps the largest repaired set.</p>
      <h3>What we reproduced, all 24 SGD domains, released outputs</h3>
      ${cite(d, "C9")}
      ${cite(d, "C10")}
      <p>How close: the replay matches the paper's reported SGD figures to the reported precision. No model was run; every value is rescored from the authors' released samples and graphs.</p>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: a no-graph size control, 13 SGD domains</h2>
      <h3>The extension</h3>
      <p>The same ranking rule on the same samples, with the graph removed: C keeps the largest raw sample and D pools all raw samples. If the graph is what makes ranking pay off, A minus B should exceed C minus D.</p>
      <h3>Primary result, mean over both base models</h3>
      ${cite(d, "C1")}
      ${cite(d, "C2")}
      ${cite(d, "C3")}
      ${cite(d, "C4")}
      ${cite(d, "C5")}
      <h3>FLAN-T5-xxl, 13 SGD domains</h3>
      ${cite(d, "C6")}
      <h3>GPT-3.5, 13 SGD domains</h3>
      ${cite(d, "C7")}
      <h3>Chosen set sizes, 13 SGD domains, both base models</h3>
      ${cite(d, "C8")}
      <h3>How this differs from the paper's setup</h3>
      ${cite(d, "C13")}
    </section>
  </div>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Domain bench: one SGD domain and base model</h2>
    <p class="bench-note">Pick a domain and a base model to read its four ranking rules, compare it against a second domain, and export the record. Values come from the validated extension output.</p>
    <div class="bench-grid">
      <div class="bench-controls">
        <fieldset class="models">
          <legend>Base model</legend>
          ${Object.entries(MODELS).map(([k, v]) => `<button type="button" data-model="${k}" aria-pressed="false">${v}</button>`).join("")}
        </fieldset>
        <fieldset class="domains">
          <legend>Domain</legend>
          <div class="domain-list">${d.cohort.map((dom) => `<button type="button" class="mono" data-domain="${esc(dom)}" aria-pressed="false">${esc(dom)}</button>`).join("")}</div>
        </fieldset>
        <div class="play">
          <button id="play" type="button">Step through the domains</button>
          <button id="pause" type="button">Pause</button>
          <p id="playstate" class="muted" aria-live="polite">paused</p>
        </div>
      </div>
      <div class="bench-main">
        <h3 id="cell-title" class="cell-title" aria-live="polite"></h3>
        <div id="cell-square"></div>
        <h3>Evidence sheet</h3>
        <dl id="evidence" class="pair-list"></dl>
        <h3><label for="compare">Compare with another domain, same base model</label></h3>
        <select id="compare">${d.cohort.map((dom) => `<option value="${esc(dom)}">${esc(dom)}</option>`).join("")}</select>
        <div class="scroll-region" role="region" aria-label="Comparison table" tabindex="0"><table id="compare-table" class="compare"></table></div>
        <p><button id="export" type="button" class="primary">Export this comparison (JSON)</button></p>
        <p class="muted">The file carries the package version, the data sha256 and claim ids. <span class="mono">website/tools/check_export.py</span> checks it against the bundled data.</p>
      </div>
    </div>
  </section>

  <section class="measured" aria-labelledby="chart-h">
    <h2 id="chart-h">Per-domain interaction, 13 SGD evaluation domains, both base models</h2>
    ${chart(d)}
    ${cite(d, "C1")}
  </section>

  <section class="disclosures" aria-labelledby="more-h">
    <h2 id="more-h">Methods, checks, limits and sources</h2>
    <details><summary>Methods: the four rules and the interaction</summary>
      <p>A, Compliance with graph: repair each sample with the graph, keep the largest repaired set. B, Uniform with graph: F1 pooled over all repaired samples. C, Size-only without graph: keep the largest raw sample. D, Uniform without graph: F1 pooled over all raw samples. The interaction per domain is (A minus B) minus (C minus D), averaged over the two base models. The protocol and code were sealed before the run.</p>
    </details>
    <details><summary>Checks: separate validator and clean rerun</summary>
      ${cite(d, "C11")}
      ${cite(d, "C12")}
    </details>
    <details><summary>Limits and what is unrun</summary>
      ${cite(d, "C13")}
      ${cite(d, "C14")}
      <p>Only SGD domains are covered, and the per-model results are secondary and were not powered.</p>
    </details>
    <details><summary>Evidence and sources</summary>
      <p>Paper: arXiv 2312.04668v1. Code: github.com/srsohn/TOD-Flow at commit 466550f. Released samples and graphs from the authors' download links, hashed in SOURCES.md. Result files: results/extension/summary.json, results/extension/progress.jsonl, results/extension-validation.json, results/rerun.json.</p>
      <p class="muted">Data sha256 <span class="mono">${esc(d.data_sha256)}</span>, package version <span class="mono">${esc(d.package_version)}</span></p>
    </details>
    <details><summary>Licenses</summary>
      <p>SGD dialogues: CC BY-SA 4.0. The TOD-Flow code has no license file, so none of it is redistributed here; the analysis code was written separately. Design review method: Unslop by Damir Sokolovsky, CC BY 4.0.</p>
    </details>
  </section>`;

  const sel = document.querySelector<HTMLSelectElement>("#compare")!;
  const update = () => {
    const c = findCell(d, state.domain, state.model);
    const title = document.querySelector<HTMLElement>("#cell-title")!;
    const sq = document.querySelector<HTMLElement>("#cell-square")!;
    document.querySelectorAll<HTMLButtonElement>("[data-domain]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.domain === state.domain)));
    document.querySelectorAll<HTMLButtonElement>("[data-model]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.model === state.model)));
    sel.value = state.compare;
    if (!c) { title.textContent = `${state.domain}, ${MODELS[state.model]}: no run`; sq.innerHTML = ""; return; }
    title.textContent = `${state.domain}, ${MODELS[state.model]}`;
    sq.innerHTML = ruleSquare(c, "Selected cell");
    document.querySelector("#evidence")!.innerHTML = [
      ["System turns scored", String(c.n_turns)],
      ["Graph-based gain, A minus B", sgn4(c.compliance - c.uniform_graph)],
      ["Graph-free gain, C minus D", sgn4(c.size_only - c.uniform_raw)],
      ["Interaction", sgn4(c.interaction)],
      ["Source", "results/extension/progress.jsonl, validated"],
    ].map(([k, v]) => `<dt>${k}</dt><dd class="num">${esc(v)}</dd>`).join("");
    const o = findCell(d, state.compare, state.model);
    const rows: [string, (x: Cell) => string][] = [
      ["A Compliance, graph", (x) => f3(x.compliance)], ["B Uniform, graph", (x) => f3(x.uniform_graph)],
      ["C Size-only, no graph", (x) => f3(x.size_only)], ["D Uniform, no graph", (x) => f3(x.uniform_raw)],
      ["Interaction", (x) => sgn4(x.interaction)],
    ];
    document.querySelector("#compare-table")!.innerHTML = `<caption>${esc(MODELS[state.model])}, F1 per rule</caption>
      <thead><tr><th scope="col">Rule</th><th scope="col" class="mono">${esc(c.domain)}</th><th scope="col" class="mono">${esc(state.compare)}</th></tr></thead>
      <tbody>${rows.map(([k, fn]) => `<tr><th scope="row">${k}</th><td class="num">${fn(c)}</td><td class="num">${o ? fn(o) : "no run"}</td></tr>`).join("")}</tbody>`;
    writePrefs(PREFS_KEY, state);
  };

  document.querySelectorAll<HTMLButtonElement>("[data-domain]").forEach((b) => b.addEventListener("click", () => { state.domain = b.dataset.domain!; update(); }));
  document.querySelectorAll<HTMLButtonElement>("[data-model]").forEach((b) => b.addEventListener("click", () => { state.model = b.dataset.model!; update(); }));
  sel.addEventListener("change", () => { state.compare = sel.value; update(); });

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  if (reducedMotion.matches) { playBtn.hidden = true; pauseBtn.hidden = true; playState.hidden = true; }
  playback = new Playback(d.cohort.length, 900, (i) => { state.domain = d.cohort[i]; update(); }, (s) => { playState.textContent = s; });
  playBtn.addEventListener("click", () => { if (playState.textContent === "done") playback!.jump(0); playback!.play(); });
  pauseBtn.addEventListener("click", () => playback!.pause());

  document.querySelector("#export")!.addEventListener("click", () => {
    const c = findCell(d, state.domain, state.model);
    const o = findCell(d, state.compare, state.model);
    const claimIds = ["C1", state.model === "gpt-turbo" ? "C7" : "C6"];
    downloadJson(`tod-flow-${state.domain}-vs-${state.compare}-${state.model}.json`, { selected: c ?? null, compared: o ?? null }, d, claimIds);
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cells) || !Array.isArray(data.cohort) || !data.primary) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("loaded");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
