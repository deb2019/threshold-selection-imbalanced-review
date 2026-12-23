ONLINE RESOURCE 2 — JSTP REVISION ANALYSES
Threshold Selection for Imbalanced Binary Classification: A Methodological Review with Synthetic and Real-Data Illustrations
Journal: Journal of Statistical Theory and Practice
Authors: Debashis Roy, Anandarup Roy and Utpal Roy
Correspondence: Debashis Roy, Department of Computer and System Sciences,
Visva-Bharati, Santiniketan, India; debashisjcc@gmail.com

SCOPE
This package reproduces the added exploratory statistical summaries and
Figures 1–5 and S1 from saved experiment outputs. It does not train models,
replace the full experimental repository, supply original individual-level
datasets, or reconstruct undocumented preprocessing. The underlying source
archive was threshold-selection-imbalanced-review_final_github_repo.zip,
provided by the author. Source repository:
https://github.com/deb2019/threshold-selection-imbalanced-review

REPRODUCE
From this extracted directory, in Python with requirements.txt installed:
python code/reanalyse_and_plot.py --repo inputs --out reproduced
The script writes analysis CSV/JSON files and EPS/PDF/PNG figures. No network
access is needed after installing dependencies. The original conceptual
figure script is retained in inputs and loaded by the revision script.

CONTENTS
inputs/          Saved inputs at their original repository-relative paths.
code/            Runnable analysis and figure-generation script.
outputs/analysis Full-precision paired effects and sensitivity summaries.
outputs/figures  Fig1–Fig5 and FigS1 in EPS, PDF and 600-dpi PNG.
input_checksums.json  SHA-256 checksums identifying the saved input bytes.
requirements.txt     Versions used for this revision analysis.

INTERPRETATION
Seed and learner results are averaged within each of 57 minority-positive
tasks for the primary comparisons. There are three contrasts: tuning versus
default under plain training; weighted versus plain after F1 tuning; ROS
versus plain after F1 tuning. Wilcoxon tests are two-sided with the normal
approximation, zero differences omitted and no continuity correction.
Holm adjustment is within each three-contrast analysis. Mean-effect intervals
use 50,000 percentile bootstrap resamples with seed 20261220. Equal weighting
of 53 provisional source families is a sensitivity analysis; this mapping
does not establish independence. Sign tests and learner-specific effects
are also provided. Non-significance is not proof of equivalence.

Synthetic ranges summarise five fit-level fractions, each based on ten
validation draws. They are descriptive ranges, not confidence intervals.
Figure 3 uses 114 task–learner conditions for descriptive display; these are
not 114 independent datasets. Figure 5 separates row and auction sampling.

PUBLICATION FILES
Upload the main manuscript separately. Online Resource 1 is ESM_1.pdf.
This ZIP is Online Resource 2. For separate artwork upload, use the EPS
files from outputs/figures; PDF vector versions are also supplied.
