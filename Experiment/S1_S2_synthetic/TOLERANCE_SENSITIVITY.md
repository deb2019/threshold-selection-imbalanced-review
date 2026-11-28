# Tolerance sensitivity analysis — 31 October 2026

Completed using saved clean-validation exact-F1 results only. No new models or synthetic data were generated. This is explicitly a post-hoc sensitivity analysis; the original prespecified 0.02/90% screen remains unchanged.

## Definition

For the same fitted model, loss = test F1 of a threshold selected on an independent large reference sample minus test F1 of the small-validation-selected threshold. Negative loss (small validation outperforms the finite reference on test) counts as success. Loss tolerances: 0.01,0.02,0.05. Required observed success fractions: 80%,90%,95%. Each cell contains five fitted models and ten validation draws per model. These 50 rows share five models; they are clustered, not 50 independent training experiments. At 95%, at least 48/50 rows must pass.

A tested count passes the stable-range screen only if it and all larger tested counts also meet the criterion. Counts tested are 5,10,20,50,100. No interpolation, no extrapolation beyond 100. A 100-only pass does not establish behavior above 100.

## All 144 cells

A cell is one geometry/separation/IR/training-size/model/training-regime combination. First_50 means 50 and 100 pass, while no smaller tested count starts a fully passing sequence. These counts are descriptive grid summaries, not population prevalence estimates.

| loss_tolerance | required_success_percent | cases | first_5 | first_10 | first_20 | first_50 | first_100 | no_range | passed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.0100 | 80 | 144 | 6 | 0 | 2 | 22 | 39 | 75 | 69 |
| 0.0100 | 90 | 144 | 4 | 0 | 0 | 0 | 13 | 127 | 17 |
| 0.0100 | 95 | 144 | 0 | 0 | 1 | 1 | 1 | 141 | 3 |
| 0.0200 | 80 | 144 | 13 | 2 | 11 | 72 | 34 | 12 | 132 |
| 0.0200 | 90 | 144 | 6 | 0 | 1 | 32 | 53 | 52 | 92 |
| 0.0200 | 95 | 144 | 4 | 0 | 0 | 6 | 35 | 99 | 45 |
| 0.0500 | 80 | 144 | 28 | 31 | 70 | 15 | 0 | 0 | 144 |
| 0.0500 | 90 | 144 | 19 | 7 | 43 | 63 | 11 | 1 | 143 |
| 0.0500 | 95 | 144 | 11 | 3 | 8 | 80 | 32 | 10 | 134 |

## Absolute-quality context

The reference-F1=0.5 split below is an illustrative post-hoc context, not a universal quality standard or an exclusion rule. All 144 cells remain in the study. A weak model can be stably close to a weak reference.

| reference_context | loss_tolerance | required_fraction | cases | passed |
| --- | --- | --- | --- | --- |
| reference_F1_at_least_0.5 | 0.0100 | 0.8000 | 72 | 38 |
| reference_F1_at_least_0.5 | 0.0100 | 0.9000 | 72 | 11 |
| reference_F1_at_least_0.5 | 0.0100 | 0.9500 | 72 | 0 |
| reference_F1_at_least_0.5 | 0.0200 | 0.8000 | 72 | 66 |
| reference_F1_at_least_0.5 | 0.0200 | 0.9000 | 72 | 52 |
| reference_F1_at_least_0.5 | 0.0200 | 0.9500 | 72 | 29 |
| reference_F1_at_least_0.5 | 0.0500 | 0.8000 | 72 | 72 |
| reference_F1_at_least_0.5 | 0.0500 | 0.9000 | 72 | 71 |
| reference_F1_at_least_0.5 | 0.0500 | 0.9500 | 72 | 67 |
| reference_F1_below_0.5 | 0.0100 | 0.8000 | 72 | 31 |
| reference_F1_below_0.5 | 0.0100 | 0.9000 | 72 | 6 |
| reference_F1_below_0.5 | 0.0100 | 0.9500 | 72 | 3 |
| reference_F1_below_0.5 | 0.0200 | 0.8000 | 72 | 66 |
| reference_F1_below_0.5 | 0.0200 | 0.9000 | 72 | 40 |
| reference_F1_below_0.5 | 0.0200 | 0.9500 | 72 | 16 |
| reference_F1_below_0.5 | 0.0500 | 0.8000 | 72 | 72 |
| reference_F1_below_0.5 | 0.0500 | 0.9000 | 72 | 72 |
| reference_F1_below_0.5 | 0.0500 | 0.9500 | 72 | 67 |

## Interpretation

The number of apparently sufficient validation positives depends on the accepted performance loss and repeat-success requirement. Therefore do not promote 50–100 to a universal sufficient range. Report the full sensitivity table and conditional cell results. More data generally improved the average reference-loss curves in the original experiment; this sensitivity analysis evaluates how a chosen pass/fail definition changes conclusions, not a new learning algorithm.

The independent reference and test samples remain finite (5000 observations per class each). This analysis does not remove Monte Carlo uncertainty in their thresholds or metrics. Numerical recommendations would require additional confirmation; the review can instead report conditional sensitivity illustrations.

## Verification and outputs

Original 0.02/90% range decisions reproduced exactly for all 144 cells. Success monotonically increases as the loss tolerance is relaxed and decreases as required success is tightened. No new fitting occurred. Files: tolerance_overview.csv, tolerance_ranges.csv, tolerance_cells.csv, tolerance_per_fit.csv, tolerance_quality_context.csv, tolerance_verification.json, tolerance_sensitivity.png.
