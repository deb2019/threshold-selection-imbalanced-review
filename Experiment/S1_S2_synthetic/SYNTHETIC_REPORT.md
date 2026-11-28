# Synthetic threshold-tuning study — completed 31 October 2026

**Purpose:** supporting experiments for a review of threshold selection in imbalanced binary classification. This is a controlled methodological illustration, not a new classifier paper or a complete named-method benchmark.

Completed 120 data configurations with five independent training seeds embedded in the grid: **720 base-model fits + 40 calibration fits**. Core and validation-noise policy evaluations: **369,120**. Shift/known-density-oracle evaluations: **14,520**. These evaluation rows share fitted models and data; they are not independent experiments.

## Main findings and limits of the conclusions

1. More validation data generally reduced threshold-selection loss in this grid. Across all regimes/scenarios, mean reference loss fell from 0.0455 to 0.0050 for LR and from 0.0561 to 0.0035 for RF as minority validation count rose from 5 to 100. These are descriptive grid averages, not a universal data requirement.
2. Of 144 geometry/overlap/IR/N/model/regime cells, 32 first met the prespecified screen at 50 positives, 53 at 100, and 52 had no passing tested range through 100. The remaining seven passed at 5 or 20, but all had weak reference performance. Thus 50–100 is a useful tested planning bracket in many of THESE cases, not a guarantee of reliable or accurate prediction. Among the post-hoc illustrative subset with reference F1>=0.5, 21/72 first passed at 50, 31/72 at 100 and 20/72 did not pass. This quality cut is illustrative, not a prespecified exclusion: all cells remain in the results.
3. At validation minority count 50, averaging within each of 48 geometry/overlap/IR/N/model cells, weighted+tuning exceeded plain+tuning by >0.02 F1 in zero cells, while ROS+tuning did so in one cell. That exception was bimodal, separation=4, IR=200, N=1000, RF, with mean ROS gain about 0.055. Across all 48 cells mean paired gains were -0.0476 (weighted) and -0.0543 (ROS). These results support testing tuning alone as a baseline; they do not establish its universal superiority. Fixed regularization/tree settings and two simple geometries limit transfer to real data.
4. The eleven-bootstrap median rule was not a general remedy for scarce validation positives. Its average F1 gain over exact empirical tuning was near zero at larger counts and negative for both learners at count 5. This does not evaluate every bootstrap method or GHOST.
5. Preserving validation class counts while corrupting labels still changed threshold performance. Average exact-F1 loss under 10%/20% positive-label swaps was approximately 0.0024/0.0056, but 6.9%/10.7% of paired rows lost >0.02 F1. These are validation-noise sensitivities, not general training-noise effects.
6. Known-prior adjustment matters for cost decisions. When source IR=50 and target IR=5, mean raw-score Bayes cost fell from 0.7759 (unadjusted) to 0.5186 (known-prior adjusted); target-weighted empirical cost selection yielded 0.4611. Calibrated adjusted Bayes cost was 0.4699. Means combine two geometries, overlaps and learners, and use the stated calibration budget. Calibration did not improve every target setting.
7. The empirical FPR constraint sometimes failed on the independent test estimate, even with more validation data. Exact violation frequency need not decrease monotonically as a data-driven rule moves closer to the 0.05 boundary. See the separate >0.06 margin, finite test uncertainty, and constraint_summary.csv. No population-feasibility guarantee was tested.

## What was varied

Two geometries (linear / symmetric bimodal), lower/higher overlap (separation 4/2), nominal IR 5:1/50:1/200:1, training N=1000/5000, LR/RF, plain/weighted/ROS training, and validation minority counts 5/10/20/50/100. Each fitted model has ten new validation draws; smaller samples are nested within each draw. Positive is always minority. Five irrelevant features are held fixed in distribution.

Test and reference pools are independent, each with 5000 observations per class. Target-population metrics are computed from conditional rates weighted by the designated prevalence; raw balanced-test F1 is NOT used. Validation count increases also increase total validation size at constant IR. Training size and validation size are controlled separately.

## Validation-data sufficiency: descriptive results

Loss is independent-reference-threshold test F1 minus selected-threshold test F1 on the same fitted model. A descriptive screen passes when loss <=0.02 in >=90% of the 50 validation evaluations (five fits, ten draws). No confidence or universal minimum-count guarantee is implied. Threshold-reference performance can itself be poor: check absolute F1 before interpreting a pass. The large-reference threshold is finite-sample, not a test-selected oracle.

| model | val_positive | mean_f1 | mean_gain | mean_reference_loss | success_fraction | harm_fraction |
| --- | --- | --- | --- | --- | --- | --- |
| LR | 5 | 0.3578 | 0.0755 | 0.0455 | 0.5178 | 0.1383 |
| LR | 10 | 0.3744 | 0.0921 | 0.0289 | 0.6117 | 0.0953 |
| LR | 20 | 0.3859 | 0.1036 | 0.0174 | 0.6972 | 0.0542 |
| LR | 50 | 0.3945 | 0.1122 | 0.0088 | 0.8247 | 0.0147 |
| LR | 100 | 0.3982 | 0.1160 | 0.0050 | 0.8947 | 0.0039 |
| RF | 5 | 0.5211 | 0.0262 | 0.0561 | 0.4353 | 0.3097 |
| RF | 10 | 0.5440 | 0.0492 | 0.0332 | 0.5372 | 0.2297 |
| RF | 20 | 0.5592 | 0.0643 | 0.0180 | 0.6728 | 0.1317 |
| RF | 50 | 0.5700 | 0.0751 | 0.0072 | 0.8214 | 0.0519 |
| RF | 100 | 0.5737 | 0.0788 | 0.0035 | 0.8994 | 0.0242 |

Each line averages the prespecified geometry/overlap/IR/training-regime/size grid equally. Inspect scenario_summary.csv and per_fit_validation_summary.csv for conditional results. The five trained models, not all 50 validation rows, are the outer replication units.

### First passing tested minority count, also requiring all larger tested counts to pass

| model | first_stably_passing_tested_count | size |
| --- | --- | --- |
| LR | 5.0000 | 6 |
| LR | 20.0000 | 1 |
| LR | 50.0000 | 15 |
| LR | 100.0000 | 23 |
| LR | not found | 27 |
| RF | 50.0000 | 17 |
| RF | 100.0000 | 30 |
| RF | not found | 25 |

This count is conditional on each individual geometry/overlap/IR/N/model/regime cell. A passing count is an observed descriptive range through 100 only. “Not found” means no tested range met the screen; do not silently replace it with 100 or claim more data cannot help.

## Is balancing needed in addition to tuning?

All three regimes below use F1 tuning. Values first average validation draws within fits, then equally average geometry, overlap and validation-count settings. Positive differences mean a balancing regime beat plain+tuning on average in that selected slice. Small differences are not evidence of statistical superiority.

| model | n_train | ir | plain_f1 | weighted_minus_plain | ros_minus_plain |
| --- | --- | --- | --- | --- | --- |
| LR | 1000 | 5 | 0.5564 | -0.0290 | -0.0337 |
| LR | 1000 | 50 | 0.4105 | -0.0807 | -0.0802 |
| LR | 1000 | 200 | 0.3184 | -0.0884 | -0.0897 |
| LR | 5000 | 5 | 0.5253 | -0.0019 | -0.0021 |
| LR | 5000 | 50 | 0.4065 | -0.0812 | -0.0820 |
| LR | 5000 | 200 | 0.3025 | -0.0552 | -0.0556 |
| RF | 1000 | 5 | 0.7513 | -0.0019 | -0.0055 |
| RF | 1000 | 50 | 0.5515 | -0.0601 | -0.0811 |
| RF | 1000 | 200 | 0.3926 | -0.0306 | -0.0315 |
| RF | 5000 | 5 | 0.7578 | -0.0024 | -0.0044 |
| RF | 5000 | 50 | 0.5651 | -0.0245 | -0.0389 |
| RF | 5000 | 200 | 0.4544 | -0.0717 | -0.1008 |

Detailed paired seed effects are in paired_training_regimes.csv. These comparisons do not prove balancing is always necessary or that thresholding always replaces balancing.

## Objective-specific gains

Each policy is assessed against default using its OWN objective. These are not three metrics of one tuned threshold.

| model | val_positive | mean_objective_gain | harm_fraction | objective |
| --- | --- | --- | --- | --- |
| LR | 5 | 0.0755 | 0.1383 | f1 |
| LR | 10 | 0.0921 | 0.0953 | f1 |
| LR | 20 | 0.1036 | 0.0542 | f1 |
| LR | 50 | 0.1122 | 0.0147 | f1 |
| LR | 100 | 0.1160 | 0.0039 | f1 |
| RF | 5 | 0.0262 | 0.3097 | f1 |
| RF | 10 | 0.0492 | 0.2297 | f1 |
| RF | 20 | 0.0643 | 0.1317 | f1 |
| RF | 50 | 0.0751 | 0.0519 | f1 |
| RF | 100 | 0.0788 | 0.0242 | f1 |
| LR | 5 | 0.0680 | 0.2042 | f2 |
| LR | 10 | 0.0937 | 0.1214 | f2 |
| LR | 20 | 0.1072 | 0.0739 | f2 |
| LR | 50 | 0.1189 | 0.0183 | f2 |
| LR | 100 | 0.1226 | 0.0033 | f2 |
| RF | 5 | 0.0786 | 0.2419 | f2 |
| RF | 10 | 0.1103 | 0.1533 | f2 |
| RF | 20 | 0.1288 | 0.0808 | f2 |
| RF | 50 | 0.1412 | 0.0169 | f2 |
| RF | 100 | 0.1450 | 0.0039 | f2 |
| LR | 5 | 0.0177 | 0.2542 | ba |
| LR | 10 | 0.0325 | 0.1644 | ba |
| LR | 20 | 0.0406 | 0.0975 | ba |
| LR | 50 | 0.0473 | 0.0169 | ba |
| LR | 100 | 0.0492 | 0.0078 | ba |
| RF | 5 | 0.0816 | 0.2036 | ba |
| RF | 10 | 0.1029 | 0.1242 | ba |
| RF | 20 | 0.1167 | 0.0508 | ba |
| RF | 50 | 0.1247 | 0.0039 | ba |
| RF | 100 | 0.1270 | 0.0000 | ba |

## Trivial population baselines

| ir | policy | f1 | ba | cost10 |
| --- | --- | --- | --- | --- |
| 5 | all_negative | 0.0000 | 0.5000 | 1.6667 |
| 5 | all_positive | 0.2857 | 0.5000 | 0.8333 |
| 50 | all_negative | 0.0000 | 0.5000 | 0.1961 |
| 50 | all_positive | 0.0385 | 0.5000 | 0.9804 |
| 200 | all_negative | 0.0000 | 0.5000 | 0.0498 |
| 200 | all_positive | 0.0099 | 0.5000 | 0.9950 |

## Bootstrap stability baseline

| model | val_positive | gain_over_exact | bootstrap_success | exact_success |
| --- | --- | --- | --- | --- |
| LR | 5 | -0.0046 | 0.4208 | 0.4467 |
| LR | 10 | 0.0008 | 0.5567 | 0.5608 |
| LR | 20 | -0.0004 | 0.6667 | 0.6667 |
| LR | 50 | 0.0005 | 0.8175 | 0.8067 |
| LR | 100 | 0.0003 | 0.8908 | 0.8842 |
| RF | 5 | -0.0063 | 0.3567 | 0.3792 |
| RF | 10 | -0.0026 | 0.4817 | 0.5083 |
| RF | 20 | -0.0008 | 0.6517 | 0.6608 |
| RF | 50 | 0.0000 | 0.8225 | 0.8167 |
| RF | 100 | 0.0001 | 0.9017 | 0.8975 |

This is a generic median of eleven stratified-bootstrap thresholds; it is not GHOST or a newly claimed algorithm. Positive gain means it improved F1 over exact empirical tuning on the same validation set. A universal improvement is not assumed.

## Validation-label corruption

| model | ir | val_positive | noise_positive_fraction | mean_f1_change | harm_over_002 |
| --- | --- | --- | --- | --- | --- |
| LR | 5 | 10 | 0.1000 | -0.0048 | 0.1278 |
| LR | 5 | 10 | 0.2000 | -0.0066 | 0.1472 |
| LR | 5 | 50 | 0.1000 | -0.0000 | 0.0556 |
| LR | 5 | 50 | 0.2000 | -0.0012 | 0.0528 |
| LR | 50 | 10 | 0.1000 | -0.0002 | 0.0444 |
| LR | 50 | 10 | 0.2000 | -0.0088 | 0.1000 |
| LR | 50 | 50 | 0.1000 | -0.0012 | 0.0444 |
| LR | 50 | 50 | 0.2000 | -0.0052 | 0.0861 |
| LR | 200 | 10 | 0.1000 | -0.0040 | 0.0306 |
| LR | 200 | 10 | 0.2000 | -0.0019 | 0.0778 |
| LR | 200 | 50 | 0.1000 | 0.0008 | 0.0222 |
| LR | 200 | 50 | 0.2000 | -0.0008 | 0.0556 |
| RF | 5 | 10 | 0.1000 | -0.0023 | 0.1111 |
| RF | 5 | 10 | 0.2000 | -0.0148 | 0.1972 |
| RF | 5 | 50 | 0.1000 | -0.0031 | 0.0694 |
| RF | 5 | 50 | 0.2000 | -0.0024 | 0.0722 |
| RF | 50 | 10 | 0.1000 | -0.0077 | 0.1528 |
| RF | 50 | 10 | 0.2000 | -0.0099 | 0.1556 |
| RF | 50 | 50 | 0.1000 | -0.0022 | 0.0583 |
| RF | 50 | 50 | 0.2000 | -0.0034 | 0.1111 |
| RF | 200 | 10 | 0.1000 | -0.0033 | 0.0639 |
| RF | 200 | 10 | 0.2000 | -0.0111 | 0.1500 |
| RF | 200 | 50 | 0.1000 | -0.0007 | 0.0500 |
| RF | 200 | 50 | 0.2000 | -0.0017 | 0.0833 |

Noise is controlled class-preserving swapping: 10% or 20% of TRUE validation positives plus the same number of true negatives have their labels swapped. It is not a global 10%/20% flip rate. Test and training labels are clean. Reported change is noisy-threshold test F1 minus the matched clean-threshold test F1. This isolates label corruption in threshold selection; no conclusion about training noise or feature noise follows.

## Constraint-driven thresholds

| model | ir | val_positive | mean_recall | mean_fpr | violation_fraction | over_006_fraction |
| --- | --- | --- | --- | --- | --- | --- |
| LR | 5 | 5 | 0.3842 | 0.0327 | 0.2300 | 0.1883 |
| LR | 5 | 10 | 0.3951 | 0.0265 | 0.1600 | 0.1192 |
| LR | 5 | 20 | 0.4288 | 0.0324 | 0.2350 | 0.1533 |
| LR | 5 | 50 | 0.4475 | 0.0384 | 0.2442 | 0.1200 |
| LR | 5 | 100 | 0.4578 | 0.0444 | 0.3242 | 0.1175 |
| LR | 50 | 5 | 0.3516 | 0.0137 | 0.0350 | 0.0133 |
| LR | 50 | 10 | 0.4023 | 0.0187 | 0.0442 | 0.0117 |
| LR | 50 | 20 | 0.4353 | 0.0257 | 0.0658 | 0.0058 |
| LR | 50 | 50 | 0.4660 | 0.0357 | 0.1083 | 0.0000 |
| LR | 50 | 100 | 0.4763 | 0.0413 | 0.1650 | 0.0000 |
| LR | 200 | 5 | 0.3394 | 0.0131 | 0.0150 | 0.0017 |
| LR | 200 | 10 | 0.3874 | 0.0197 | 0.0317 | 0.0050 |
| LR | 200 | 20 | 0.4159 | 0.0255 | 0.0250 | 0.0008 |
| LR | 200 | 50 | 0.4434 | 0.0351 | 0.0467 | 0.0000 |
| LR | 200 | 100 | 0.4536 | 0.0406 | 0.0625 | 0.0000 |
| RF | 5 | 5 | 0.6169 | 0.0246 | 0.1475 | 0.1067 |
| RF | 5 | 10 | 0.6616 | 0.0260 | 0.1608 | 0.1025 |
| RF | 5 | 20 | 0.7204 | 0.0326 | 0.2208 | 0.1325 |
| RF | 5 | 50 | 0.7440 | 0.0376 | 0.2292 | 0.1217 |
| RF | 5 | 100 | 0.7573 | 0.0430 | 0.3125 | 0.1258 |
| RF | 50 | 5 | 0.5452 | 0.0153 | 0.0425 | 0.0142 |
| RF | 50 | 10 | 0.6138 | 0.0207 | 0.0575 | 0.0142 |
| RF | 50 | 20 | 0.6599 | 0.0265 | 0.0717 | 0.0142 |
| RF | 50 | 50 | 0.6922 | 0.0335 | 0.1100 | 0.0033 |
| RF | 50 | 100 | 0.7017 | 0.0379 | 0.1658 | 0.0033 |
| RF | 200 | 5 | 0.4909 | 0.0136 | 0.0242 | 0.0017 |
| RF | 200 | 10 | 0.5478 | 0.0191 | 0.0433 | 0.0017 |
| RF | 200 | 20 | 0.5877 | 0.0252 | 0.0483 | 0.0000 |
| RF | 200 | 50 | 0.6169 | 0.0337 | 0.0658 | 0.0000 |
| RF | 200 | 100 | 0.6263 | 0.0385 | 0.1058 | 0.0000 |

Empirical validation FPR<=0.05 does not guarantee population FPR<=0.05. The table records estimated test violation frequency; over_006_fraction allows a 0.01 margin beyond the constraint. Test FPR itself is estimated from 5000 independent negatives. This is NOT an implementation of a finite-sample Neyman–Pearson guarantee.

## Expected cost and known-prior adjustment

| model | regime | policy | mean_cost10 |
| --- | --- | --- | --- |
| LR | plain | bayes_cost10 | 0.2352 |
| LR | plain | default | 0.4134 |
| LR | plain | empirical_cost10 | 0.2586 |
| LR | ros | bayes_cost10 | 0.2346 |
| LR | ros | default | 0.4218 |
| LR | ros | empirical_cost10 | 0.2620 |
| LR | weighted | bayes_cost10 | 0.2342 |
| LR | weighted | default | 0.4219 |
| LR | weighted | empirical_cost10 | 0.2627 |
| RF | plain | bayes_cost10 | 0.1377 |
| RF | plain | default | 0.2132 |
| RF | plain | empirical_cost10 | 0.1624 |
| RF | ros | bayes_cost10 | 0.1818 |
| RF | ros | default | 0.1859 |
| RF | ros | empirical_cost10 | 0.1640 |
| RF | weighted | bayes_cost10 | 0.1932 |
| RF | weighted | default | 0.2021 |
| RF | weighted | empirical_cost10 | 0.1620 |

Cost10 uses FN cost 10 and FP cost 1. Cross-IR averages depend on the chosen grid; see individual rows. The analytical Bayes threshold relies on posterior quality. Class weighting/oversampling effective-prior correction is an assumption-based baseline, not proof of calibrated probabilities.

### Known target-prior diagnostic (source IR=50)

| score_kind | target_ir | policy | cost10 |
| --- | --- | --- | --- |
| raw | 5 | bayes_cost10_prior_adjusted | 0.5186 |
| raw | 5 | bayes_cost10_source | 0.7759 |
| raw | 5 | default | 1.0775 |
| raw | 5 | prior_adjusted_default | 0.7759 |
| raw | 5 | source_empirical_cost10 | 0.7487 |
| raw | 5 | target_weighted_cost10 | 0.4611 |
| raw | 50 | bayes_cost10_prior_adjusted | 0.1076 |
| raw | 50 | bayes_cost10_source | 0.1076 |
| raw | 50 | default | 0.1278 |
| raw | 50 | prior_adjusted_default | 0.1278 |
| raw | 50 | source_empirical_cost10 | 0.1023 |
| raw | 50 | target_weighted_cost10 | 0.1023 |
| raw | 200 | bayes_cost10_prior_adjusted | 0.0320 |
| raw | 200 | bayes_cost10_source | 0.0411 |
| raw | 200 | default | 0.0333 |
| raw | 200 | prior_adjusted_default | 0.0387 |
| raw | 200 | source_empirical_cost10 | 0.0380 |
| raw | 200 | target_weighted_cost10 | 0.0313 |
| sigmoid | 5 | bayes_cost10_prior_adjusted | 0.4699 |
| sigmoid | 5 | bayes_cost10_source | 0.8993 |
| sigmoid | 5 | default | 1.1221 |
| sigmoid | 5 | prior_adjusted_default | 0.8993 |
| sigmoid | 5 | source_empirical_cost10 | 0.7479 |
| sigmoid | 5 | target_weighted_cost10 | 0.4615 |
| sigmoid | 50 | bayes_cost10_prior_adjusted | 0.1141 |
| sigmoid | 50 | bayes_cost10_source | 0.1141 |
| sigmoid | 50 | default | 0.1326 |
| sigmoid | 50 | prior_adjusted_default | 0.1326 |
| sigmoid | 50 | source_empirical_cost10 | 0.1021 |
| sigmoid | 50 | target_weighted_cost10 | 0.1021 |
| sigmoid | 200 | bayes_cost10_prior_adjusted | 0.0334 |
| sigmoid | 200 | bayes_cost10_source | 0.0360 |
| sigmoid | 200 | default | 0.0342 |
| sigmoid | 200 | prior_adjusted_default | 0.0375 |
| sigmoid | 200 | source_empirical_cost10 | 0.0379 |
| sigmoid | 200 | target_weighted_cost10 | 0.0312 |

The target prior is supplied by the simulator, never recovered from test labels. Raw and independent sigmoid-calibrated scores are compared. Calibration is learned from 100 positives/5000 negatives, a separate resource budget not available to every core method. Thus this is an assumption diagnostic, not a data-budget-matched superiority claim. Known-density Bayes decisions are saved separately in density_oracle_diagnostic.csv and are not deployable competitors. No unknown-prior estimator or concept-drift adaptation was run.

## Scope and paper use

Include a compact validation-stability figure, a conditional training-regime comparison, and short noise/constraint/shift illustrations. Put the full grid and seed-level summaries in supplementary material. Cite the literature for method families; these generic rules do not substitute for faithful GHOST/OTLP/OECV/ABTC reproduction. Do not claim all review categories were experimentally benchmarked.

The symmetric bimodal geometry deliberately makes a linear logit inadequate; low F1 or trivial stability in that setting cannot be generalized to every multimodal dataset. There are only two geometries and two separation levels, no real annotation noise, no training-label corruption, no fairness or streaming evaluation. The empirical protocol was fixed before synthetic results were inspected. Current real-data experiments remain a separate external check, not combined independent replications of these simulations.

## Reproducibility and verification

PROTOCOL.md specifies sampling and objectives; run_study.py uses separate deterministic RNG streams and atomic case checkpoints. environment.json records exact dependency versions and code/config hash. All saved population metrics were recomputed from TPR/FPR and known priors. 1,018 independent tied-score objective/odds checks passed; direct-count checks also run for each fitted model. No estimator fit warnings occurred. verification.json records counts. Run check_math.py, run_study.py, then analyse.py. All raw synthetic arrays can be regenerated; inputs require no downloaded dataset.

## Follow-up sensitivity completed

See TOLERANCE_SENSITIVITY.md for the post-hoc 3×3 tolerance/success analysis. At 90% observed success, the numbers of passing cells through 100 positives are 17/144 (loss 0.01), 92/144 (0.02), and 143/144 (0.05). This dependence further rules out presenting 50–100 as a universal sufficient range. No new fits occurred and the original protocol/results are retained. REAL_DATA_NEXT_PROTOCOL.md is a proposed follow-up, not executed results.
