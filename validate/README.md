# validate

- `validate_extension.py [run_name] [record_name]`: recomputes the primary result from raw outputs without importing any producing script, checks cohort, pairing, seal hashes and receipts, and plants 7 corruptions that must be rejected. Writes results/<record_name>-validation.json and refuses to overwrite.
- `compare_rerun.py <first_run> <rerun> <command>`: compares a clean rerun to the first run within 1e-6 relative.
