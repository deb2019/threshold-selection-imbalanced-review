# Pilot execution report

Completed: 3 datasets, 3 predefined seeds, 2 learners, 3 training regimes = 54 model fits and 180 threshold-policy evaluations. All use original-source files supplied by the user. Remaining 9 tasks have loaders and inventory/split checks, but have NOT been model-evaluated in this delivered batch.

Training, threshold validation and testing are separated. Threshold objective checks independently compare the vectorised search with brute force, including score ties. All 12 tasks were checked for two classes in each seed-42 partition; Shill auction groups were disjoint. This does not establish absence of all upstream or subject/session dependence.

## Plain training: F1-tuned versus default threshold

Each value below is a paired test-F1 difference, averaged across 3 seeds. Minimum/maximum are observed seed results, not confidence intervals. These results are exploratory and do not establish an imbalance-ratio trend.

| Dataset | Learner | Mean ΔF1 | Minimum | Maximum |
|---|---|---:|---:|---:|
| blood | LR | +0.3546 | +0.2198 | +0.4602 |
| blood | RF | -0.0051 | -0.0424 | +0.0449 |
| cervical | LR | +0.1289 | +0.0952 | +0.1739 |
| cervical | RF | +0.1187 | +0.0000 | +0.2449 |
| infrared | LR | -0.0556 | -0.1061 | +0.0000 |
| infrared | RF | +0.1855 | +0.0000 | +0.3000 |

## Validation minority counts

| Dataset | Counts across seeds |
|---|---|
| blood | 36, 36, 36 |
| cervical | 11, 11, 11 |
| infrared | 6, 6, 7 |

With very few minority validation examples, test improvements can vary substantially. Report threshold stability and performance stability together; avoid choosing a favourite seed or dropping a dataset because gains are negative.

Estimator warnings recorded: 0 policy rows (warnings are repeated across policies belonging to one fit).

Scope: no named GHOST/OTLP/OECV/ABTC comparison yet; no controlled N×IR experiment yet; no full-benchmark conclusions. The next execution stage is the remaining 9 tasks under the documented split rules, with BETH and exploratory intrusion treated separately.
