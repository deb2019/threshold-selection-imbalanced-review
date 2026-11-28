# Twelve-dataset exploratory threshold benchmark — 31 October 2026

Completed: **12 datasets, 3 seeds, 216 model fits, 720 threshold-policy evaluations**. Nine datasets were added to the earlier three-dataset pilot. The protocol and learners were retained. This is a baseline benchmark accompanying the review, not a finished named-method comparison.

## Main observations from this batch

- Gains depend on the learner within the same dataset. Plain LR on Blood improves from mean test F1 0.1699 to 0.5245, whereas plain RF changes from 0.4501 to 0.4450.
- Severe imbalance does not imply the largest gain. Credit has source IR 577.88:1, yet plain RF gains only 0.0113 F1 on average; Blood has IR 3.20:1 and plain LR gains 0.3546. This is descriptive, not an isolated test of IR.
- Tiny validation minority counts accompany substantial variation: Infrared has only 6–7 validation positives; plain LR mean F1 decreases by 0.0556 while RF increases by 0.1855. These observations motivate reporting stability, but do not establish its cause.
- Objectives matter. On Credit, plain LR's F1-tuned policy has mean F1 0.6944 and BA 0.8332; its BA-tuned policy has F1 0.0595 and BA 0.9281. Both use validation selection, not test optimisation.
- The minimal BETH baseline performs poorly under its supplied shift: plain LR F1 rises from 0 to 0.0725, and RF from 0.0008 to 0.0030. This does not demonstrate that thresholding in general fails under shift: the feature restriction and model quality are material limitations.

## Reading the results

Each gain is tuned test performance minus default-threshold test performance for the same fitted model and seed. F1 selection is judged by F1; balanced-accuracy selection by balanced accuracy. Seed minima/maxima are descriptive ranges, not confidence intervals. Fixed and chronological test partitions recur across seeds. No seed-level significance tests are used.

BETH is a separate supplied-split distribution-shift case; its positive class is fixed as sus=1. Intrusion is a separate exploratory random-flow evaluation with unresolved session dependence. Airline uses an already preprocessed source and concurrent ratings. These limitations preclude a pooled deployment-performance claim.

## Dataset size and class counts

Source IR for APS, CARAVAN and BETH describes concatenated supplied partitions. For BETH it is especially misleading as a training-imbalance description: consult the partition counts in all_results.csv. The training IR column below is the minimum over the three seeds, before weighting/oversampling.

| Dataset | Source N | Source IR | Min training IR | Validation minority range |
|---|---:|---:|---:|---:|
| airline | 1,324 | 1.31 | 1.31 | 115–115 |
| aps | 76,000 | 54.27 | 59.00 | 250–250 |
| beth | 1,141,078 | 5.58 | 600.37 | 786–786 |
| blood | 748 | 3.20 | 3.23 | 36–36 |
| caravan | 9,822 | 15.76 | 15.73 | 87–87 |
| cervical | 858 | 14.60 | 14.58 | 11–11 |
| credit | 284,807 | 577.88 | 473.68 | 57–57 |
| infrared | 1,020 | 30.88 | 29.60 | 6–7 |
| intrusion | 170,366 | 77.15 | 77.15 | 436–436 |
| ozone | 2,534 | 14.84 | 11.56 | 21–21 |
| shill | 6,321 | 8.36 | 8.17 | 120–134 |
| shoppers | 12,330 | 5.46 | 5.46 | 381–382 |

## plain: paired performance changes

| Dataset | Learner | ΔF1 mean [min, max] | ΔBA mean [min, max] |
|---|---|---:|---:|
| airline | LR | +0.0029 [-0.0080, +0.0120] | +0.0014 [-0.0067, +0.0120] |
| airline | RF | -0.0028 [-0.0104, +0.0060] | -0.0026 [-0.0098, +0.0055] |
| aps | LR | +0.0104 [-0.0102, +0.0215] | +0.1055 [+0.0992, +0.1094] |
| aps | RF | +0.0572 [+0.0510, +0.0659] | +0.1289 [+0.1235, +0.1367] |
| beth | LR | +0.0725 [+0.0725, +0.0725] | -0.0941 [-0.0941, -0.0941] |
| beth | RF | +0.0021 [+0.0018, +0.0026] | -0.0289 [-0.0292, -0.0287] |
| blood | LR | +0.3546 [+0.2198, +0.4602] | +0.1484 [+0.0943, +0.1981] |
| blood | RF | -0.0051 [-0.0424, +0.0449] | -0.0032 [-0.0183, +0.0256] |
| caravan | LR | +0.1865 [+0.1799, +0.1940] | +0.1536 [+0.1471, +0.1614] |
| caravan | RF | +0.1551 [+0.1444, +0.1629] | +0.1265 [+0.1115, +0.1428] |
| cervical | LR | +0.1289 [+0.0952, +0.1739] | +0.0289 [-0.0232, +0.0774] |
| cervical | RF | +0.1187 [+0.0000, +0.2449] | +0.0479 [+0.0195, +0.0793] |
| credit | LR | +0.0743 [+0.0743, +0.0743] | +0.1616 [+0.1616, +0.1616] |
| credit | RF | +0.0113 [-0.0184, +0.0397] | +0.0874 [+0.0785, +0.0956] |
| infrared | LR | -0.0556 [-0.1061, +0.0000] | +0.1128 [+0.0455, +0.1591] |
| infrared | RF | +0.1855 [+0.0000, +0.3000] | +0.1473 [+0.0657, +0.2096] |
| intrusion | LR | +0.0258 [+0.0223, +0.0281] | +0.0437 [+0.0363, +0.0503] |
| intrusion | RF | -0.0004 [-0.0012, +0.0011] | +0.0078 [+0.0063, +0.0103] |
| ozone | LR | +0.0855 [+0.0855, +0.0855] | +0.2428 [+0.2428, +0.2428] |
| ozone | RF | +0.1688 [+0.0529, +0.2884] | +0.3058 [+0.2207, +0.3546] |
| shill | LR | +0.0317 [+0.0034, +0.0460] | +0.0575 [+0.0545, +0.0599] |
| shill | RF | +0.0010 [-0.0036, +0.0035] | -0.0019 [-0.0050, +0.0029] |
| shoppers | LR | +0.1143 [+0.1046, +0.1264] | +0.1252 [+0.1208, +0.1335] |
| shoppers | RF | +0.0404 [+0.0268, +0.0509] | +0.0896 [+0.0800, +0.1022] |

## weighted: paired performance changes

| Dataset | Learner | ΔF1 mean [min, max] | ΔBA mean [min, max] |
|---|---|---:|---:|
| airline | LR | +0.0055 [+0.0047, +0.0064] | +0.0050 [+0.0044, +0.0055] |
| airline | RF | +0.0021 [+0.0000, +0.0042] | +0.0025 [+0.0000, +0.0064] |
| aps | LR | +0.1012 [+0.0957, +0.1056] | +0.0069 [+0.0050, +0.0082] |
| aps | RF | +0.0629 [+0.0485, +0.0752] | +0.1583 [+0.1514, +0.1646] |
| beth | LR | -0.8878 [-0.8878, -0.8878] | -0.2971 [-0.2971, -0.2971] |
| beth | RF | -0.0543 [-0.0578, -0.0525] | +0.0253 [+0.0244, +0.0258] |
| blood | LR | +0.0165 [+0.0056, +0.0313] | +0.0117 [+0.0044, +0.0183] |
| blood | RF | -0.0630 [-0.0905, -0.0351] | -0.0402 [-0.0607, -0.0080] |
| caravan | LR | +0.0106 [-0.0047, +0.0203] | +0.0062 [+0.0033, +0.0099] |
| caravan | RF | +0.0567 [+0.0358, +0.0825] | +0.1085 [+0.1063, +0.1118] |
| cervical | LR | -0.0286 [-0.0549, -0.0030] | -0.0508 [-0.1378, +0.0042] |
| cervical | RF | +0.0779 [+0.0028, +0.1538] | +0.0343 [-0.0257, +0.1206] |
| credit | LR | +0.6910 [+0.6910, +0.6910] | +0.0011 [+0.0011, +0.0011] |
| credit | RF | +0.0282 [+0.0177, +0.0397] | +0.0824 [+0.0788, +0.0886] |
| infrared | LR | +0.0444 [-0.0727, +0.2451] | -0.0194 [-0.0404, +0.0126] |
| infrared | RF | -0.0305 [-0.0606, +0.0000] | +0.0884 [+0.0682, +0.1187] |
| intrusion | LR | +0.2395 [+0.2227, +0.2503] | +0.0014 [-0.0015, +0.0051] |
| intrusion | RF | -0.0019 [-0.0034, +0.0000] | +0.0047 [+0.0017, +0.0087] |
| ozone | LR | +0.0124 [+0.0124, +0.0124] | -0.0279 [-0.0279, -0.0279] |
| ozone | RF | +0.0362 [-0.0101, +0.1188] | +0.2044 [+0.1883, +0.2294] |
| shill | LR | -0.0023 [-0.0068, +0.0000] | -0.0022 [-0.0067, +0.0000] |
| shill | RF | +0.0027 [-0.0059, +0.0108] | +0.0000 [-0.0004, +0.0004] |
| shoppers | LR | +0.0138 [-0.0069, +0.0345] | -0.0012 [-0.0013, -0.0010] |
| shoppers | RF | +0.0081 [-0.0066, +0.0315] | +0.0586 [+0.0441, +0.0846] |

## ros: paired performance changes

| Dataset | Learner | ΔF1 mean [min, max] | ΔBA mean [min, max] |
|---|---|---:|---:|
| airline | LR | +0.0004 [-0.0042, +0.0054] | -0.0015 [-0.0034, +0.0000] |
| airline | RF | -0.0014 [-0.0049, +0.0040] | -0.0018 [-0.0044, +0.0033] |
| aps | LR | +0.1031 [+0.0997, +0.1059] | +0.0065 [+0.0053, +0.0080] |
| aps | RF | +0.0089 [+0.0064, +0.0134] | +0.1100 [+0.1026, +0.1211] |
| beth | LR | -0.8877 [-0.8879, -0.8875] | -0.2026 [-0.2970, -0.0138] |
| beth | RF | -0.0527 [-0.0533, -0.0523] | +0.0257 [+0.0257, +0.0257] |
| blood | LR | +0.0089 [-0.0119, +0.0246] | -0.0002 [-0.0132, +0.0139] |
| blood | RF | -0.0180 [-0.0489, +0.0050] | -0.0015 [-0.0088, +0.0044] |
| caravan | LR | +0.0156 [-0.0071, +0.0444] | +0.0023 [+0.0000, +0.0058] |
| caravan | RF | +0.0406 [+0.0244, +0.0666] | +0.0965 [+0.0780, +0.1140] |
| cervical | LR | -0.0302 [-0.0505, +0.0086] | -0.0467 [-0.1327, +0.0167] |
| cervical | RF | -0.1493 [-0.2727, +0.0327] | -0.0244 [-0.0906, +0.0519] |
| credit | LR | +0.6963 [+0.6919, +0.6989] | +0.0012 [+0.0010, +0.0014] |
| credit | RF | +0.0043 [-0.0040, +0.0141] | +0.0694 [+0.0606, +0.0821] |
| infrared | LR | -0.0456 [-0.2000, +0.1026] | -0.0261 [-0.0455, +0.0051] |
| infrared | RF | +0.0000 [+0.0000, +0.0000] | +0.0337 [-0.0025, +0.0606] |
| intrusion | LR | +0.2590 [+0.2526, +0.2716] | +0.0029 [+0.0009, +0.0049] |
| intrusion | RF | -0.0011 [-0.0034, +0.0011] | +0.0027 [+0.0010, +0.0051] |
| ozone | LR | -0.0069 [-0.0119, -0.0029] | -0.0187 [-0.0279, -0.0065] |
| ozone | RF | -0.0275 [-0.0498, +0.0148] | +0.1241 [+0.0714, +0.1570] |
| shill | LR | -0.0065 [-0.0097, -0.0030] | -0.0028 [-0.0067, -0.0004] |
| shill | RF | +0.0162 [-0.0010, +0.0301] | +0.0016 [-0.0017, +0.0040] |
| shoppers | LR | +0.0182 [+0.0073, +0.0276] | +0.0005 [-0.0016, +0.0046] |
| shoppers | RF | +0.0031 [-0.0005, +0.0057] | +0.0418 [+0.0374, +0.0440] |

## Quality checks and interpretation

Exactly 60 policy rows per dataset, with unique dataset/seed/learner/regime/policy keys and finite metrics. Recorded estimator-warning fits: 0. Original warning status and exact timing are unavailable for 20 fits recovered from saved predictions after an interrupted run; this is explicitly marked in all_results.csv. Total fits: 216. Any warnings are retained in fit_warnings.csv. Predictions and split indices are preserved.

The plot isolates plain-training F1 gains; each dot is one dataset mean over three seeds. It does not establish a causal effect of sample size or imbalance ratio. Dataset difficulty, feature quality, model choice and source differences remain confounded. N, IR and minority count are mathematically linked.

Negative gains are retained. A validation-optimal threshold need not improve test performance. Small validation-minority counts should be reported alongside threshold and gain ranges, without attributing every failure to sample size.

Next scientific step: freeze the scope of this empirical appendix, audit source/proxy/session issues, and add literature-grounded named methods only where their assumptions match. A controlled N×IR study would require a separate prespecified sampling design with fixed evaluation populations; it has not been run here. No calibration, GHOST, OTLP, OECV or ABTC comparison is claimed.

## Files

all_results.csv contains all metrics and partition counts; paired_gains.csv contains matched differences; gain_summary.csv contains seed summaries; dataset_summary.csv records sample context. results/ preserves scores and indices. README.md is the full protocol. PILOT_REPORT.md is the historical three-dataset pilot, not the current execution status.
