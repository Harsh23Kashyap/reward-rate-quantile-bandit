# Study site

Static site for the reward-rate quantile study. `build/project_data.py` writes `public/data.json` from the validated run in `results/extension/run1/` and stops if the validation did not pass or an input changed. `build/check_projection.py` compares every projected field back to `claims.json` and `trials.json`. `tools/check_export.py <file>` checks an exported seed comparison against the data file and the claims.

Setup: `npm install`, `npm run build`, `npm run check`. QA: `cd ../../toolkit/qa && node qa.mjs <package>`.
