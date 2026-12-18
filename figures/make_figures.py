#!/usr/bin/env python3
"""Render all 16 figures for the SCP structured-cancellation paper.

Data source: frozen experimental records only
  data/raw_runs.csv (3000 rows, md5 4ec6369d69674fb06bf78486ae4f1e39)
  data/summary.json (scripts/analyze.py; medians, IQR, bootstrap 95% CI,
                     seed 20261219, 10000 resamples)
Layout references: figure_refs_high/ref01-ref16.png (ChatGPT High batch).
No number is taken from any reference image; every plotted value is read
from the frozen files above and checked by assertions below.
"""
import hashlib
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "figures")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- data load
raw_path = os.path.join(BASE, "data", "raw_runs.csv")
md5 = hashlib.md5(open(raw_path, "rb").read()).hexdigest()
assert md5 == "4ec6369d69674fb06bf78486ae4f1e39", md5
df = pd.read_csv(raw_path)
summ = json.load(open(os.path.join(BASE, "data", "summary.json")))
cells = summ["cells"]

SCEN = ["S0", "S1", "S2", "S3", "S4"]
MECH = ["A", "B", "C"]
JDKS = [21, 25]

# ------------------------------------------------------------- assertions
assert len(df) == 3000, len(df)
assert int(df["timeout"].sum()) == 0
assert summ["total_rows"] == 3000 and summ["seed"] == 20261219
assert summ["bootstrap_resamples"] == 10000


def cell(s, m, j):
    return cells[f"{s}|{m}|jdk{j}"]


# completeness matrix (PHASE1_REPORT frozen table)
expect_term = {
    ("S0", "A"): 100, ("S0", "B"): 100, ("S0", "C"): 0,
    ("S1", "A"): 100, ("S1", "B"): 100, ("S1", "C"): 0,
    ("S2", "A"): 100, ("S2", "C"): 100,
    ("S3", "A"): 100, ("S3", "B"): 100, ("S3", "C"): 0,
    ("S4", "A"): 100, ("S4", "B"): 100, ("S4", "C"): 0,
}
for (s, m), v in expect_term.items():
    for j in JDKS:
        got = cell(s, m, j)["complete_reps_term_in_window"]
        assert got == v, (s, m, j, got, v)
assert cell("S2", "B", 21)["complete_reps_term_in_window"] == 100
assert cell("S2", "B", 25)["complete_reps_term_in_window"] == 98
for s in SCEN:
    for m in MECH:
        for j in JDKS:
            ce = cell(s, m, j)["complete_reps_cancel_effective"]
            want = 0 if (s == "S2" or m == "C") else 100
            assert ce == want, (s, m, j, ce, want)
# leakage
assert cell("S2", "B", 25)["leaked_total"] == 2
for s, tot in [("S0", 300), ("S1", 1500), ("S3", 500), ("S4", 800)]:
    for j in JDKS:
        assert cell(s, "C", j)["leaked_total"] == tot, (s, j)
for s in SCEN:
    for m in ["A", "B"]:
        for j in JDKS:
            if (s, m, j) == ("S2", "B", 25):
                continue
            assert cell(s, m, j)["leaked_total"] == 0, (s, m, j)
# S2 B JDK25 anomaly rows
anom = df[(df.scenario == "S2") & (df.mechanism == "B") & (df.jdk_major == 25)
          & (df.term_in_window_n < df.term_in_window_d)]
assert sorted(anom["rep"].tolist()) == [31, 61], anom["rep"].tolist()
assert (anom["term_in_window_n"] == 4).all() and (anom["leaked"] == 1).all()
# median spot checks against PHASE1_REPORT
spots = [
    ("S0", "A", 21, "cancel_latency_ms", 0.295), ("S0", "A", 21, "cleanup_time_ms", 5.4425),
    ("S3", "A", 21, "cleanup_time_ms", 300.6785), ("S3", "B", 25, "cancel_latency_ms", 0.501),
    ("S2", "A", 21, "cancel_latency_ms", 1499.985), ("S2", "C", 21, "cleanup_time_ms", 500.017),
    ("S4", "A", 21, "cancel_latency_ms", 5.872), ("S4", "B", 25, "cancel_latency_ms", 6.165),
    ("S1", "B", 21, "cleanup_time_ms", 5.376), ("S4", "B", 21, "total_close_ms", 11.487),
]
for s, m, j, k, v in spots:
    got = cell(s, m, j)[k]["median"]
    assert abs(got - v) < 0.01, (s, m, j, k, got, v)
# hypothesis checks all pass
for j in ["jdk21", "jdk25"]:
    hc = summ["hypothesis_checks"][j]
    assert all(v["pass"] for v in hc["H1"].values())
    assert hc["H2"]["A"]["pass"] and hc["H2"]["B"]["pass"]
    assert hc["H3"]["pass"]
# max JDK median difference (H4 bound)
maxdiff = 0.0
for s in SCEN:
    for m in MECH:
        for k in ["cancel_latency_ms", "cleanup_time_ms", "total_close_ms"]:
            a, b = cell(s, m, 21)[k]["median"], cell(s, m, 25)[k]["median"]
            if a is not None and b is not None:
                maxdiff = max(maxdiff, abs(b - a))
assert maxdiff <= 0.1215, maxdiff
# S3 cleanup share of total close > 99.8%
for m in ["A", "B"]:
    for j in JDKS:
        share = cell("S3", m, j)["cleanup_time_ms"]["median"] / cell("S3", m, j)["total_close_ms"]["median"]
        assert share > 0.998, (m, j, share)
print(f"ASSERTIONS PASSED: md5={md5} rows=3000 max|JDK diff|={maxdiff:.3f} ms")

# ------------------------------------------------------------------ style
COL = {"A": "#1f4e79", "B": "#7f9dbd", "C": "#b34a3c"}
OLIVE, GRAY, DARK = "#6a7f4f", "#8a8378", "#1a2a3a"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5,
    "axes.titlesize": 9, "axes.labelsize": 8.5,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "axes.edgecolor": "#555555", "axes.linewidth": 0.8,
    "savefig.bbox": "tight", "savefig.dpi": 300,
})
SCEN_LBL = {"S0": "S0 pilot", "S1": "S1 fan-out", "S2": "S2 ignore-\ninterrupt",
            "S3": "S3 slow\ncleanup", "S4": "S4 nested"}
MECH_LBL = {"A": "A structured", "B": "B explicit", "C": "C collect-only"}


def save(fig, n):
    fig.savefig(os.path.join(OUT, f"fig{n:02d}.pdf"))
    fig.savefig(os.path.join(OUT, f"fig{n:02d}.png"))
    plt.close(fig)
    print(f"fig{n:02d} written")


def box(ax, x, y, w, h, text, fc, tc="white", fs=8.5, ec=DARK, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.02",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc,
            fontsize=fs, fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=10, color=DARK, lw=1.0))


# ------------------------------------------------------------- Fig. 1
fig, ax = plt.subplots(figsize=(6.9, 3.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis("off")
layers = [
    ("Scenario", "#1f4e79", [("S0 pilot replica\n1 failer + 3 siblings", "#7f9dbd"),
                             ("S1 wide fan-out\n1 + 15 siblings", "#7f9dbd"),
                             ("S2 ignore interrupt\n5 busy loops, 1500 ms", "#7f9dbd"),
                             ("S3 slow cleanup\n300 ms cleanup", "#7f9dbd"),
                             ("S4 nested scopes\n3 branches x 3 leaves", "#7f9dbd")]),
    ("Mechanism", "#b34a3c", [("A StructuredTaskScope\n(JEP 453 / 505 preview)", "#6a7f4f"),
                              ("B Future.cancel(true)\n+ awaitTermination", "#6a7f4f"),
                              ("C collect-only control\nno cancellation", "#6a7f4f")]),
    ("Probe", "#8a8378", [("t_fail\nfailure instant", "#b8b2a6"),
                          ("cleanup_entry\nper sibling", "#b8b2a6"),
                          ("terminated_at\nper sibling", "#b8b2a6"),
                          ("t_close\nmechanism return", "#b8b2a6"),
                          ("leak check\nt_close + 500 ms", "#b8b2a6")]),
    ("Data", "#1f4e79", [("raw_runs.csv\n3000 formal runs", "#7f9dbd"),
                         ("analyze.py\nseed 20261219", "#7f9dbd"),
                         ("summary.json\nmedians + bootstrap CI", "#7f9dbd")]),
]
y = 4.55
for name, lc, items in layers:
    box(ax, 0.05, y, 1.35, 0.72, name, lc, fs=9)
    n = len(items)
    w = 8.35 / n
    for i, (t, fc) in enumerate(items):
        box(ax, 1.55 + i * w, y, w - 0.12, 0.72, t, fc, tc=DARK, fs=7.2)
    if y > 0.5:
        arrow(ax, 5.2, y - 0.02, 5.2, y - 0.42)
    y -= 1.15
ax.text(5.2, 0.12, "5 scenarios x 3 mechanisms x 2 JDKs x 100 repetitions; identical subtasks and probes, only the cancellation mechanism differs",
        ha="center", fontsize=7.5, style="italic", color="#333333")
save(fig, 1)

# ------------------------------------------------------------- Fig. 2
fig, ax = plt.subplots(figsize=(6.9, 3.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
rqs = [
    ("RQ1 completeness", "S0,S1,S3,S4\nterm_in_window", "H1: A,B >= 99/100\nC <= 1/100"),
    ("RQ2 time split", "S1 vs S3\ncancel / cleanup", "H2: S3 cleanup >= 250\ncancel <= 50 ms"),
    ("RQ3 uncancellable", "S2\ncancel latency", "H3: both >= 1000 ms\nratio in [0.8, 1.25]"),
    ("RQ4 JDK contrast", "21 vs 25\nall metrics", "H4: explain only if\nCI excl. 0 and > 10 ms"),
]
for i, (rq, scen, gate) in enumerate(rqs):
    x = 0.15 + i * 2.48
    box(ax, x, 4.15, 2.3, 0.8, rq, "#1f4e79", fs=8.5)
    box(ax, x, 2.95, 2.3, 0.8, scen, "#7f9dbd", tc=DARK, fs=8)
    box(ax, x, 1.75, 2.3, 0.8, gate, "#6a7f4f", fs=8)
    arrow(ax, x + 1.15, 4.13, x + 1.15, 3.78)
    arrow(ax, x + 1.15, 2.93, x + 1.15, 2.58)
    arrow(ax, x + 1.15, 1.73, x + 1.15, 1.38)
box(ax, 1.2, 0.45, 3.4, 0.85, "Gate met: claim supported\nwithin synthetic scope", "#1f4e79", fs=8.5)
box(ax, 5.4, 0.45, 3.4, 0.85, "Gate missed: report actual counts\nand failure mode (no retuning)", "#b34a3c", fs=8.5)
ax.text(5.0, 0.12, "All thresholds frozen before the formal runs (EXPERIMENT_CONTRACT.md)",
        ha="center", fontsize=7.5, style="italic", color="#333333")
save(fig, 2)

# ------------------------------------------------------------- Fig. 3
fig, axes = plt.subplots(1, 2, figsize=(6.9, 3.2), sharey=True)
for ax, j in zip(axes, JDKS):
    x = np.arange(len(SCEN)); w = 0.26
    for i, m in enumerate(MECH):
        vals = [cell(s, m, j)["complete_reps_term_in_window"] for s in SCEN]
        ax.bar(x + (i - 1) * w, vals, w, color=COL[m], label=MECH_LBL[m], edgecolor="white")
    ax.axhline(99, color=DARK, ls="--", lw=1.0)
    ax.text(4.55, 99.6, "H1 gate 99", ha="right", fontsize=7.5)
    ax.set_xticks(x); ax.set_xticklabels(SCEN, fontsize=8.5)
    ax.set_ylim(0, 112); ax.set_title(f"JDK {j}")
    ax.set_ylabel("Complete repetitions (of 100)")
fig.legend(frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.04))
save(fig, 3)

# ------------------------------------------------------------- Fig. 4
rows, labels = [], []
for s in SCEN:
    for m in MECH:
        for j in JDKS:
            sub = df[(df.scenario == s) & (df.mechanism == m) & (df.jdk_major == j)].sort_values("rep")
            rows.append((sub["term_in_window_n"] / sub["term_in_window_d"]).to_numpy())
            labels.append(f"{s} {m} JDK{j}")
mat = np.vstack(rows)
fig, ax = plt.subplots(figsize=(6.9, 5.2))
im = ax.imshow(mat, aspect="auto", cmap="RdYlGn", vmin=0, vmax=1, interpolation="nearest")
ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=7)
ax.set_xlabel("Repetition"); ax.set_xticks([0, 24, 49, 74, 99]); ax.set_xticklabels([1, 25, 50, 75, 100])
for r in range(5, 30, 6):
    ax.axhline(r - 0.5, color="white", lw=1.2)
cb = fig.colorbar(im, ax=ax, shrink=0.9)
cb.set_label("Siblings terminated in window (fraction)")
ax.annotate("S2 B JDK25: reps 31, 61 at 4/5", xy=(60, 16), xytext=(38, 10.5),
            fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.9))
save(fig, 4)

# ------------------------------------------------------------- Fig. 5
fig, axes = plt.subplots(1, 2, figsize=(6.9, 3.3), sharey=True)
for ax, j in zip(axes, JDKS):
    x = np.arange(len(SCEN)); w = 0.13
    for i, m in enumerate(MECH):
        term = [cell(s, m, j)["complete_reps_term_in_window"] for s in SCEN]
        ce = [cell(s, m, j)["complete_reps_cancel_effective"] for s in SCEN]
        ax.bar(x + (i * 2 - 2) * w, term, w, color=COL[m], edgecolor="white")
        ax.bar(x + (i * 2 - 1) * w, ce, w, color=COL[m], alpha=0.45, hatch="///", edgecolor="white")
    ax.set_xticks(x); ax.set_xticklabels(SCEN, fontsize=8.5)
    ax.set_ylim(0, 118); ax.set_title(f"JDK {j}")
    ax.set_ylabel("Complete repetitions (of 100)")
axes[1].annotate("S2: window-complete\nby natural finish,\ncancel-effective 0", xy=(2.1, 100), xytext=(2.9, 62),
                 fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.9))
handles = [plt.Rectangle((0, 0), 1, 1, color=COL[m]) for m in MECH] + \
          [plt.Rectangle((0, 0), 1, 1, color="#888888", alpha=0.45, hatch="///")]
axes[0].legend(handles, [MECH_LBL[m] for m in MECH] + ["cancel-effective (hatched)"],
               frameon=False, loc="upper left", fontsize=7.5)
save(fig, 5)

# ------------------------------------------------------------- Fig. 6
fig, axes = plt.subplots(2, 5, figsize=(6.9, 4.4), sharex=True)
for r, j in enumerate(JDKS):
    for c, s in enumerate(SCEN):
        ax = axes[r][c]
        totals = [cell(s, m, j)["total_close_ms"]["median"] for m in MECH
                  if cell(s, m, j)["cancel_latency_ms"]["median"] is not None]
        ymax = max(totals) * 1.18
        for i, m in enumerate(MECH):
            cl = cell(s, m, j)["cancel_latency_ms"]; cu = cell(s, m, j)["cleanup_time_ms"]
            if cl["median"] is None:
                ax.plot([i], [ymax * 0.4], marker="^", color=COL["C"], ms=9, clip_on=False)
                ax.text(i, ymax * 0.62, "censored\n100/100", ha="center", fontsize=6.5, color=COL["C"])
                continue
            hatch = "///" if m == "C" else None
            ax.bar(i, cl["median"], 0.62, color="#1f4e79", hatch=hatch, edgecolor="white")
            ax.bar(i, cu["median"], 0.62, bottom=cl["median"], color="#7f9dbd", hatch=hatch, edgecolor="white")
            ax.errorbar(i, cl["median"], yerr=[[cl["median"] - cl["ci95_lo"]], [cl["ci95_hi"] - cl["median"]]],
                        color=DARK, lw=0.9, capsize=2)
            top = cl["median"] + cu["median"]
            ax.errorbar(i, top, yerr=[[cu["median"] - cu["ci95_lo"]], [cu["ci95_hi"] - cu["median"]]],
                        color=DARK, lw=0.9, capsize=2)
        ax.set_ylim(0, ymax)
        ax.set_xticks([0, 1, 2]); ax.set_xticklabels(MECH)
        if r == 0:
            ax.set_title(SCEN_LBL[s].replace("\n", " "), fontsize=8)
        if c == 0:
            ax.set_ylabel(f"JDK {j}\nmedian (ms)", fontsize=8)
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#1f4e79"),
                    plt.Rectangle((0, 0), 1, 1, color="#7f9dbd"),
                    plt.Line2D([], [], marker="^", color=COL["C"], ls="")],
           labels=["cancel latency", "cleanup time", "censored (no numeric bar)"],
           frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.02))
save(fig, 6)

# ------------------------------------------------------------- Fig. 7
fig, axes = plt.subplots(1, 5, figsize=(6.9, 3.3), sharey=True)
rng = np.random.default_rng(20261219)
for ax, s in zip(axes, SCEN):
    data, pos, cols = [], [], []
    p = 0
    for m in ["A", "B"]:
        for j in JDKS:
            v = df[(df.scenario == s) & (df.mechanism == m) & (df.jdk_major == j)]["cancel_latency_ms"].dropna().to_numpy()
            data.append(v); pos.append(p); cols.append(COL[m]); p += 1
    parts = ax.violinplot(data, positions=pos, widths=0.7, showmedians=True, showextrema=False)
    for b, c in zip(parts["bodies"], cols):
        b.set_facecolor(c); b.set_alpha(0.55); b.set_edgecolor(DARK)
    for d, p0, c in zip(data, pos, cols):
        ax.scatter(p0 + rng.normal(0, 0.05, len(d)), d, s=3, color=c, alpha=0.5, lw=0)
    ax.set_yscale("log"); ax.set_xticks(pos); ax.set_xticklabels(["A21", "A25", "B21", "B25"], fontsize=7)
    ax.set_title(SCEN_LBL[s].replace("\n", " "), fontsize=8)
axes[0].set_ylabel("Cancel latency (ms, log scale)")
save(fig, 7)

# ------------------------------------------------------------- Fig. 8
fig, ax = plt.subplots(figsize=(6.9, 3.2))
data, labels, cols = [], [], []
for s in ["S1", "S3"]:
    for m in ["A", "B"]:
        for j in JDKS:
            v = df[(df.scenario == s) & (df.mechanism == m) & (df.jdk_major == j)]["cleanup_time_ms"].dropna().to_numpy()
            data.append(v); labels.append(f"{s} {m} JDK{j}"); cols.append(COL[m])
bp = ax.boxplot(data, patch_artist=True, labels=labels, medianprops=dict(color=DARK))
for b, c in zip(bp["boxes"], cols):
    b.set_facecolor(c); b.set_alpha(0.6)
ax.set_yscale("log"); ax.set_ylabel("Cleanup time (ms, log scale)")
ax.axhline(50, color=DARK, ls="--", lw=1.0); ax.text(8.4, 56, "H2: S1 <= 50", ha="right", fontsize=7.5)
ax.axhline(250, color=COL["C"], ls="--", lw=1.0); ax.text(8.4, 275, "H2: S3 >= 250", ha="right", fontsize=7.5)
plt.setp(ax.get_xticklabels(), rotation=25, ha="right", fontsize=7.5)
save(fig, 8)

# ------------------------------------------------------------- Fig. 9
fig, ax = plt.subplots(figsize=(6.9, 4.6))
y = 0; yticks, ylabels = [], []
for s in SCEN:
    for m in MECH:
        for j in JDKS:
            t = cell(s, m, j)["total_close_ms"]
            ax.errorbar(t["median"], y, xerr=[[t["median"] - t["ci95_lo"]], [t["ci95_hi"] - t["median"]]],
                        fmt="o", color=COL[m], ms=4, lw=1.0, capsize=2)
            yticks.append(y); ylabels.append(f"{s} {m} JDK{j}"); y += 1
ax.set_yticks(yticks); ax.set_yticklabels(ylabels, fontsize=7)
ax.set_xscale("log"); ax.set_xlabel("Total close time, median and bootstrap 95% CI (ms, log scale)")
ax.axvline(50, color=DARK, ls="--", lw=1.0); ax.text(52, 29.4, "50 ms", fontsize=7.5)
ax.axvline(250, color=COL["C"], ls="--", lw=1.0); ax.text(258, 29.4, "250 ms", fontsize=7.5)
ax.legend(handles=[plt.Line2D([], [], marker="o", color=COL[m], ls="") for m in MECH],
          labels=[MECH_LBL[m] for m in MECH], frameon=False, loc="lower right")
save(fig, 9)

# ------------------------------------------------------------- Fig. 10
fig, axes = plt.subplots(1, 2, figsize=(6.9, 3.1), sharex=True, sharey=True)
for ax, j in zip(axes, JDKS):
    for m in ["A", "B"]:
        v = df[(df.scenario == "S2") & (df.mechanism == m) & (df.jdk_major == j)]["cancel_latency_ms"].dropna().to_numpy()
        ax.hist(v, bins=np.linspace(1499.80, 1500.10, 31), color=COL[m], alpha=0.55,
                label=f"{MECH_LBL[m]} (median {np.median(v):.3f})", edgecolor="white", lw=0.3)
        ax.axvline(np.median(v), color=COL[m], lw=1.4)
    ax.axvline(1500.0, color=DARK, ls="--", lw=1.0)
    ax.text(1500.005, ax.get_ylim()[1] * 0.92, "busy-loop\nlength", fontsize=7.5)
    ax.set_title(f"JDK {j}"); ax.set_xlabel("Cancel latency (ms)")
    ax.legend(frameon=False, fontsize=7.5)
axes[0].set_ylabel("Repetitions")
save(fig, 10)

# ------------------------------------------------------------- Fig. 11
fig, ax = plt.subplots(figsize=(6.9, 3.2))
x = np.arange(6); w = 0.36
groups = [(m, j) for m in MECH for j in JDKS]
term = [cell("S4", m, j)["complete_reps_term_in_window"] for m, j in groups]
ce = [cell("S4", m, j)["complete_reps_cancel_effective"] for m, j in groups]
leak = [cell("S4", m, j)["leaked_total"] for m, j in groups]
ax.bar(x - w / 2, term, w, color="#1f4e79", label="term_in_window complete")
ax.bar(x + w / 2, ce, w, color="#7f9dbd", label="cancel_effective complete")
for xi, lk in zip(x, leak):
    ax.text(xi, 103, f"leaked {lk}", ha="center", fontsize=7.5, color=COL["C"] if lk else "#333333")
ax.set_xticks(x); ax.set_xticklabels([f"{m} JDK{j}" for m, j in groups])
ax.set_ylabel("Complete repetitions (of 100)"); ax.set_ylim(0, 116)
ax.legend(frameon=False, loc="center", bbox_to_anchor=(0.5, 0.55))
save(fig, 11)

# ------------------------------------------------------------- Fig. 12
fig, ax = plt.subplots(figsize=(6.9, 3.4))
x = np.arange(len(SCEN)); w = 0.13
for i, (m, j) in enumerate([(m, j) for m in MECH for j in JDKS]):
    vals = [cell(s, m, j)["leaked_total"] for s in SCEN]
    ax.bar(x + (i - 2.5) * w, vals, w, color=COL[m], alpha=1.0 if j == 21 else 0.55,
           label=f"{MECH_LBL[m]} JDK{j}", edgecolor="white")
ax.annotate("S2 B JDK25: 2\n(cancel-before-start)", xy=(2 + 1.5 * w, 2), xytext=(2.7, 620),
            fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.9))
ax.set_xticks(x); ax.set_xticklabels(SCEN, fontsize=8.5)
ax.set_ylabel("Leaked siblings at t_close + 500 ms (total over 100 reps)")
ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=7.5)
save(fig, 12)

# ------------------------------------------------------------- Fig. 13
def boot_diff(a, b, nboot=10000, seed=20261219):
    r = np.random.default_rng(seed)
    ia = r.integers(0, len(a), (nboot, len(a))); ib = r.integers(0, len(b), (nboot, len(b)))
    d = np.median(b[ib], axis=1) - np.median(a[ia], axis=1)
    return np.median(b) - np.median(a), np.percentile(d, 2.5), np.percentile(d, 97.5)


rows13 = []
for s in SCEN:
    for m in MECH:
        for k, klab in [("cancel_latency_ms", "cancel"), ("cleanup_time_ms", "cleanup"),
                        ("total_close_ms", "total")]:
            a = df[(df.scenario == s) & (df.mechanism == m) & (df.jdk_major == 21)][k].dropna().to_numpy()
            b = df[(df.scenario == s) & (df.mechanism == m) & (df.jdk_major == 25)][k].dropna().to_numpy()
            if len(a) < 50 or len(b) < 50:
                continue
            d, lo, hi = boot_diff(a, b)
            rows13.append((f"{s} {m} {klab}", d, lo, hi, COL[m]))
fig, ax = plt.subplots(figsize=(6.9, 5.4))
ax.axvspan(-10, 10, color="#e8e4da", zorder=0)
ax.axvline(0, color=DARK, lw=1.0)
for y, (lab, d, lo, hi, c) in enumerate(rows13):
    ax.errorbar(d, y, xerr=[[d - lo], [hi - d]], fmt="o", color=c, ms=3.5, lw=0.9, capsize=2)
ax.set_yticks(range(len(rows13))); ax.set_yticklabels([r[0] for r in rows13], fontsize=6.8)
ax.set_xlim(-12, 12)
ax.set_xlabel("JDK 25 minus JDK 21 median difference (ms); shaded band = H4 gate (+/-10 ms)")
ax.text(11.7, len(rows13) - 0.4, f"max |diff| = {maxdiff:.3f} ms", ha="right", fontsize=8)
axins = ax.inset_axes([0.55, 0.06, 0.42, 0.34])
axins.axvline(0, color=DARK, lw=0.8)
for y, (lab, d, lo, hi, c) in enumerate(rows13):
    axins.errorbar(d, y, xerr=[[d - lo], [hi - d]], fmt="o", color=c, ms=2, lw=0.6)
axins.set_xlim(-0.35, 0.35); axins.set_yticks([])
axins.set_title("zoom", fontsize=7.5); axins.tick_params(labelsize=7)
save(fig, 13)

# ------------------------------------------------------------- Fig. 14
fig, ax = plt.subplots(figsize=(6.9, 3.2))
data, labels, cols = [], [], []
for m in ["B", "C"]:
    for s in SCEN:
        v = df[(df.scenario == s) & (df.mechanism == m)]["detect_latency_ms"].dropna().to_numpy()
        data.append(v); labels.append(f"{m} {s}"); cols.append(COL[m])
bp = ax.boxplot(data, patch_artist=True, labels=labels, medianprops=dict(color=DARK))
for b, c in zip(bp["boxes"], cols):
    b.set_facecolor(c); b.set_alpha(0.6)
ax.set_ylabel("Failure-detection latency (ms)")
ax.axvline(5.5, color=GRAY, ls=":", lw=1.0)
ax.text(3, ax.get_ylim()[1] * 0.94, "B explicit", ha="center", fontsize=8)
ax.text(8, ax.get_ylim()[1] * 0.94, "C collect-only", ha="center", fontsize=8)
save(fig, 14)

# ------------------------------------------------------------- Fig. 15
fig, ax = plt.subplots(figsize=(6.9, 2.9))
for row, m in enumerate(["A", "B"]):
    r = df[(df.scenario == "S3") & (df.mechanism == m) & (df.jdk_major == 21) & (df.rep == 50)].iloc[0]
    cl, tc = float(r["cancel_latency_ms"]), float(r["total_close_ms"])
    ax.barh(row, cl, height=0.42, color="#1f4e79")
    ax.barh(row, tc - cl, left=cl, height=0.42, color="#7f9dbd")
    ax.plot([0, cl, tc], [row, row, row], marker="|", color=DARK, ms=14, ls="")
    ax.text(cl / 2, row + 0.33, f"cancel {cl:.3f} ms", ha="center", fontsize=7.5)
    ax.text(cl + (tc - cl) / 2, row + 0.33, f"cleanup {tc - cl:.1f} ms", ha="center", fontsize=7.5)
    ax.text(tc + 4, row, f"t_close {tc:.1f} ms", va="center", fontsize=7.5)
ax.set_yticks([0, 1]); ax.set_yticklabels(["A structured\n(S3, JDK21, rep 50)", "B explicit\n(S3, JDK21, rep 50)"])
ax.set_xlabel("Time since t_fail (ms); markers: t_fail, latest cleanup_entry, t_close")
ax.set_xlim(0, 345)
axins = ax.inset_axes([0.38, 0.08, 0.3, 0.36])
for row, m in enumerate(["A", "B"]):
    r = df[(df.scenario == "S3") & (df.mechanism == m) & (df.jdk_major == 21) & (df.rep == 50)].iloc[0]
    cl = float(r["cancel_latency_ms"])
    axins.barh(row, cl, height=0.42, color="#1f4e79")
    axins.barh(row, 2.0 - cl, left=cl, height=0.42, color="#7f9dbd")
axins.set_xlim(0, 2.0); axins.set_yticks([]); axins.set_title("first 2 ms", fontsize=7.5)
axins.tick_params(labelsize=7)
save(fig, 15)

# ------------------------------------------------------------- Fig. 16
fig, ax = plt.subplots(figsize=(6.9, 3.6))
labels16, cens, tout, valid = [], [], [], []
for s in SCEN:
    for m in MECH:
        for j in JDKS:
            c = cell(s, m, j)
            labels16.append(f"{s}{m}{j}")
            cens.append(c["cancel_latency_ms"]["censored"])
            tout.append(c["timeouts"]); valid.append(c["valid_reps"])
x = np.arange(len(labels16)); w = 0.27
ax.bar(x - w, cens, w, color=COL["C"], label="cancel-latency censored")
ax.bar(x, tout, w, color=DARK, label="watchdog timeouts")
ax.bar(x + w, valid, w, color="#1f4e79", label="valid repetitions")
ax.set_xticks(x); ax.set_xticklabels(labels16, rotation=60, ha="right", fontsize=6.5)
ax.set_ylabel("Repetitions (of 100)"); ax.set_ylim(0, 118)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.14), fontsize=7.5)
save(fig, 16)

print("ALL 16 FIGURES RENDERED")
