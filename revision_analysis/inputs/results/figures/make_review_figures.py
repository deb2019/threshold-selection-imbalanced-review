import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams['font.family'] = 'DejaVu Sans'
INK = '#1f2933'; MUTED = '#52606d'
BLUE = '#2b5d84'; BLUE_L = '#e8f0f7'
ORANGE = '#c0662b'; ORANGE_L = '#fbeee4'
GREEN = '#3d7a5a'; GREEN_L = '#e7f2ec'
GREY_L = '#f2f3f5'; RED = '#b23b3b'

def box(ax, x, y, w, h, fc, ec, lw=1.4, r=0.08):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0.0,rounding_size={r}',
                                fc=fc, ec=ec, lw=lw))

def arrow(ax, x1, y1, x2, y2, c=MUTED, lw=1.4, ls='-', ms=12):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=ms,
                                 lw=lw, color=c, linestyle=ls, shrinkA=0, shrinkB=0))

def text(ax, x, y, s, size=10, weight='normal', color=INK, ha='center', va='center', style='normal', ls=1.3):
    ax.text(x, y, s, fontsize=size*1.12, fontweight=weight, color=color, ha=ha, va=va,
            style=style, linespacing=ls)

# ---------------------------------------------------------------- Figure 1: taxonomy
def taxonomy(path):
    W, H = 8.4, 5.7
    fig = plt.figure(figsize=(W, H), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')

    # top: score -> decision rule
    box(ax, 1.7, 4.95, 5.0, 0.55, GREY_L, INK)
    text(ax, 4.2, 5.225, 'Classifier score s(x)  →  decision rule  ŷ = 1{s(x) ≥ t}', 9.5, 'bold')
    text(ax, 0.2, 4.72, 'Primary axis: decision objective', 8.4, color=MUTED, style='italic', ha='left')

    cols = [
        (0.15, 'Metric-driven', BLUE, BLUE_L,
         ['Targets: F1, Fβ, BA (≡ Youden J),', 'G-mean, MCC, Cohen’s κ',
          '', 'Analytical: t* = F1*/2 under', 'calibrated posteriors [19];', 'MCC rule [36]; BA vs. prevalence [39]',
          '', 'Empirical: search over candidate', 'cutoffs on validation data [37, 38]',
          '', 'Bridge: diagnostic cut-points [12]']),
        (2.95, 'Cost-driven', ORANGE, ORANGE_L,
         ['Bayes rule on target posterior:', r't = $C_{\mathrm{FP}}\,/\,(C_{\mathrm{FP}}+C_{\mathrm{FN}})$ [40]',
          '', 'Empirical cost selection', 'on labelled data [41]',
          '', 'Instance-dependent costs [40]',
          '', 'Supported by calibration [9, 27, 28]', 'and prior correction [23–26]']),
        (5.75, 'Constraint-driven', GREEN, GREEN_L,
         ['Limits: FPR ≤ α, recall floor,', 'alert / workload budget',
          '', 'Empirical feasibility on', 'validation data',
          '', 'Population control: NP order', 'statistic [32, 33]; risk control [34, 35]',
          '', 'Coupled regional limits:', 'OTLP (MILP) [42]']),
    ]
    cw, top, ch = 2.5, 4.5, 2.55
    for x, title, ec, fc, lines in cols:
        box(ax, x, top - ch, cw, ch, fc, ec, lw=1.6)
        ax.add_patch(FancyBboxPatch((x, top - 0.42), cw, 0.42, boxstyle='round,pad=0.0,rounding_size=0.08',
                                    fc=ec, ec=ec, lw=1.6))
        text(ax, x + cw / 2, top - 0.21, title, 10.5, 'bold', 'white')
        y = top - 0.62
        for ln in lines:
            if ln:
                text(ax, x + 0.1, y, ln, 7.7, ha='left')
                y -= 0.205
            else:
                y -= 0.09
        arrow(ax, 4.2, 4.95, x + cw / 2, top + 0.02, c=MUTED, lw=1.1, ms=10)

    # bottom: cross-cutting axes
    yb, hb = 0.18, 1.55
    box(ax, 0.15, yb, 8.1, hb, '#ffffff', MUTED, lw=1.0)
    text(ax, 4.2, yb + hb - 0.2, 'Cross-cutting axes (Table 7); one method can carry several tags', 9, 'bold', MUTED)
    axes = [
        ('Selection\nmechanism', 'analytical rule\nexact sweep\nMILP / optimisation\nrepeated subsets\n(GHOST [43], bagging [44])'),
        ('Score\nrequirement', 'ranking only\nestimated probability\ntarget posterior\nprior-corrected score'),
        ('Granularity', 'global cutoff\nregional\ngroup-wise [46]\ninstance-dependent\nreject option [47]'),
        ('Adaptation', 'static\nbatch prior shift [23]\nonline update [45]'),
        ('Evidence /\nguarantee', 'population result\nfinite-sample bound\nempirical optimum\nheuristic'),
    ]
    aw = 8.1 / 5
    for k, (h, v) in enumerate(axes):
        cx = 0.15 + aw * k + aw / 2
        text(ax, cx, yb + hb - 0.52, h, 8.0, 'bold', ls=1.05)
        text(ax, cx, yb + 0.47, v, 7.1, color=MUTED, ls=1.2)
        if k:
            ax.plot([0.15 + aw * k] * 2, [yb + 0.12, yb + hb - 0.38], color='#d5d9de', lw=0.8)
    for x, _, ec, _, _ in cols:
        arrow(ax, x + cw / 2, top - ch, x + cw / 2, yb + hb + 0.02, c='#9aa5b1', lw=1.0, ls=(0, (3, 2)), ms=9)
    fig.savefig(path, dpi=300, facecolor='white'); plt.close(fig)

# ---------------------------------------------------------------- Figure 2: data roles
def pipeline(path):
    W, H = 8.4, 4.6
    fig = plt.figure(figsize=(W, H), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')

    # full data and split
    box(ax, 0.15, 3.55, 1.7, 0.8, GREY_L, INK)
    text(ax, 1.0, 3.95, 'Available data\n(independent units,\ngroups, time)', 8.2, ls=1.2)
    arrow(ax, 1.85, 3.95, 2.35, 3.95)
    box(ax, 2.35, 3.6, 1.55, 0.7, GREY_L, INK)
    text(ax, 3.125, 3.95, 'Outer split by\nunit / time', 8.2, 'bold', ls=1.2)

    # test branch (top right)
    arrow(ax, 3.9, 4.1, 6.55, 4.1, c=ORANGE)
    text(ax, 5.2, 4.25, 'set aside first; not used in development', 7.0, color=ORANGE, style='italic')
    box(ax, 6.55, 3.75, 1.7, 0.7, ORANGE_L, ORANGE, lw=1.6)
    text(ax, 7.4, 4.1, r'$\mathbf{D}_{\mathbf{test}}$'+'\nouter test units', 8.4, 'bold', ORANGE, ls=1.2)

    # development branch
    arrow(ax, 3.125, 3.6, 3.125, 3.15)
    text(ax, 3.3, 3.37, 'development data', 7.4, color=MUTED, ha='left', style='italic')

    y0, h0, w0 = 1.75, 1.35, 1.85
    stages = [
        (0.2, r'$\mathbf{D}_{\mathbf{fit}}$', 'fit preprocessing\nand model;\noversampling or\nclass weights here only', BLUE, BLUE_L),
        (2.2, r'$\mathbf{D}_{\mathbf{cal}}$  (optional)', 'fit calibrator on\nout-of-sample scores;\nprior correction\nif required', BLUE, BLUE_L),
        (4.2, r'$\mathbf{D}_{\mathbf{sel}}$', 'choose cutoff for the\nobjective: exact sweep,\ntie rule, endpoint\npolicy', BLUE, BLUE_L),
    ]
    for x, t1, t2, ec, fc in stages:
        box(ax, x, y0, w0, h0, fc, ec, lw=1.6)
        text(ax, x + w0 / 2, y0 + h0 - 0.22, t1, 9, 'bold', ec)
        text(ax, x + w0 / 2, y0 + 0.5, t2, 7.6, ls=1.2)
    ax.plot([1.125, 5.125], [3.15, 3.15], color=MUTED, lw=1.2)
    for x in (1.125, 3.125, 5.125):
        arrow(ax, x, 3.15, x, y0 + h0 + 0.01, lw=1.2, ms=10)
    arrow(ax, 2.05, y0 + h0 / 2, 2.2, y0 + h0 / 2, lw=1.2, ms=9)
    arrow(ax, 4.05, y0 + h0 / 2, 4.2, y0 + h0 / 2, lw=1.2, ms=9)
    text(ax, 2.125, y0 - 0.15, 'scores', 7.2, color=MUTED, style='italic')
    text(ax, 4.125, y0 - 0.15, 'scores / probabilities', 7.2, color=MUTED, style='italic')

    # frozen procedure
    arrow(ax, 6.05, y0 + h0 / 2, 6.55, y0 + h0 / 2)
    box(ax, 6.55, y0 + 0.2, 1.7, h0 - 0.4, GREEN_L, GREEN, lw=1.6)
    text(ax, 7.4, y0 + h0 / 2, 'Frozen procedure\n(model, calibrator,\ncutoff)', 8.2, 'bold', GREEN, ls=1.2)
    arrow(ax, 7.4, 3.75, 7.4, y0 + h0 - 0.18, c=ORANGE)
    text(ax, 7.5, 3.38, 'evaluate once', 7.4, color=ORANGE, ha='left', style='italic')

    # report
    arrow(ax, 7.4, y0 + 0.2, 7.4, 1.25)
    box(ax, 5.1, 0.55, 3.15, 0.7, '#ffffff', MUTED, lw=1.0)
    text(ax, 6.675, 0.9, 'Report: class counts per role, objective,\nconfusion counts, uncertainty, guarantee scope', 7.6, ls=1.2)

    # leakage warnings
    box(ax, 0.15, 0.15, 4.75, 1.3, '#fdf3f3', RED, lw=1.0)
    text(ax, 0.3, 1.25, 'Common leakage routes to avoid', 8.4, 'bold', RED, ha='left')
    warns = ['✗  resampling the whole dataset before the outer split',
             '✗  choosing the cutoff on the scores used to fit the model',
             '✗  using test labels to pick cutoffs, metrics or reported subsets',
             '✗  counting copied or synthetic positives as selection evidence']
    for k, wn in enumerate(warns):
        text(ax, 0.3, 0.98 - k * 0.22, wn, 7.5, color=INK, ha='left')
    fig.savefig(path, dpi=300, facecolor='white'); plt.close(fig)

taxonomy('Figure1_taxonomy.png')
pipeline('Figure2_data_roles.png')
