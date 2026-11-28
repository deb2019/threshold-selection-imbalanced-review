# Real-data threshold extension: results and limits

Completed: 12 original tasks, 216 existing score models, 2,376 full-policy rows; 116,640 validation-subsample policy rows and 11,520 injected-label-corruption rows. R2: 216 new base fits plus 216 sigmoid calibrators, 3,888 original-test policy evaluations and 5,184 hypothetical-prior cost evaluations. These are repeated policy evaluations, not independent experiments.

## Full-validation illustration
Means below average two learners, three regimes and three seeds equally; they describe this design, not a population ranking. Consult r1_full.csv for every individual result and class denominator. BETH is a separate supplied shift case, not evidence about a minority-positive test distribution.

| dataset | default | exact_f1 | gain_f1 | all_positive |
| --- | --- | --- | --- | --- |
| airline | 0.8892 | 0.8903 | 0.0011 | 0.6016 |
| aps | 0.7224 | 0.7796 | 0.0573 | 0.0458 |
| beth | 0.3348 | 0.0335 | -0.3013 | 0.9514 |
| blood | 0.4321 | 0.4811 | 0.049 | 0.3871 |
| caravan | 0.1231 | 0.2006 | 0.0775 | 0.1123 |
| cervical | 0.0904 | 0.11 | 0.0196 | 0.1202 |
| credit | 0.5327 | 0.7836 | 0.2509 | 0.0026 |
| infrared | 0.7167 | 0.733 | 0.0164 | 0.0571 |
| intrusion | 0.8131 | 0.8999 | 0.0868 | 0.0253 |
| ozone | 0.2648 | 0.3096 | 0.0447 | 0.0686 |
| shill | 0.9365 | 0.9436 | 0.0071 | 0.1964 |
| shoppers | 0.6047 | 0.6377 | 0.033 | 0.2683 |

## Validation sensitivity
Full validation is a finite-pool comparator containing the subsamples, not an independent optimum. Signed loss can be negative. No universal sufficient minority count is inferred. Thirty overlapping draws do not provide thirty independent studies. Shill uses whole-auction fractions and variable counts; the other four datasets use fixed minority counts preserving validation IR.

| dataset | setting | mean_f1 | mean_loss | loss_q90 | mean_gain_default | min_positive | max_positive |
| --- | --- | --- | --- | --- | --- | --- | --- |
| aps | positive_10 | 0.7504 | 0.0293 | 0.0956 | 0.028 | 10 | 10 |
| aps | positive_100 | 0.776 | 0.0036 | 0.017 | 0.0537 | 100 | 100 |
| aps | positive_20 | 0.7573 | 0.0223 | 0.0783 | 0.035 | 20 | 20 |
| aps | positive_200 | 0.779 | 0.0006 | 0.0081 | 0.0566 | 200 | 200 |
| aps | positive_5 | 0.7214 | 0.0583 | 0.1549 | -0.001 | 5 | 5 |
| aps | positive_50 | 0.7711 | 0.0085 | 0.0355 | 0.0488 | 50 | 50 |
| caravan | positive_10 | 0.1775 | 0.0232 | 0.089 | 0.0544 | 10 | 10 |
| caravan | positive_20 | 0.1902 | 0.0105 | 0.0455 | 0.0671 | 20 | 20 |
| caravan | positive_5 | 0.165 | 0.0356 | 0.1187 | 0.0419 | 5 | 5 |
| caravan | positive_50 | 0.1986 | 0.002 | 0.0212 | 0.0755 | 50 | 50 |
| credit | positive_10 | 0.7526 | 0.0311 | 0.0964 | 0.2198 | 10 | 10 |
| credit | positive_20 | 0.7733 | 0.0104 | 0.0426 | 0.2405 | 20 | 20 |
| credit | positive_5 | 0.7152 | 0.0685 | 0.1631 | 0.1824 | 5 | 5 |
| credit | positive_50 | 0.7837 | -0.0001 | 0.0 | 0.251 | 50 | 50 |
| shill | groups_0.1 | 0.9113 | 0.0323 | 0.0956 | -0.0252 | 8 | 22 |
| shill | groups_0.25 | 0.9235 | 0.0202 | 0.0589 | -0.013 | 22 | 44 |
| shill | groups_0.5 | 0.9346 | 0.009 | 0.0461 | -0.0019 | 51 | 82 |
| shill | groups_0.75 | 0.9403 | 0.0033 | 0.0116 | 0.0038 | 83 | 110 |
| shoppers | positive_10 | 0.6017 | 0.036 | 0.1082 | -0.003 | 10 | 10 |
| shoppers | positive_100 | 0.6338 | 0.0039 | 0.022 | 0.0291 | 100 | 100 |
| shoppers | positive_20 | 0.6215 | 0.0161 | 0.0552 | 0.0168 | 20 | 20 |
| shoppers | positive_200 | 0.6368 | 0.0009 | 0.0112 | 0.0321 | 200 | 200 |
| shoppers | positive_5 | 0.5811 | 0.0565 | 0.1739 | -0.0236 | 5 | 5 |
| shoppers | positive_50 | 0.628 | 0.0097 | 0.0364 | 0.0233 | 50 | 50 |

## Training balancing with the same F1 objective
Across 24 dataset/N/IR/model cells (means over three seeds), weighted+tuned exceeds plain+tuned by >0.02 in 9; ROS+tuned does so in 7. Weighted is worse by >0.02 in 9; ROS in 9. This is conditional evidence, not an instruction always to combine balancing and tuning. N/IR vary in sampled training data while validation/test distributions stay fixed. Calibration consumes an additional held-out training partition. See summary_balancing.csv for all cells.

## Calibration and objective dependence
F1 tuning, balanced accuracy, F2, cost and FPR constraints answer different questions. Compare each method on its intended objective. FN=10/FP=1 is hypothetical. Analytical cutoffs assume useful posterior probabilities and the documented effective-prior approximation; neither weighted nor ROS models are automatically calibrated. Extra calibration labels are not budget-matched to raw models.

| dataset | score_kind | policy | f1 | cost10 |
| --- | --- | --- | --- | --- |
| aps | raw | bayes_cost10 | 0.4706 | 0.1198 |
| aps | raw | default | 0.5065 | 0.1146 |
| aps | raw | empirical_cost10 | 0.6014 | 0.0675 |
| aps | raw | exact_f1 | 0.6314 | 0.0944 |
| aps | sigmoid | bayes_cost10 | 0.5657 | 0.0848 |
| aps | sigmoid | default | 0.3998 | 0.1657 |
| aps | sigmoid | empirical_cost10 | 0.6014 | 0.0675 |
| aps | sigmoid | exact_f1 | 0.6314 | 0.0945 |
| shoppers | raw | bayes_cost10 | 0.4237 | 0.7652 |
| shoppers | raw | default | 0.3165 | 1.1148 |
| shoppers | raw | empirical_cost10 | 0.4777 | 0.5274 |
| shoppers | raw | exact_f1 | 0.5671 | 0.7159 |
| shoppers | sigmoid | bayes_cost10 | 0.4401 | 0.541 |
| shoppers | sigmoid | default | 0.3572 | 1.1479 |
| shoppers | sigmoid | empirical_cost10 | 0.4776 | 0.5273 |
| shoppers | sigmoid | exact_f1 | 0.5671 | 0.7159 |

## Empirical FPR constraint
Validation FPR<=0.05 does not guarantee test/population FPR<=0.05. Descriptive violation fractions across the 18 fitted models per dataset follow, with dependencies retained; these are not binomial confidence estimates.

| dataset | mean_fpr | violation_fraction | mean_recall |
| --- | --- | --- | --- |
| airline | 0.0412 | 0.5 | 0.8051 |
| aps | 0.0428 | 0.0556 | 0.961 |
| beth | 0.102 | 1.0 | 0.0251 |
| blood | 0.0556 | 0.4444 | 0.196 |
| caravan | 0.0408 | 0.0556 | 0.1548 |
| cervical | 0.0121 | 0.0556 | 0.0253 |
| credit | 0.03 | 0.0 | 0.8867 |
| infrared | 0.0101 | 0.0 | 0.8056 |
| intrusion | 0.0229 | 0.0 | 0.9973 |
| ozone | 0.0792 | 1.0 | 0.6019 |
| shill | 0.0187 | 0.0 | 0.9906 |
| shoppers | 0.0452 | 0.0556 | 0.5676 |

## Label corruption and hypothetical prior shift
Injected validation corruption swaps equal numbers of positive and negative labels, leaving prevalence fixed. It does not estimate natural noise or natural overlap. Exact F1 tuning effects:

| dataset | noise_positive_fraction | mean | median | min | max |
| --- | --- | --- | --- | --- | --- |
| aps | 0.1 | -0.0017 | 0.0 | -0.1623 | 0.2124 |
| aps | 0.2 | -0.008 | 0.0 | -0.1659 | 0.2124 |
| caravan | 0.1 | 0.0069 | 0.0 | -0.0891 | 0.1856 |
| caravan | 0.2 | 0.003 | 0.0 | -0.1998 | 0.1652 |
| credit | 0.1 | -0.0046 | 0.0 | -0.1637 | 0.1267 |
| credit | 0.2 | -0.0099 | 0.0 | -0.1664 | 0.0223 |
| shoppers | 0.1 | -0.0076 | 0.0 | -0.3176 | 0.1056 |
| shoppers | 0.2 | -0.013 | 0.0 | -0.2163 | 0.0626 |

See summary_prior_shift.csv: target IR5/50/200 uses class-conditional reweighting, not newly observed deployment distributions. It assumes class-conditional score distributions stay fixed; target priors are stipulated, not inferred from test labels. No unknown-prior estimator or online adaptation is tested.

## Verification and limitations
139,608 rows had all reported metrics recomputed from confusion rates and the stated evaluation prior; 3,888 R2 evaluations had test confusion counts checked against saved scores. Original 648 paired checks passed. All R2 train/calibration/validation/test partitions are disjoint, and sampled training rows are unique before ROS. Base fit warnings: 0; calibration warnings: 0. Original 15 source checksums match. An incomplete local APS training file caused an initial indexing failure; it was restored from the user archive before APS fits completed, and no failed-case result entered analysis.

Chronological Credit/Ozone tests, supplied APS/CARAVAN tests and BETH tests are reused across seeds. Test denominators can be small. Shill auctions are grouped but bidder dependence is unresolved; Intrusion flow/session dependence and Airline preprocessing/concurrent-rating limitations remain. Neither 3 seeds nor 12 heterogeneous tasks justify a universal IR boundary or sample sufficiency threshold. Real-data analysis is exploratory because pilot outcomes were already examined. Natural overlap is not measured. Streaming, fairness, instance-specific costs, rejection and certificates remain literature synthesis topics, not experimentally validated categories here.

## Reproduction
Run commands in PROTOCOL.md. input_scores/ contains the original pilot scores and splits; original data archives remain external. r2/ stores each fit's raw/calibrated scores, indices, results and warnings. real_extension.py implements the experiments; summarise_real.py verifies and summarizes them. The empirical scope is complete as specified; no new dataset is required for this extension.

## Generic bootstrap sensitivity

The eleven-resample median threshold is a generic diagnostic, not a named-method implementation. Paired F1 changes versus exact empirical F1 selection follow. Near-zero average gains do not establish equivalence; individual changes can be large.

| dataset | mean | median | min | max |
| --- | --- | --- | --- | --- |
| aps | -0.0002 | 0.0 | -0.4372 | 0.4389 |
| caravan | 0.0038 | 0.0 | -0.2243 | 0.2243 |
| credit | -0.0039 | 0.0 | -0.4694 | 0.2185 |
| shill | -0.0049 | 0.0 | -0.267 | 0.1196 |
| shoppers | 0.0018 | 0.0 | -0.3176 | 0.4683 |
