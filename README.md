# Threshold Selection for Imbalanced Binary Classification

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24631574.svg)](https://doi.org/10.5281/zenodo.24631574)

Code, configuration and result records for the review article

> D. Roy, A. Roy and U. Roy, *Threshold Selection for Imbalanced Binary Classification: A Methodological Review with Synthetic and Real-Data Illustrations*, manuscript under review (2026).

The article organises decision-threshold selection methods by decision objective, selection mechanism, score requirement, granularity, adaptation setting and guarantee type, and illustrates the framework with controlled simulations and real-data experiments. This repository contains the code, protocols, summary result tables and verification records of the empirical part.

## Experimental layers

| Layer | Folder | Paper sections | Description | Units |
|---|---|---|---|---|
| S1 | `experiments/S1_S2_synthetic` | 7.2–7.4; 8.3, 8.5–8.7 | Controlled synthetic factorial (linear and bimodal Gaussian geometries, separation, IR, training size): selection support, label corruption, calibration and known-prior change | 720 base fits + 40 calibration fits |
| S2 | `experiments/S1_S2_synthetic` | 7.4.1; 8.4 | Post hoc tolerance analysis of saved exact-F1 outcomes; no new fitting | 36,000 saved rows |
| R0 | `experiments/R0_real_score_models` | 7.5.1 | Fits the 216 real-data score models (12 tasks × 3 seeds × 2 learners × 3 regimes) reused by R1 | 216 fits |
| R1 | `experiments/R1_R2_real_extension` | 7.5; 8.4, 8.6–8.7 | Nested validation subsets and injected label corruption on the R0 scores | 2,376 + 116,640 + 11,520 evaluations |
| R2 | `experiments/R1_R2_real_extension` | 7.6; 8.2, 8.5 | Refits on APS and Shoppers with a reserved calibration partition; raw vs sigmoid-calibrated scores; target-prior cost | 216 fits + 216 calibrators |
| B1 | `experiments/B1_broad_benchmark` | 7.7; 8.1–8.2 | Broad benchmark of 59 prepared tasks in five domain categories (57 minority-positive) | 1,062 fits; 11,682 policy evaluations |

Each folder contains the scripts, the frozen protocol (`PROTOCOL.md` or `README.md`), the run report (`FULL_REPORT.md` or `SYNTHETIC_REPORT.md`), summary CSV tables, verification records and the recorded software environment. See [`experiments/README.md`](experiments/README.md) for a file-by-file guide.

Common choices: logistic regression (liblinear, max 3,000 iterations) and random forest (100 trees, min leaf size 2); three training regimes (plain, inverse-frequency class weights, random oversampling of the training minority); seeds 42, 137 and 2026 for the real-data layers and 11, 29, 47, 71, 101 for the synthetic layer. No hyperparameter search was performed and models were not refitted after threshold selection.

## Threshold policies

Every empirical rule selects a threshold from selection-partition scores and labels only; test labels are never used for selection. Predictions use `score >= threshold`; tied scores are grouped and exact objective ties are resolved by the highest candidate threshold.

| Category | Rule |
|---|---|
| Default | Fixed cutoff 0.5 |
| Metric-driven | Exact search maximising F1, F2 or balanced accuracy (equivalently Youden's J) |
| Cost-driven | Empirical expected-cost minimisation; analytical Bayes cutoff C_FP/(C_FP+C_FN) with effective-prior correction |
| Prevalence | Cutoff at the training positive prevalence on learned scores |
| Constrained | Maximum recall subject to validation FPR ≤ 0.05 |
| Stability | Median of eleven stratified-bootstrap F1 thresholds |
| Baselines | All-negative and all-positive decisions |

The illustrative cost ratio is C_FN : C_FP = 10 : 1.

## Installation

```bash
git clone https://github.com/deb2019/threshold-selection-imbalanced-review.git
cd threshold-selection-imbalanced-review
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The reported runs used Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 and matplotlib 3.10.8 (see each `environment*.json`).

## Reproducing the results

Single-threaded BLAS is recommended for exact reproduction: `export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`.

**S1 and S2 (synthetic; no external data needed)**

```bash
cd experiments/S1_S2_synthetic
python run_study.py --workers 4          # 120 cases, writes cases/
python analyse.py                        # summary tables, figures, SYNTHETIC_REPORT.md
python tolerance_sensitivity.py          # S2 tolerance analysis
python check_math.py                     # unit checks of the threshold search and metrics
```

Synthetic data are regenerated deterministically from the recorded stream keys; completed cases are resumed.

**R0, R1 and R2 (focused real data)**

Download the twelve datasets listed in [`data/datasets.md`](data/datasets.md) into one folder (for example `data_root/`). The loader finds the original file names recursively.

```bash
cd experiments/R0_real_score_models
python pilot.py --data-root /path/to/data_root --out results \
  --datasets blood cervical infrared credit shill intrusion ozone aps caravan shoppers airline beth
python full_summary.py

cd ../R1_R2_real_extension
python real_extension.py --stage r1 --scores ../R0_real_score_models/results --data-root /path/to/data_root
python real_extension.py --stage r2 --scores ../R0_real_score_models/results --data-root /path/to/data_root --workers 4
python summarise_real.py
```

**B1 (broad benchmark)**

Place the 59 dataset files under `final_datasets/` in the repository root, following the `path` field of [`experiments/B1_broad_benchmark/datasets.json`](experiments/B1_broad_benchmark/datasets.json) (file checksums are recorded there). Then, from the repository root:

```bash
python experiments/B1_broad_benchmark/run_benchmark.py --workers 7
python experiments/B1_broad_benchmark/summarise.py
```

`prepare.py` rebuilds `datasets.json` from the original five category archives (placed in `recovery/`; requires the system library libarchive). It is only needed if `datasets.json` is to be regenerated.

## Full run outputs

To keep the repository small, per-case and per-model outputs are not tracked: synthetic case files (`cases/`), score arrays and split indices of R0/R1/R2, R1 subset indices, and the 59-task per-model records of B1. They are available as release assets of this repository (four archives: synthetic study, R0 score models, real-data extension, 59-task benchmark). The summary tables in this repository are computed from them.

The two largest summary tables are stored compressed: `experiments/S1_S2_synthetic/all_evaluations.csv.gz` and `experiments/R1_R2_real_extension/r1_sensitivity.csv.gz` (read directly with `pandas.read_csv`).

## Data

The real-data experiments use publicly available datasets. Their sources, positive-class definitions, split policies and class counts are listed in [`data/datasets.md`](data/datasets.md). Datasets are not redistributed here; please obtain them from the original sources and respect their licences. The B1 files are prepared versions whose upstream preprocessing could not be fully reconstructed (Section 9.7 of the article).

## Figures

`results/figures/` contains Figures 1–5 of the article (see [`results/figures/README.md`](results/figures/README.md)).

## Citation

If you use this code or the result records, please cite the article (see `CITATION.cff`). The archived release of this repository is available on Zenodo: [https://doi.org/10.5281/zenodo.24631574](https://doi.org/10.5281/zenodo.24631574).

## License

Code is released under the MIT License (see `LICENSE`). The original datasets remain under the licences of their providers.

## Contact

Debashis Roy, Department of Computer and System Sciences, Visva-Bharati, Santiniketan, West Bengal 731235, India.
Email: debashisjcc@gmail.com · ORCID: [0000-0001-5708-4637](https://orcid.org/0000-0001-5708-4637)
