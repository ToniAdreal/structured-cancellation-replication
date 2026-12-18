# Structured cancellation in Java: replication package

Replication package for "Cancellation completeness and close-time decomposition
of structured concurrency in Java: a preregistered synthetic-scenario experiment"
(submitted to Science of Computer Programming).

## Contents

- `data/raw_runs.csv` — frozen per-run records (3000 formal runs,
  MD5 `4ec6369d69674fb06bf78486ae4f1e39`)
- `data/summary.json` — medians, IQRs, bootstrap 95% CIs
  (seed 20261219, 10000 resamples), produced by `scripts/analyze.py`
- `data/cells/` — per-cell CSVs (30 formal cells)
- `data/versions.txt` — measured JDK versions (Temurin 21.0.13.1+2, 25.0.5.1+2)
- `src/` — Java harness (`Harness.java`, per-JDK `AImpl.java`)
- `scripts/run_all.sh` — experiment driver; `scripts/analyze.py` — analysis
- `figures/make_figures.py` — renders all 16 figures from the frozen data
  with assertions against the frozen summary
- `manuscript/` — LaTeX source, bibliography, tables, and author PDF
- `EXPERIMENT_CONTRACT.md` — preregistered design and decision gates
- `PHASE1_REPORT.md` — frozen results report

## Reproducing the numbers

```bash
python3 scripts/analyze.py          # regenerates data/summary.json
python3 figures/make_figures.py     # regenerates all 16 figures (assertions included)
```

## Re-running the experiment

Requires Temurin JDK 21 and JDK 25 with `--enable-preview`. See
`scripts/run_all.sh`. The original runs executed under a systemd transient
service limited to CPUs 0-3 and 6 GiB memory with networking disabled.
