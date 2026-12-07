# Unslop review

Checked against the signs list in unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at as images: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png (3 of 3 allowed).

## Signs found and fixed

- Visuals: in the first-screen recorder strip, the posterior-mean pen label ran past the right edge and was cut off. Moved both pens left so each label fits inside the strip.
- Visuals: the strip's bias readings sat only in SVG text, which shrinks with the strip at 200% and 250% text. Added both bias values to the label and value list under the strip, so the reading survives enlarged text.
- Motion and layout: the first QA run measured a layout shift of 0.23 on mobile because the page appeared only after the data loaded. Static text now renders at once, and the strip, sheet and chart reserve their space.
- Type: the heading squeezed into a narrow column at 250% text on a phone. Lowered the smallest heading size and the page edge padding.

## Signs checked and absent

- Surfaces and color: no gradients, glows, blobs or glass; one neutral ramp tinted warm; the accent appears twice on the first screen and once in the chart.
- Type: headings at weight 400, sentence case, no tracked uppercase labels, tabular mono figures in one format per measure.
- Icons: none used; no emoji.
- Copy: no greeting, no exclamation marks, no hype words; labels and buttons have no trailing periods.
- Components: one chart with two meaning colors (posterior mean better or worse) plus one highlight; no pills or badges.
- Motion: the only motion is the user-started step-through, which is finite, pausable and hidden under reduced motion.

## Template look

The direction comes from a strip-chart recorder: gridded paper, a reference rule for rho*, two pens either side of it. The same rule is the zero line of the bench chart.

## Result

QA after the fixes: 40 of 40 checks passed (qa/qa-report.json). Earlier reports are in qa/history.
