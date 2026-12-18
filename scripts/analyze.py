#!/usr/bin/env python3
"""SCP analysis: reads data/raw_runs.csv, writes data/summary.json.
All paper numbers come from this script over the frozen CSV.
Bootstrap: seed 20261219, 10000 resamples, percentile 95% CI of the median.
"""
import csv, json, math, random, statistics, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV_PATH = BASE / "data" / "raw_runs.csv"
OUT_PATH = BASE / "data" / "summary.json"
SEED = 20261219
BOOT = 10000

def fnum(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None

def median_ci(values, rng):
    vals = sorted(values)
    if not vals:
        return None, None, None
    med = statistics.median(vals)
    if len(vals) == 1:
        return med, med, med
    boots = []
    n = len(vals)
    for _ in range(BOOT):
        sample = [vals[rng.randrange(n)] for _ in range(n)]
        boots.append(statistics.median(sample))
    boots.sort()
    lo = boots[int(0.025 * BOOT)]
    hi = boots[int(0.975 * BOOT) - 1]
    return med, lo, hi

def quartiles(values):
    if not values:
        return None, None
    s = sorted(values)
    def q(p):
        idx = (len(s) - 1) * p
        lo = int(math.floor(idx)); hi = int(math.ceil(idx))
        if lo == hi: return s[lo]
        return s[lo] + (s[hi] - s[lo]) * (idx - lo)
    return q(0.25), q(0.75)

def main():
    rows = list(csv.DictReader(open(CSV_PATH)))
    rng = random.Random(SEED)
    cells = {}
    for r in rows:
        key = (r["scenario"], r["mechanism"], r["jdk_major"])
        cells.setdefault(key, []).append(r)

    summary = {"seed": SEED, "bootstrap_resamples": BOOT, "total_rows": len(rows), "cells": {}}
    for (scenario, mech, jdk), rs in sorted(cells.items()):
        n = len(rs)
        timeouts = sum(1 for r in rs if r["timeout"] == "true")
        valid = [r for r in rs if r["timeout"] != "true"]
        complete_reps = sum(1 for r in valid if int(r["term_in_window_n"]) == int(r["term_in_window_d"]))
        ce_full = sum(1 for r in valid if int(r["cancel_effective_n"]) == int(r["term_in_window_d"]))
        leaked_total = sum(int(r["leaked"]) for r in valid)
        leaked_reps = sum(1 for r in valid if int(r["leaked"]) > 0)
        cell = {
            "reps": n, "timeouts": timeouts, "valid_reps": len(valid),
            "complete_reps_term_in_window": complete_reps,
            "complete_reps_cancel_effective": ce_full,
            "leaked_total": leaked_total, "leaked_reps": leaked_reps,
            "n_siblings": int(rs[0]["n_siblings"]),
        }
        for field in ["cancel_latency_ms", "cleanup_time_ms", "total_close_ms", "detect_latency_ms", "max_cleanup_offset_ms"]:
            vals = [v for v in (fnum(r[field]) for r in valid) if v is not None]
            censored = len(valid) - len(vals)
            med, lo, hi = median_ci(vals, rng)
            q1, q3 = quartiles(vals)
            cell[field] = {
                "n": len(vals), "censored": censored,
                "median": med, "ci95_lo": lo, "ci95_hi": hi,
                "q1": q1, "q3": q3,
                "min": min(vals) if vals else None, "max": max(vals) if vals else None,
            }
        summary["cells"][f"{scenario}|{mech}|jdk{jdk}"] = cell

    # hypothesis checks per frozen contract
    def cell(s, m, j):
        return summary["cells"].get(f"{s}|{m}|jdk{j}", {})
    checks = {}
    for jdk in ["21", "25"]:
        h1 = {}
        for s in ["S0", "S1", "S3", "S4"]:
            h1[s] = {
                "A_complete": cell(s, "A", jdk).get("complete_reps_term_in_window"),
                "B_complete": cell(s, "B", jdk).get("complete_reps_term_in_window"),
                "C_complete": cell(s, "C", jdk).get("complete_reps_term_in_window"),
                "pass": (cell(s, "A", jdk).get("complete_reps_term_in_window", 0) >= 99
                         and cell(s, "B", jdk).get("complete_reps_term_in_window", 0) >= 99
                         and cell(s, "C", jdk).get("complete_reps_term_in_window", 999) <= 1),
            }
        h2 = {}
        for m in ["A", "B"]:
            s3cu = cell("S3", m, jdk).get("cleanup_time_ms", {}).get("median")
            s3cl = cell("S3", m, jdk).get("cancel_latency_ms", {}).get("median")
            s1cu = cell("S1", m, jdk).get("cleanup_time_ms", {}).get("median")
            h2[m] = {"S3_cleanup_median": s3cu, "S3_cancel_median": s3cl, "S1_cleanup_median": s1cu,
                     "pass": bool(s3cu is not None and s3cu >= 250 and s3cl is not None and s3cl <= 50
                                  and s1cu is not None and s1cu <= 50)}
        s2a = cell("S2", "A", jdk).get("cancel_latency_ms", {}).get("median")
        s2b = cell("S2", "B", jdk).get("cancel_latency_ms", {}).get("median")
        ratio = (s2a / s2b) if (s2a and s2b) else None
        h3 = {"A_cancel_median": s2a, "B_cancel_median": s2b, "ratio_A_over_B": ratio,
              "A_cancel_effective_full_reps": cell("S2", "A", jdk).get("complete_reps_cancel_effective"),
              "B_cancel_effective_full_reps": cell("S2", "B", jdk).get("complete_reps_cancel_effective"),
              "pass": bool(s2a is not None and s2a >= 1000 and s2b is not None and s2b >= 1000
                           and ratio is not None and 0.8 <= ratio <= 1.25)}
        checks[f"jdk{jdk}"] = {"H1": h1, "H2": h2, "H3": h3}
    summary["hypothesis_checks"] = checks

    OUT_PATH.write_text(json.dumps(summary, indent=2))
    print(f"wrote {OUT_PATH} cells={len(summary['cells'])} rows={len(rows)}")
    for k, c in summary["cells"].items():
        print(k, "complete", c["complete_reps_term_in_window"], "/", c["valid_reps"],
              "ce_full", c["complete_reps_cancel_effective"], "leaked", c["leaked_total"],
              "cancel_med", c["cancel_latency_ms"]["median"], "cleanup_med", c["cleanup_time_ms"]["median"])

if __name__ == "__main__":
    main()
