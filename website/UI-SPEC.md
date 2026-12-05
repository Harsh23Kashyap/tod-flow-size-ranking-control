# UI spec: does largest-set ranking in TOD-Flow need the graphs?

## Audience and job
A dialogue-systems researcher, or the paper's own group, who has 3 minutes. They should leave knowing what TOD-Flow claims, that its SGD numbers reproduce from the released files, and what the no-graph control showed. The working part lets them pick one SGD domain and one base model, read the four ranking rules side by side, compare against a second domain and export the record.

## Direction
- Product: a reading of one paper and one control study, with a bench for the 26 domain-and-model cells.
- Character: exact, patient, a little clerical.
- World: a dialogue annotation sheet. Annotators mark dialogue acts on printed turn sheets in ballpoint, and tick boxes in a grid. Paper-white sheet, graphite rules, one blue ballpoint.
- Moments: the rule square for the selected cell, and the 13-domain interaction chart.
- Signature: the rule square. Four ranking rules for one domain and model sit in a two-by-two grid (rows: with graph, no graph; columns: largest set, uniform pooling). Each cell holds an F1 bar and a tick for the chosen set size against a ground-truth size line. Ballpoint blue marks the graph row; graphite marks the no-graph row.

## Type pairing
Charter for headings and text (system serif stack: Charter, Iowan Old Style, Georgia). Avenir Next Condensed for labels and controls (fallback Avenir Next, Helvetica Neue). Menlo for act names, domain ids and figures, with tabular figures. Weights 400 and 500 only.

## Palette and contrast
Neutral ramp tinted toward paper. Light: sheet #f7f6f1, raised #ffffff, text #1b1c21, secondary #45474f, muted #5d5f68, hairline rgba(27,28,33,0.10), accent ballpoint #3840f8. Dark: sheet #15161b, raised #1d1e24, text #ecebe5, secondary #c3c2bc, muted #a9a8a2, accent #a3a8ff. Every text and line pair is in palette.json and checked by `prt contrast` (4.5 to 1 for text, 3 to 1 for UI lines).

## Spacing
4px grid. Steps 4, 8, 12, 16, 24, 32, 48. Card padding 20, page edge 24 (16 on phones). Gaps inside a group smaller than between groups.

## Layout archetype
Dialogue annotation sheet split. First screen: question, paper result and our finding with denominators on the left; the saved example (one real cell, Buses_1 with GPT-3.5) as a rule square on the right, with one action (open the bench). Below: the paper half beside our half, each under a heading that names its setting. Then the domain bench (domain list, model switch, rule square, evidence sheet, compare picker, export). Then the one measured chart. Then closed disclosures: methods, reproduction, limits, evidence and sources, licenses.

## Signature visualisation
The rule square, drawn in inline SVG from data.json. The one measured chart is a 13-row strip: per-domain interaction for each base model as two marks on a shared axis with zero rule, the per-domain mean as the accent mark, and the 95% t interval of the mean as a band.

## Control states
Buttons and the domain list: rest (hairline border), hover (surface step), focus (3px outline in text colour), pressed or selected (aria-pressed, accent underline and accent text). Disabled is not used. Loading uses aria-busy on the status line; the error box explains the failure and carries Retry.

## Motion
One user-started, finite step-through on the bench: "Step through the 13 domains" walks the selection one domain at a time, 900 ms each, stops at the last, pauses on hidden tabs, and is hidden under reduced motion (the static bench shows every domain anyway).

## Copy tone
Plain, specific, sentence case, no exclamation marks, no trailing periods on labels. Every number in prose comes from claims.json text; the bench reads its per-cell values from the validated progress.jsonl projection that build/check_projection.py compares back field by field.

## References and the decision each informed
1. SGD dialogue annotation conventions (Rastogi et al., Schema-Guided Dialogue): the paper-sheet world and act names set in mono.
2. Unslop by Damir Sokolovsky (CC BY 4.0), signs.md: one accent, quiet chrome, no gradients, sentence-case labels.
3. The TOD-Flow paper's Table 2 layout (arXiv 2312.04668v1): rules compared in a grid, which became the two-by-two rule square.
4. The site starter's base.css: stack-grid and pair-list so the layout holds at 200% and 250% text.
