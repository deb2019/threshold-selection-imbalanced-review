# Experiments

Each folder is self-contained: scripts write their outputs next to themselves, so keep the files of a folder together. Per-case and per-model outputs (folders `cases/`, `results/`, `input_scores/`, `r2/`) are not tracked; they are provided as release assets (see the main README).

## `S1_S2_synthetic/` (S1 and S2)

| File | Purpose |
|---|---|
| `PROTOCOL.md` | Frozen protocol of the synthetic study (31 October 2026) |
| `run_study.py` | Generates the data, fits the 720 base models and 40 calibration models, evaluates all threshold rules (writes `cases/`) |
| `analyse.py` | Builds the summary tables, figures and `SYNTHETIC_REPORT.md` from `cases/` |
| `tolerance_sensitivity.py` | S2: post hoc tolerance analysis (`tolerance_*.csv`, `TOLERANCE_SENSITIVITY.md`) |
| `check_math.py` | 1,018 arithmetic, objective and odds checks of the threshold search and metrics |
| `all_evaluations.csv.gz` | All 369,120 core and label-corruption evaluation rows |
| `validation_overview.csv`, `validation_ranges.csv`, `per_fit_validation_summary.csv` | Selection-support results (Section 8.3) |
| `paired_training_regimes.csv`, `training_summary.csv` | Balancing after tuning (Section 8.2) |
| `overlap_summary.csv`, `scenario_summary.csv` | Geometry and overlap (Section 8.3.1) |
| `noise_summary.csv`, `bootstrap_summary.csv` | Label corruption and bootstrap aggregation (Section 8.7) |
| `constraint_summary.csv` | Empirical FPR constraint (Section 8.6) |
| `shift_evaluations.csv`, `shift_summary.csv`, `cost_summary.csv`, `density_oracle_diagnostic.csv` | Calibration and known-prior change (Section 8.5) |
| `verification.json`, `tolerance_verification.json`, `MANIFEST_SHA256.json`, `environment.json` | Verification records, checksums and software environment |

## `R0_real_score_models/` (R0)

| File | Purpose |
|---|---|
| `README.md` | Protocol: task definitions, endpoints, splits and learners |
| `pilot.py` | Loads the twelve source datasets and fits the 216 score models (writes `results/`) |
| `full_summary.py`, `summarise.py` | Summary tables and reports |
| `verify_results.py`, `check_threshold.py` | Recompute metrics from saved scores; threshold search check |
| `all_results.csv`, `paired_gains.csv`, `gain_summary.csv`, `dataset_summary.csv` | Default vs tuned results for the 216 models |
| `inventory/` | Per-task source file, endpoint, split, counts and excluded columns |
| `source_checksums.json`, `verification.json`, `*_run.log` | Source checksums, verification and run logs |

## `R1_R2_real_extension/` (R1 and R2)

| File | Purpose |
|---|---|
| `PROTOCOL.md` | Protocol of the real-data extension |
| `real_extension.py` | `--stage r1`: nested validation subsets and label corruption on the R0 scores; `--stage r2`: refits, calibration and target-prior analysis |
| `threshold_core.py`, `source_loader.py` | Shared threshold rules and data loader |
| `summarise_real.py` | Summary tables, figures, verification and `FULL_REPORT.md` |
| `r1_full.csv`, `r1_sensitivity.csv.gz`, `r1_noise.csv` | R1 records (full policies, validation subsets, corruption) |
| `r2_all_results.csv`, `r2_all_shift.csv`, `r2_all_fits.csv` | R2 records |
| `summary_*.csv` | Tables used in Sections 8.2 and 8.4–8.7 |
| `VERIFICATION.json`, `r1_verification.json`, `MANIFEST.json`, `environment_r*.json` | Verification records, checksums and software environment |

## `B1_broad_benchmark/` (B1)

| File | Purpose |
|---|---|
| `PROTOCOL.md` | Protocol of the 59-task benchmark |
| `datasets.json`, `dataset_audit.csv` | Task configuration: file path, target, excluded predictors, counts, family and SHA-256 checksum |
| `prepare.py` | Rebuilds `datasets.json` from the original category archives |
| `run_benchmark.py` | Splits, fits the 1,062 models and evaluates all rules (writes `results/`) |
| `reference_extension.py`, `threshold_core.py`, `source_loader.py` | Shared preprocessing, threshold rules and loader |
| `summarise.py` | Summary tables, figures, verification and `FULL_REPORT.md` |
| `all_results.csv`, `all_fits.csv`, `task_policy_means.csv` | All 11,682 policy evaluations, fit records and task means |
| `paired_tuning.csv`, `paired_balancing.csv`, `objective_summary.csv`, `constraint_summary.csv` | Tables used in Sections 8.1–8.2 |
| `domain_summary.csv`, `family_sensitivity.csv`, `descriptive_associations.csv`, `split_support.csv` | Domain, family and size/IR analyses (Section 8.1.1) |
| `VERIFICATION.json`, `archive_manifest.json`, `environment.json`, `audit.log` | Verification records, source manifest and software environment |
