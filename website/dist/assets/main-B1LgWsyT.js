(function(){const a=document.createElement("link").relList;if(a&&a.supports&&a.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))r(o);new MutationObserver(o=>{for(const n of o)if(n.type==="childList")for(const i of n.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&r(i)}).observe(document,{childList:!0,subtree:!0});function t(o){const n={};return o.integrity&&(n.integrity=o.integrity),o.referrerPolicy&&(n.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?n.credentials="include":o.crossOrigin==="anonymous"?n.credentials="omit":n.credentials="same-origin",n}function r(o){if(o.ep)return;o.ep=!0;const n=t(o);fetch(o.href,n)}})();async function P(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const a=await e.json();if(a.schema!==1||!Array.isArray(a.claims))throw new Error("unexpected data shape");return a}function B(e,a){try{const t=localStorage.getItem(e);if(!t)return a;const r=JSON.parse(t);return typeof r=="object"&&r!==null?{...a,...r}:a}catch{return a}}function U(e,a){try{localStorage.setItem(e,JSON.stringify(a))}catch{}}function N(e,a,t,r){const o={schema:1,package_version:t.package_version,data_sha256:t.data_sha256,claim_ids:r,exported_at:new Date().toISOString(),...a},n=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(n),i.download=e,i.click(),URL.revokeObjectURL(i.href)}const E=window.matchMedia("(prefers-reduced-motion: reduce)");class I{constructor(a,t,r,o){this.steps=a,this.intervalMs=t,this.onStep=r,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(E.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(a){this.step=Math.max(0,Math.min(a,this.steps-1)),this.onStep(this.step)}stop(a){window.clearInterval(this.timer),this.timer=void 0,this.onState(a)}}const T="study-104-bench",S={"gpt-turbo":"GPT-3.5","flan-t5-xxl":"FLAN-T5-xxl"},x={domain:"Buses_1",model:"gpt-turbo"},y=document.querySelector("#status"),q=document.querySelector("#error"),D=document.querySelector("#app"),p=e=>e.replace(/[&<>"]/g,a=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[a]),m=e=>e.toFixed(3),$=e=>(e>=0?"+":"−")+Math.abs(e).toFixed(4);function R(e,a){const t=e.claims.find(r=>r.id===a);if(!t)throw new Error(`claim ${a} missing`);return t.text}const d=(e,a)=>`<p class="claim" data-claim="${a}">${p(R(e,a))} <span class="cid">${a}</span></p>`;function b(e,a,t){return e.cells.find(r=>r.domain===a&&r.model===t)}function j(e,a){const t=[{key:"A",name:"Compliance",row:"With graph",col:"Largest set",f1:e.compliance,size:e.size_compliance,ink:"ink"},{key:"B",name:"Uniform",row:"With graph",col:"Uniform pooling",f1:e.uniform_graph,size:e.size_uniform_graph,ink:"ink"},{key:"C",name:"Size-only",row:"No graph",col:"Largest set",f1:e.size_only,size:e.size_size_only,ink:"lead"},{key:"D",name:"Uniform",row:"No graph",col:"Uniform pooling",f1:e.uniform_raw,size:e.size_uniform_raw,ink:"lead"}],r=3,o=t.map(i=>{const u=e.gt_size/r*100,g=Math.min(i.size,r)/r*100;return`<div class="rule rule-${i.ink}" data-rule="${i.key}">
      <p class="rule-head"><span class="rule-key">${i.key}</span> ${i.name}</p>
      <p class="rule-f1"><span class="num">${m(i.f1)}</span> <span class="unit">F1</span></p>
      <svg class="bar" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect class="bar-bg" x="0" y="0" width="100" height="8"/><rect class="bar-fill" x="0" y="0" width="${(i.f1*100).toFixed(2)}" height="8"/></svg>
      <svg class="size" viewBox="0 0 100 14" preserveAspectRatio="none" aria-hidden="true" focusable="false"><line class="size-axis" x1="0" y1="7" x2="100" y2="7"/><line class="size-gt" x1="${u.toFixed(2)}" y1="0" x2="${u.toFixed(2)}" y2="14"/><rect class="size-tick" x="${(g-1.2).toFixed(2)}" y="2" width="2.4" height="10"/></svg>
      <p class="rule-size">chosen set <span class="num">${m(i.size)}</span> acts, ground truth <span class="num">${m(e.gt_size)}</span></p>
    </div>`}),n=`${a}: A ${m(e.compliance)}, B ${m(e.uniform_graph)}, C ${m(e.size_only)}, D ${m(e.uniform_raw)} F1; interaction ${$(e.interaction)}`;return`<figure class="square" aria-label="${p(n)}">
    <figcaption><span class="mono">${p(e.domain)}</span>, ${S[e.model]}, <span class="num">${e.n_turns}</span> system turns</figcaption>
    <div class="square-axes" aria-hidden="true"><span></span><span>Largest set</span><span>Uniform pooling</span></div>
    <div class="square-body">
      <p class="row-label" aria-hidden="true">With graph</p>${o[0]}${o[1]}
      <p class="row-label" aria-hidden="true">No graph</p>${o[2]}${o[3]}
    </div>
    <p class="square-foot">Interaction (A minus B) minus (C minus D): <span class="num strong">${$(e.interaction)}</span></p>
  </figure>`}function H(e){const a=e.cells.map(c=>c.interaction),t=Math.min(...a,e.primary.ci95_t[0])-.01,r=Math.max(...a,e.primary.ci95_t[1])+.01,o=640,n=28,i=28,u=132,g=16,s=i+e.cohort.length*n+28,h=c=>u+(c-t)/(r-t)*(o-u-g),v=`<rect class="ci" x="${h(e.primary.ci95_t[0]).toFixed(1)}" y="${i-8}" width="${(h(e.primary.ci95_t[1])-h(e.primary.ci95_t[0])).toFixed(1)}" height="${e.cohort.length*n+8}"/>`,k=`<line class="zero" x1="${h(0).toFixed(1)}" y1="${i-12}" x2="${h(0).toFixed(1)}" y2="${s-24}"/>`,L=e.cohort.map((c,C)=>{const f=i+C*n+n/2,A=b(e,c,"gpt-turbo"),F=b(e,c,"flan-t5-xxl"),z=e.per_domain_interaction[C],G=[A?`<circle class="m-gpt" cx="${h(A.interaction).toFixed(1)}" cy="${f}" r="5"/>`:"",F?`<rect class="m-flan" x="${(h(F.interaction)-4.5).toFixed(1)}" y="${f-4.5}" width="9" height="9"/>`:"",`<line class="m-mean" x1="${h(z).toFixed(1)}" y1="${f-9}" x2="${h(z).toFixed(1)}" y2="${f+9}"/>`].join("");return`<g><text class="lab" x="${u-10}" y="${f+4}" text-anchor="end">${p(c)}</text><line class="row" x1="${u}" y1="${f}" x2="${o-g}" y2="${f}"/>${G}</g>`}).join(""),l=[];for(let c=Math.ceil(t/.05)*.05;c<=r+1e-9;c+=.05)l.push(Math.round(c*100)/100);const w=l.map(c=>`<text class="tick" x="${h(c).toFixed(1)}" y="${s-8}" text-anchor="middle">${c===0?"0":(c<0?"−":"+")+Math.abs(c).toFixed(2)}</text>`).join(""),M=e.cohort.map((c,C)=>`${c} ${$(e.per_domain_interaction[C])}`).join("; ");return`<div class="scroll-region" role="region" aria-label="Per-domain interaction chart, scrolls sideways" tabindex="0">
    <svg class="chart" viewBox="0 0 ${o} ${s}" width="${o}" height="${s}" role="img" aria-labelledby="chart-title chart-desc">
      <title id="chart-title">Per-domain interaction on the 13 SGD evaluation domains</title>
      <desc id="chart-desc">Mean over both base models per domain: ${p(M)}</desc>
      ${v}${k}${L}${w}
    </svg></div>
    <ul class="legend">
      <li><span class="key key-mean" aria-hidden="true"></span>Per-domain mean over both base models</li>
      <li><span class="key key-gpt" aria-hidden="true"></span>GPT-3.5</li>
      <li><span class="key key-flan" aria-hidden="true"></span>FLAN-T5-xxl</li>
      <li><span class="key key-ci" aria-hidden="true"></span>95% t interval of the mean over domains</li>
    </ul>`}let _;function W(e){const a=B(T,{domain:x.domain,model:x.model,compare:"Hotels_1"}),t={domain:e.cohort.includes(String(a.domain))?String(a.domain):x.domain,model:String(a.model)in S?String(a.model):x.model,compare:e.cohort.includes(String(a.compare))?String(a.compare):"Hotels_1"},r=b(e,x.domain,x.model);D.innerHTML=`
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Do graphs help TOD-Flow choose better dialogue actions?</h1>
      <p class="dek">TOD-Flow learns which dialogue acts may follow which, uses that graph to repair the act sets a language model samples for the next system turn, and then keeps the largest repaired set. We asked whether keeping the largest set helps just as much when no graph is applied.</p>
      <h2 class="kicker">What the paper reports, SGD</h2>
      <p>With graph repair and Compliance ranking, the paper reports next-act F1 of 83.1 for FLAN-T5-xxl and 89.2 for GPT-3.5 on Schema-Guided Dialogue. Its released files reproduce those figures (see the paper half below).</p>
      <h2 class="kicker">Our no-graph control, 13 SGD domains</h2>
      ${d(e,"C1")}
      ${d(e,"C3")}
      <p><a class="action" href="#bench">Open the domain bench</a></p>
    </div>
    <div class="lead-figure">
      <p class="fig-label">Saved example from the bench</p>
      ${j(r,"Saved example")}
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
      ${d(e,"C9")}
      ${d(e,"C10")}
      <p>How close: the replay matches the paper's reported SGD figures to the reported precision. No model was run; every value is rescored from the authors' released samples and graphs.</p>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: a no-graph size control, 13 SGD domains</h2>
      <h3>The extension</h3>
      <p>The same ranking rule on the same samples, with the graph removed: C keeps the largest raw sample and D pools all raw samples. If the graph is what makes ranking pay off, A minus B should exceed C minus D.</p>
      <h3>Primary result, mean over both base models</h3>
      ${d(e,"C1")}
      ${d(e,"C2")}
      ${d(e,"C3")}
      ${d(e,"C4")}
      ${d(e,"C5")}
      <h3>FLAN-T5-xxl, 13 SGD domains</h3>
      ${d(e,"C6")}
      <h3>GPT-3.5, 13 SGD domains</h3>
      ${d(e,"C7")}
      <h3>Chosen set sizes, 13 SGD domains, both base models</h3>
      ${d(e,"C8")}
      <h3>How this differs from the paper's setup</h3>
      ${d(e,"C13")}
    </section>
  </div>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Domain bench: one SGD domain and base model</h2>
    <p class="bench-note">Pick a domain and a base model to read its four ranking rules, compare it against a second domain, and export the record. Values come from the validated extension output.</p>
    <div class="bench-grid">
      <div class="bench-controls">
        <fieldset class="models">
          <legend>Base model</legend>
          ${Object.entries(S).map(([s,h])=>`<button type="button" data-model="${s}" aria-pressed="false">${h}</button>`).join("")}
        </fieldset>
        <fieldset class="domains">
          <legend>Domain</legend>
          <div class="domain-list">${e.cohort.map(s=>`<button type="button" class="mono" data-domain="${p(s)}" aria-pressed="false">${p(s)}</button>`).join("")}</div>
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
        <select id="compare">${e.cohort.map(s=>`<option value="${p(s)}">${p(s)}</option>`).join("")}</select>
        <div class="scroll-region" role="region" aria-label="Comparison table" tabindex="0"><table id="compare-table" class="compare"></table></div>
        <p><button id="export" type="button" class="primary">Export this comparison (JSON)</button></p>
        <p class="muted">The file carries the package version, the data sha256 and claim ids. <span class="mono">website/tools/check_export.py</span> checks it against the bundled data.</p>
      </div>
    </div>
  </section>

  <section class="measured" aria-labelledby="chart-h">
    <h2 id="chart-h">Per-domain interaction, 13 SGD evaluation domains, both base models</h2>
    ${H(e)}
    ${d(e,"C1")}
  </section>

  <section class="disclosures" aria-labelledby="more-h">
    <h2 id="more-h">Methods, checks, limits and sources</h2>
    <details><summary>Methods: the four rules and the interaction</summary>
      <p>A, Compliance with graph: repair each sample with the graph, keep the largest repaired set. B, Uniform with graph: F1 pooled over all repaired samples. C, Size-only without graph: keep the largest raw sample. D, Uniform without graph: F1 pooled over all raw samples. The interaction per domain is (A minus B) minus (C minus D), averaged over the two base models. The protocol and code were sealed before the run.</p>
    </details>
    <details><summary>Checks: separate validator and clean rerun</summary>
      ${d(e,"C11")}
      ${d(e,"C12")}
    </details>
    <details><summary>Limits and what is unrun</summary>
      ${d(e,"C13")}
      ${d(e,"C14")}
      <p>Only SGD domains are covered, and the per-model results are secondary and were not powered.</p>
    </details>
    <details><summary>Evidence and sources</summary>
      <p>Paper: arXiv 2312.04668v1. Code: github.com/srsohn/TOD-Flow at commit 466550f. Released samples and graphs from the authors' download links, hashed in SOURCES.md. Result files: results/extension/summary.json, results/extension/progress.jsonl, results/extension-validation.json, results/rerun.json.</p>
      <p class="muted">Data sha256 <span class="mono">${p(e.data_sha256)}</span>, package version <span class="mono">${p(e.package_version)}</span></p>
    </details>
    <details><summary>Licenses</summary>
      <p>SGD dialogues: CC BY-SA 4.0. The TOD-Flow code has no license file, so none of it is redistributed here; the analysis code was written separately. Design review method: Unslop by Damir Sokolovsky, CC BY 4.0.</p>
    </details>
  </section>`;const o=document.querySelector("#compare"),n=()=>{const s=b(e,t.domain,t.model),h=document.querySelector("#cell-title"),v=document.querySelector("#cell-square");if(document.querySelectorAll("[data-domain]").forEach(l=>l.setAttribute("aria-pressed",String(l.dataset.domain===t.domain))),document.querySelectorAll("[data-model]").forEach(l=>l.setAttribute("aria-pressed",String(l.dataset.model===t.model))),o.value=t.compare,!s){h.textContent=`${t.domain}, ${S[t.model]}: no run`,v.innerHTML="";return}h.textContent=`${t.domain}, ${S[t.model]}`,v.innerHTML=j(s,"Selected cell"),document.querySelector("#evidence").innerHTML=[["System turns scored",String(s.n_turns)],["Graph-based gain, A minus B",$(s.compliance-s.uniform_graph)],["Graph-free gain, C minus D",$(s.size_only-s.uniform_raw)],["Interaction",$(s.interaction)],["Source","results/extension/progress.jsonl, validated"]].map(([l,w])=>`<dt>${l}</dt><dd class="num">${p(w)}</dd>`).join("");const k=b(e,t.compare,t.model),L=[["A Compliance, graph",l=>m(l.compliance)],["B Uniform, graph",l=>m(l.uniform_graph)],["C Size-only, no graph",l=>m(l.size_only)],["D Uniform, no graph",l=>m(l.uniform_raw)],["Interaction",l=>$(l.interaction)]];document.querySelector("#compare-table").innerHTML=`<caption>${p(S[t.model])}, F1 per rule</caption>
      <thead><tr><th scope="col">Rule</th><th scope="col" class="mono">${p(s.domain)}</th><th scope="col" class="mono">${p(t.compare)}</th></tr></thead>
      <tbody>${L.map(([l,w])=>`<tr><th scope="row">${l}</th><td class="num">${w(s)}</td><td class="num">${k?w(k):"no run"}</td></tr>`).join("")}</tbody>`,U(T,t)};document.querySelectorAll("[data-domain]").forEach(s=>s.addEventListener("click",()=>{t.domain=s.dataset.domain,n()})),document.querySelectorAll("[data-model]").forEach(s=>s.addEventListener("click",()=>{t.model=s.dataset.model,n()})),o.addEventListener("change",()=>{t.compare=o.value,n()});const i=document.querySelector("#play"),u=document.querySelector("#pause"),g=document.querySelector("#playstate");E.matches&&(i.hidden=!0,u.hidden=!0,g.hidden=!0),_=new I(e.cohort.length,900,s=>{t.domain=e.cohort[s],n()},s=>{g.textContent=s}),i.addEventListener("click",()=>{g.textContent==="done"&&_.jump(0),_.play()}),u.addEventListener("click",()=>_.pause()),document.querySelector("#export").addEventListener("click",()=>{const s=b(e,t.domain,t.model),h=b(e,t.compare,t.model),v=["C1",t.model==="gpt-turbo"?"C7":"C6"];N(`tod-flow-${t.domain}-vs-${t.compare}-${t.model}.json`,{selected:s??null,compared:h??null},e,v)}),n()}async function O(){y.setAttribute("aria-busy","true"),y.textContent="Loading saved results",q.hidden=!0,D.hidden=!0;try{const e=await P();if(!Array.isArray(e.cells)||!Array.isArray(e.cohort)||!e.primary)throw new Error("unexpected data shape");W(e),D.hidden=!1,D.setAttribute("data-ready",""),y.setAttribute("aria-busy","false"),y.textContent="Saved results loaded",y.classList.add("loaded")}catch{y.setAttribute("aria-busy","false"),y.textContent="",q.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{O()});O();
