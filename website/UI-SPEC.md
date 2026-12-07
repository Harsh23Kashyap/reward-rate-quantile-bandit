# UI spec: reward-rate quantile study

## Audience and job

A reader who knows reinforcement learning, often the paper's authors or a reviewer, who wants to see in under a minute what the paper showed in its contextual bandit, what we reproduced at reduced scale, and what happened when the 95th-percentile reward-rate estimate in NPG-NIW was replaced with the posterior mean. The job of the application: pick one of the 30 paired evaluation seeds, read both arms' measurements for that seed, compare it with a second seed, and export the comparison as a record a bundled checker accepts.

## Direction

- Product: a study page that shows how the choice of reward-rate estimate moves NPG-NIW's estimate and its regret, seed by seed.
- Character: measured, ruled, a little mechanical.
- World: a strip-chart recorder. Gridded chart paper, two pens tracing a quantity around a reference line, and a highlighter mark where the operator flagged a reading. The quantity here is the reward-rate estimate rho_hat against the true optimal rate rho*.
- Moments: the recorder strip for one saved seed on the first screen (both pens, one above rho*, one below), and the 30-seed paired-difference chart in the bench.
- Signature: the rho* reference line drawn as a solid rule with the two estimates as pen ticks either side of it. It appears on the first-screen strip and as the zero line of the bench chart.

## Type pairing

American Typewriter headings (the recorder's printed labels), Charter body text, Menlo for seeds, figures and evidence paths. All system stacks, no web fonts. Headings at weight 400 to 500, sentence case, no tracked uppercase.

## Palette with contrast

Neutral ramp tinted slightly warm, like recorder paper. Light: page #f7f6f0, raised #ffffff, ink #1c1d17, secondary #4a4b42, muted #5e5f55, hairline rgba of the ink at 10%. Dark: page #15160f, raised #1f2018, ink #eeeee6, secondary #c3c4b8, muted #a6a79b. Accent is a highlighter yellow-green, #ccee00, used only as a fill behind the selected seed and its chart mark, with ink text on top (contrast declared in palette.json). The two pens: control (95th percentile) in a dark blue-grey #33506b, treatment (posterior mean) in a brown #7a4a1e; in dark mode #9fbad3 and #d9a877. Both pens are also told apart by shape (filled versus open marks) and by labels, never colour alone. Every pair is in palette.json and checked by `prt contrast`.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48. Page edge 24 on phone, 32 on desktop. Group gaps 24, inner gaps 8 to 12. Max text measure about 68 characters.

## Layout archetype

Strip-chart recorder log split: question, paper result and our finding beside one saved seed's recorder strip of the reward-rate bias under both estimates; then the paper half beside our half under setting-named headings; then a seed bench with seed picker, evidence sheet, compare picker, step-through and export around one 30-seed paired-difference chart; then closed disclosures. Columns collapse to one at narrow widths and at 200% and 250% text.

## Signature visualisation

Recorder strip: a horizontal band with grid lines, a solid rho* rule at its centre, and two labelled pen marks at the seed's late-phase bias for each arm (rho_hat minus rho*, averaged over steps 20,000 to 30,000). The bench chart is a dot strip of the 30 paired differences in final regret (posterior mean minus 95th percentile), with zero as the rho*-style rule, sorted by seed, the selected seed highlighted with the accent and the compare seed ringed.

## Control states

Buttons and selects: rest (hairline border, raised surface), hover (surface one step darker), focus (3px ink outline, 2px offset), pressed (aria-pressed and filled ink), disabled (muted text, no pointer). Loading uses aria-busy on the status line; failure shows an explained message and a Retry button.

## Motion

One user-started step-through that walks the 30 seeds at 700 ms each, finite, pausable and reset-able. It pauses on a hidden tab. With reduced motion the play control is hidden and the step buttons remain. No hover scaling, no entrance animation.

## Copy tone

Plain and specific. Every number has its denominator and comes from claims.json or from the validated per-seed results projected into data.json. The reduced-baseline mean ordering sits in the study section and is described as a difference in setup.

## References used

1. Strip-chart recorder paper (gridded rolls with a reference line and pen traces): set the world, the grid in the strip, and the two-pen idea.
2. Unslop signs list by Damir Sokolovsky (CC BY 4.0): ruled out gradients, glows, tracked uppercase labels and pill badges; set one accent used once or twice per screen.
3. The paper's Figure 10 regret curves: told us to keep the comparison to NPG-NIW against itself and to name the setting (E1, K = 5) in each heading.
4. The /ui skill's type and spacing scale: set the 1.25 type ratio and the 4px spacing steps.
