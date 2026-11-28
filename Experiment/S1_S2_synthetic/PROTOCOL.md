# Focused synthetic threshold study: frozen protocol, 31 October 2026

Purpose: empirical support for a threshold-tuning REVIEW, not a new classifier or an exhaustive named-method leaderboard. This protocol is fixed before synthetic results are examined. Real-data results already exist and are not modified by this study.

## Questions and design
1. How does threshold-selection minority count affect the performance of a fixed fitted score model?
2. Does weighted training or random oversampling add value beyond tuning alone, conditional on sample size, class ratio, geometry and learner?
3. How sensitive is threshold selection to overlap and validation-label corruption?
4. How do cost, FPR constraints, calibration and known prior shift change the appropriate decision rule?

Core full factorial: 2 geometries × 2 separations × 3 nominal IRs (5,50,200) × 2 training sizes (1000,5000) × 5 independent training seeds × 2 learners × 3 training regimes = 720 score-model fits. Train counts use round(N/(IR+1)); actual IR recorded. Positive remains minority in every scenario. 10 independently generated validation pools per training fit, nested minority counts [5,10,20,50,100], majority count IR×minority count. Thus minority count and total validation size change together at fixed IR; the effect of minority count alone cannot be isolated from that of validation size in this design. All methods/regimes for a given case receive identical underlying train/validation/reference/test draws. Validation observations are genuine independent draws, not augmented. Nested subsets and repeated evaluations sharing a fit are NOT independent experiments.

Geometry: six independent unit-variance Gaussian coordinates. Negative mean is zero. In linear geometry, positive coordinate 0 has mean d. In bimodal geometry, positive coordinate 0 is an equal mixture with means +d and -d. Other coordinates are irrelevant N(0,1). Separation d=4 (lower overlap) or d=2 (higher overlap). The symmetric bimodal setting intentionally misspecifies a linear logit model; it is a stress case, not a general ranking of LR against RF. These two controlled geometries do not cover arbitrary real distributions.

Learners: standardized LR, liblinear max_iter=3000; RF 100 trees, min_samples_leaf=2, n_jobs=1. No hyperparameter search. Regimes plain, inverse-frequency class weighting, and random oversampling to balanced training counts. Scaling fits original training features only, resampling occurs inside training. No learned calibration in the core factorial. Five training seeds [11,29,47,71,101]; separate deterministic RNG streams for training, each validation pool, reference, calibration and test.

## Threshold policies and objectives
- default: 0.5.
- exact_f1 / exact_f2 / exact_ba: exhaustive search over distinct validation prediction sets, including all-negative; highest threshold breaks objective ties. Decision score >= threshold.
- bootstrap_f1: median of 11 empirical F1-optimal thresholds from class-stratified bootstrap resamples of that validation set. Used for plain models only. This is a generic stability baseline, NOT a reproduction of GHOST or another named paper.
- prevalence: threshold equal to known source prevalence; a heuristic on learned scores, not a complete implementation of every q-classifier variant.
- empirical_cost10: validation expected cost C_FN=10,C_FP=1 minimization.
- bayes_cost10: analytical cost threshold 1/11, translated to the model's effective source prior (actual train prior for plain, 0.5 for weighted/ROS) using posterior-odds correction. Its probabilistic assumptions are not guaranteed for learned uncalibrated scores.
- empirical_fpr05: maximize validation recall subject to empirical FPR <=0.05; highest threshold breaks ties. No population FPR guarantee is claimed. Report actual test FPR/violation, not F1 superiority.

All criteria have their own objectives. Do not rank cost and constraint methods exclusively by F1. All metrics include positive-class F1/F2, balanced accuracy, precision, recall, FPR, MCC, expected cost and positive-call rate. All-positive and all-negative reference performance is included in the report.

## Independent reference and test
For each geometry/separation/IR/training-seed case, independently generate 5000 examples PER CLASS for the reference pool and another 5000 PER CLASS for test. Estimate class-conditional TPR/FPR on these stratified pools; weight them by the scenario's population prevalence to compute target-population metrics. This is NOT evaluating raw F1 on a balanced test population. It reduces minority test uncertainty at extreme IR; results remain Monte Carlo population-metric estimates, not guarantees. Test features, labels and score vectors are common across N/regimes/models within matching scenario/seed. Known target priors are supplied by the simulation, never estimated from test labels.

Reference F1 threshold is selected using the independent large reference sample and the SAME fitted model; evaluate it on separate test data. It is a finite-reference comparator, NOT a test oracle or a proven population optimum. Record signed reference-minus-selected test F1. Prespecified descriptive sufficiency screen: test F1 loss <=0.02 relative to this reference in >=90% of the 50 (5 fits ×10 validation draws) repeats for a fixed geometry/separation/IR/N/model/regime cell. Repeats are clustered by fitted model; report per-fit success fractions too. This screen is a practical descriptive tolerance, not a universal minimum sample theorem. A passing size must also pass all larger tested sizes before reporting a stable tested range. No interpolation between counts or extrapolation beyond 100 is allowed; 'no range found' is valid. Low-quality score models can pass a relative stability screen while having poor absolute performance, so always show absolute F1 and reference F1.

## Validation-label-noise sensitivity
For the first 3 validation draws, at minority counts 10 and 50, swap labels of q=floor(eta*k) true positives and q true negatives for eta=0.1 and 0.2. Counts/prevalence remain unchanged; the true-positive corruption rate is eta, while overall corrupted fraction is 2q/[k(IR+1)]. These are NOT 10%/20% global noise rates. Training and evaluation labels remain clean. This focused experiment measures corruption of threshold-selection evidence; it does not test noisy training, feature noise or real-label annotation processes. Repeat policies excluding bootstrap to limit computation; compare to matched clean validation results.

## Known-prior-shift and calibration diagnostic
Reuse the 40 plain fits at N=5000, source IR=50. Independently generate calibration data (100 positives,5000 negatives) and fit one logistic calibration map on clipped score logits per model. Compare raw and sigmoid-calibrated scores. For target IR [5,50,200], compare default0.5, known-prior-corrected0.5, source empirical-cost threshold, target-prior-weighted empirical-cost threshold, and Bayes-cost threshold with/without known prior correction. Source validation uses 50 positives/2500 negatives, 10 draws. Evaluate target expected cost, balanced accuracy and F1 on common independent class-conditional test samples with target-prevalence weights. Also evaluate analytical known-density posterior cost decisions as an oracle ASSUMPTION diagnostic, not a deployable competitor. This uses known priors; no EM prior estimation, concept drift or online adaptation is claimed. The 40 calibration fits are additional to 720 base fits.

## Analysis and stopping
Report paired effects, scenario-level results and heterogeneity. Average validation repeats WITHIN each fit before training-regime comparison. Summaries across scenarios are descriptive equal-weight averages of this chosen grid, not estimates for all datasets. No seed/policy rows treated as independent studies; no universal winner claim. Stop after this frozen grid, diagnostics, validation and report. Unexpected results are retained. No extra datasets or favourable parameter searches. Named GHOST/OTLP/OECV/ABTC algorithms, fairness, streaming and instance-dependent costs remain literature topics outside this focused experiment.

## Technical source anchors
- Threshold objective and validation separation: https://scikit-learn.org/1.8/modules/classification_threshold.html
- Training-only resampling: https://imbalanced-learn.org/stable/common_pitfalls.html
- Prior adjustment context: Saerens, Latinne & Decaestecker (2002), https://doi.org/10.1162/089976602753284446 . Here only known-prior odds correction is used, not their unknown-prior iterative estimation algorithm.

Run: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_study.py --workers 4`. Each case writes atomic checkpoints; rerun with the same code/config resumes completed cases. `python analyse.py` generates the report and figures. Dependencies: numpy,pandas,scipy,scikit-learn,matplotlib. Exact versions and code/config hashes recorded.
