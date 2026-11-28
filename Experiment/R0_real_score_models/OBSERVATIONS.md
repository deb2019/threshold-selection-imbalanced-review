## Main observations from this batch

- Gains depend on the learner within the same dataset. Plain LR on Blood improves from mean test F1 0.1699 to 0.5245, whereas plain RF changes from 0.4501 to 0.4450.
- Severe imbalance does not imply the largest gain. Credit has source IR 577.88:1, yet plain RF gains only 0.0113 F1 on average; Blood has IR 3.20:1 and plain LR gains 0.3546. This is descriptive, not an isolated test of IR.
- Tiny validation minority counts accompany substantial variation: Infrared has only 6–7 validation positives; plain LR mean F1 decreases by 0.0556 while RF increases by 0.1855. These observations motivate reporting stability, but do not establish its cause.
- Objectives matter. On Credit, plain LR's F1-tuned policy has mean F1 0.6944 and BA 0.8332; its BA-tuned policy has F1 0.0595 and BA 0.9281. Both use validation selection, not test optimisation.
- The minimal BETH baseline performs poorly under its supplied shift: plain LR F1 rises from 0 to 0.0725, and RF from 0.0008 to 0.0030. This does not demonstrate that thresholding in general fails under shift: the feature restriction and model quality are material limitations.

