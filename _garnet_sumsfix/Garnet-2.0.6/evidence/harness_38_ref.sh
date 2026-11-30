#!/bin/bash
# Pass B: measure ref_*.so as baseline to obtain absolute reference cpB.
set -u
ROOT=<WORKSPACE>
cd "$ROOT"
OUT=$ROOT/_remeasure_runs
n=0
while IFS=$'\t' read -r inst bits ref opt our; do
  inst="${inst%$'\r'}"; bits="${bits%$'\r'}"; ref="${ref%$'\r'}"; opt="${opt%$'\r'}"; our="${our%$'\r'}"
  [ -z "$inst" ] && continue
  n=$((n+1))
  for r in 1 2 3; do
    "$OUT/speed" "$ref" "$opt" "$bits" > "$OUT/${inst}_ref_${r}.txt" 2>"$OUT/${inst}_ref_${r}.err" || {
      echo "REF_RUN_FAIL $inst $r"; cat "$OUT/${inst}_ref_${r}.err"; }
  done
  echo "REF_MEASURED $n $inst"
done < "$ROOT/_remeasure_manifest.tsv"
echo REF_PASS_DONE rows=$n
