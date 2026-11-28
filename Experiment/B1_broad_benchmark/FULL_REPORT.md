# Final five-category benchmark: results

Completed59 tasks,177 task–seed runs,1062 base fits,11682 policy evaluations. All reported results are retained rerun outputs after workspace maintenance interrupted an initial run. Evaluations and seeds are not independent datasets. No task removed for performance.

## Collection and endpoint interpretation
| domain | tasks | min_rows | max_rows |
| --- | --- | --- | --- |
| Cyber-Security | 9 | 3032 | 40000 |
| Finance and Marketing | 17 | 422 | 41188 |
| Fraud Dectection(1) | 9 | 1000 | 284807 |
| Medical Data(1) | 15 | 1385 | 229474 |
| Predictive Maintenance | 9 | 161 | 30000 |

Encoded1 stays positive. d018/d056 are majority-positive and remain in full tables, but the primary minority-positive summary uses57 tasks. d033 predicts police-report availability, not fraud. Supplied category names are not verified domain ontologies.59 files are not59 confirmed independent original sources; five provisional related families are documented in PROTOCOL.md. Ready data may have altered imbalance or global preprocessing; no claim of natural prevalence or pristine raw-data validation.

## Plain training: default versus F1 tuning
Averages combine three seeds within each task/model, then the two learners per task. Every task is weighted equally within domain. F1 objective is uniform here; cost/F2/BA have separate intended-objective summaries.

| domain | tasks | default_f1 | tuned_f1 | gain | wins_over_002 | losses_over_002 |
| --- | --- | --- | --- | --- | --- | --- |
| Cyber-Security | 9 | 0.6951 | 0.7679 | 0.0728 | 3 | 0 |
| Finance and Marketing | 16 | 0.4965 | 0.5958 | 0.0993 | 11 | 1 |
| Fraud Dectection(1) | 9 | 0.3909 | 0.5665 | 0.1756 | 8 | 0 |
| Medical Data(1) | 15 | 0.497 | 0.6151 | 0.1181 | 10 | 0 |
| Predictive Maintenance | 8 | 0.6788 | 0.7219 | 0.0431 | 2 | 2 |

Across57 minority-positive tasks, mean default F1=0.5369; tuned F1=0.6411; gain=0.1042. Family-weighted sensitivity: default=0.5592, tuned=0.6578. These are descriptive aggregates of these tasks, not prospective performance claims.

## Balancing and objective differences
Among 114 minority-positive task/model cells (three seeds averaged), weighted+tuned improves over plain+tuned by >.02 in 8, worsens by >.02 in 15; ROS+tuned improves in 11, worsens in 13. Cells are not independent studies. Full paired changes are in paired_balancing.csv.

objective_summary.csv compares rules on their intended objectives. FN10/FP1 is hypothetical. Bayes rules applied to uncalibrated scores depend on posterior/effective-prior assumptions, not guaranteed calibration. Empirical FPR<=.05 on validation can violate that bound on test; see constraint_summary.csv. Bootstrap median uses11 stratified resamples; no named-method reproduction claim.

## Sample size and imbalance
| variable | rho | tasks |
| --- | --- | --- |
| n | 0.1281 | 57 |
| ir | 0.0747 | 57 |
| positive_rows | 0.1677 | 57 |
| positive_feature_groups | 0.163 | 57 |

Spearman associations are descriptive and confounded by task/domain/feature construction/separability. They do not establish causal IR cutoffs or sufficient validation counts. Positive rows and distinct feature groups are both reported because duplicated rows are not independent observations; conflicting-label groups can contribute to both class-group counts. Read alongside controlled synthetic and focused real-data experiments.

## Data and verification limits
Exact-feature groups are disjoint across partitions, with chronological treatment for d030. This cannot recover patient/session IDs or detect prior SMOTE near-duplicates. Newly fitted training-only preprocessing cannot undo unknown original global preprocessing. Explicit alternate label columns/IDs/outcome summaries were excluded before fitting (datasets.json); remaining derived-endpoint and temporal availability questions limit substantive domain claims. No feature was removed based on test performance.

Verified 11682 confusion-count rows directly from saved scores and recomputed their metrics; ROC-AUC/AP verified for1062 score models. Warning fits=0; error files=[]. Split disjointness was asserted during fitting; support counts and indices are stored. Full model warnings are in all_fits.csv. The exploratory ready-data benchmark is complete, but it is not a certificate of source-data validity.

## Reproduction and evidence use
See PROTOCOL.md. Five input archives remain external; datasets.json and archive_manifest.json record targets, source notes and checksums. Code, saved scores, indices, model metadata and all tables are bundled. This broad layer complements rather than repeats the earlier N/IR/calibration/validation-size experiments. Review questions about streaming/fairness/instance costs/certificates still require literature synthesis.
