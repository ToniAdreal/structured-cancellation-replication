#!/bin/bash
# SCP full-matrix runner. Runs ON the ASUS host inside sqj-job (invoked by run.sh wrapper).
# Working directory: /home/instinct/sqj-work/handoff/scp
set -u
cd /home/instinct/sqj-work/handoff/scp
mkdir -p data/cells classes21 classes25 logs
REPS=${REPS:-100}

{
  echo "=== JDK 21 ==="
  /home/instinct/sqj-work/tools/jdk21/bin/java -version 2>&1
  echo "=== JDK 25 ==="
  /home/instinct/sqj-work/tools/jdk25/bin/java -version 2>&1
} > data/versions.txt 2>&1
cat data/versions.txt

echo "[compile] JDK21"
/home/instinct/sqj-work/tools/jdk21/bin/javac --enable-preview --source 21 -d classes21 src/Harness.java src/jdk21/AImpl.java || { echo COMPILE21_FAILED; exit 1; }
echo "[compile] JDK25"
/home/instinct/sqj-work/tools/jdk25/bin/javac --enable-preview --source 25 -d classes25 src/Harness.java src/jdk25/AImpl.java || { echo COMPILE25_FAILED; exit 1; }

# smoke test: 2 reps S0 A on both JDKs, siblings must be interrupted (cancel_effective = n)
for jdk in 21 25; do
  echo "[smoke] JDK$jdk S0 A"
  /home/instinct/sqj-work/tools/jdk$jdk/bin/java --enable-preview -cp classes$jdk Harness S0 A 2 data/cells/smoke_S0_A_jdk$jdk.csv $jdk > logs/smoke_S0_A_jdk$jdk.log 2>&1
  cat data/cells/smoke_S0_A_jdk$jdk.csv
done

for jdk in 21 25; do
  for scenario in S0 S1 S2 S3 S4; do
    for mech in A B C; do
      out="data/cells/${scenario}_${mech}_jdk${jdk}.csv"
      if [ -f "$out" ] && grep -q CELL_DONE "logs/${scenario}_${mech}_jdk${jdk}.log" 2>/dev/null; then
        echo "[skip] $out already done"
        continue
      fi
      echo "[run] JDK$jdk $scenario $mech reps=$REPS $(date '+%F %T')"
      /home/instinct/sqj-work/tools/jdk$jdk/bin/java --enable-preview -cp classes$jdk Harness $scenario $mech $REPS "$out" $jdk > "logs/${scenario}_${mech}_jdk${jdk}.log" 2>&1
      echo "[done] JDK$jdk $scenario $mech rc=$? rows=$(($(wc -l < "$out") - 1))"
    done
  done
done

# merge cells into raw_runs.csv (header from first cell)
head -1 data/cells/S0_A_jdk21.csv > data/raw_runs.csv
for f in data/cells/S*_jdk*.csv; do
  case "$f" in *smoke*) continue;; esac
  tail -n +2 "$f" >> data/raw_runs.csv
done
echo "raw_runs rows: $(($(wc -l < data/raw_runs.csv) - 1))"
md5sum data/raw_runs.csv data/versions.txt
echo ALL_DONE
