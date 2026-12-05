# Unslop review

Method: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e, references/signs.md. Screenshots looked at: qa/screenshots/desktop-home.png (first QA run), qa/screenshots/tablet-text-200.png and qa/screenshots/phone-text-250.png (second QA run). 3 screenshots opened in total.

## Direction
- Product: a reading of the TOD-Flow paper and one no-graph control, with a bench for the 26 domain-and-model cells
- Character: exact, patient, a little clerical
- World: a dialogue annotation sheet, paper-white with graphite rules and one blue ballpoint
- Moments: the rule square and the 13-domain interaction chart
- Signature: the rule square, graph row in ballpoint and no-graph row in graphite

## Signs checked, group by group
- Surfaces and color: no gradients, glows, blobs or glass. One accent (#3840f8 light, #a3a8ff dark) used for the graph row, the selected control, the per-domain mean mark and the primary action. Hairlines at 10% opacity. Found nothing to fix.
- Type: weights 400 and 500 only, sentence-case labels, no wide tracking, figures in Menlo with tabular figures, no italic. Found nothing to fix.
- Icons: no emoji and no icons; the site mark is a flat square outline in the accent. Found nothing to fix.
- Spacing: values on the 4px scale; sibling rule cells share one padding (12) and the square one padding (20). Found nothing to fix.
- Copy: no exclamation marks, no hype words, no trailing periods on labels or buttons; every change names its reference (A minus B, C minus D). Found nothing to fix.
- Components: no pills or badges; one main chart; the rule square is the only other data figure and is different in kind. Found one sign: the chart axis labels showed the padded data extremes (odd four-decimal values) instead of round steps. Fixed: ticks now fall on steps of 0.05.
- Landing and hero: asymmetric split, question and findings on the left, the saved rule square on the right, one primary action. Found nothing to fix.
- Visuals: no stock or decorative imagery. Found nothing to fix.
- Motion: only the user-started step-through; hidden under reduced motion; pauses on hidden tabs. Found nothing to fix.
- Template look: the ramp is tinted toward paper rather than flat grey, and the type is Charter with Avenir Next Condensed labels rather than a default sans. Found nothing to fix.

## Enlarged text
Tablet at 200% text: the rule square keeps its two columns plus row labels and reads cleanly; the paper half and our half stack into one column. Phone at 250% text: every section stacks into one column and the rule square drops to a single column; the QA check for squeezed columns passed on both.

## Result
1 sign found and fixed. QA was rerun after the fix.
