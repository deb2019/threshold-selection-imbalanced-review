# Threshold review: pilot protocol v1 — 29 October 2026

Purpose: examine threshold-tuning gain alongside total sample size, class ratio and minority validation count. This is a computational pilot, not a completed systematic review or a claim of universal method superiority.

## Inputs and scope
Extract the four user archives into one data-root directory, retaining subfolders. The script finds original filenames recursively and refuses ambiguous matches. It never uses the old ready data for model fitting. Input files are not bundled in this package.

12 tasks: blood, cervical, infrared, credit, shill, intrusion, ozone, aps, caravan, shoppers, airline, beth. Travel Reviews and RT-IoT are excluded because their binary-target construction was not established. Airline replaces Travel; BETH replaces RT-IoT but is a separate distribution-shift case, not pooled with approximately stationary datasets.

## Endpoints and data decisions
- Blood: donation=1. Cervical: Biopsy=1; exclude other diagnostic endpoints and Dx fields for a risk-factor-focused task. Keep original rows; impute predictors within training.
- Infrared: aveOralF >=38 defines fever; remove aveOralF from predictors. Treat as a derived concurrent measurement task. This is not a claim of future clinical prediction.
- Credit: Class=1; use all supplied original rows, chronological 60/20/20 by Time; Time not a predictor.
- Shill: Class=1; group splits by Auction_ID; remove record, auction and bidder IDs. Bidder overlap across auctions remains possible.
- Intrusion: any non-BENIGN label is positive. Random stratified flow split is exploratory; packet/session/time dependencies cannot be resolved from this table alone. Do not claim independent deployment performance. Report separately from strict temporal/group evaluations.
- Ozone: target=1; chronological 60/20/20 by Date; Date not a predictor.
- APS: pos=1; preserve supplied test partition, select validation from original training only.
- CARAVAN: CARAVAN=1; preserve ORIGIN train/test; ORIGIN not a predictor.
- Shoppers: Revenue=True.
- Airline: recommended=yes. Supplied 'original' is itself named preprocessed_airline_dataset.csv, so upstream history is not known. Use seven rating/service variables; -1 means unavailable for this pilot and is imputed. This label can be strongly associated with concurrent ratings; interpret as post-review classification, not prediction before travel.
- BETH: sus=1; preserve supplied train/validation/test files. Only eventId, argsNum, returnValue used as a deliberately minimal numeric baseline. Exclude evil and process/user/host identifiers. sus means suspicious annotation, not necessarily proven attack. Test prevalence reversal is not assumed to be pure label shift; no posterior correction is applied.

## Experimental design
Two base learners: LR (liblinear, max_iter=3000) and RF (100 trees, min_samples_leaf=2). Three training regimes: unmodified, class_weight=balanced, random oversampling to equal training-class counts. Oversampling occurs AFTER train-only preprocessing; validation/test untouched. No model hyperparameter search.

For every regime: threshold=0.5, exact empirical F1-optimal validation threshold, exact empirical balanced-accuracy-optimal validation threshold. Plain models also use training positive prevalence as a threshold. This prevalence rule is a heuristic on estimated, uncalibrated probabilities; it is not an implementation or guarantee of every q-classifier variant. 20 policy/model combinations per seed per dataset. No GHOST/OTLP/OECV/ABTC implementations are claimed in this pilot.

Threshold search considers all distinct validation prediction sets, groups tied scores, includes all-negative, and resolves objective ties by choosing the highest threshold. Predictions use score >= threshold. No threshold is chosen using test labels. The trained model is not refit after threshold selection. Imputation, standardisation and one-hot encoding fit on training data only; no separate probability calibration in v1.

Seeds: 42,137,2026. For ordinary tables: stratified 60/20/20 train/validation/test. For provided test sets: 75/25 split within development training. Group splits approximately match these proportions. Chronological and fixed partitions do not change with seed; their repeats measure model/resampling variability, not independent split variability. Fail clearly if any partition contains only one class. Tiny minority validation counts are recorded rather than hidden.

Report F1, balanced accuracy, precision, recall, MCC, average precision (not trapezoidal PR-AUC), ROC-AUC. For a fixed score model, AP/AUC are shared across threshold policies. Compare tuned versus default on matching dataset/model/regime/seed; compare plain versus weighted/ROS with the SAME tuning objective. Do not pool F1-tuned and BA-tuned results into a single ranking.

Record actual train/validation/test class counts; IR=max(n0,n1)/min(n0,n1). Positive label is fixed by the task, never reversed in test. N, IR and minority count are mathematically related, not three independent explanatory causes. Cross-dataset associations are not causal evidence for IR or N. No new overlap/noise measurements are required. A controlled training-size experiment is NOT implemented in this version.

## Run
Python 3 with numpy, pandas, scipy and scikit-learn. Versions used for the included run are in results/environment.json.

```bash
python pilot.py --data-root /path/to/extracted_archives --out results --datasets blood cervical infrared
python pilot.py --data-root /path/to/extracted_archives --out all_results --datasets blood cervical infrared credit shill intrusion ozone aps caravan shoppers airline beth
```

The second command can be considerably more expensive, particularly original credit and BETH with oversampling. Do not silently cap or rebalance the evaluation set for speed. Default is the three-small-dataset pilot. Score files and split indices are retained for reproducibility, along with per-dataset result CSVs. Existing result filenames in the specified output folder are overwritten when rerun; use a new folder to retain an earlier run.

## Boundaries
The supplied archive data are treated as source versions, not independently verified pristine originals. Existing upstream transformations and exact duplicate/session dependencies still matter for final publication. A completed pilot validates execution, not every source dataset's provenance. Do not use pilot performance to remove inconvenient datasets from the final benchmark.

## Completion update — 31 October 2026
The full twelve-task results are reported in FULL_REPORT.md. PILOT_REPORT.md preserves the earlier three-task stage. The interrupted execution was resumed from existing score files; for those recovered fits, original warning status and exact timing are unavailable and explicitly marked. Missing fits use the unchanged learner and split protocol. `--resume` must only be used with the identical inputs, features, parameters, environment and saved splits; changing these requires a fresh output directory. No aggregate timing comparison is supported by this resumed batch.
