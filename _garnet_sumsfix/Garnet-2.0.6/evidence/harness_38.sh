#!/bin/bash
# Re-measure all rows in _remeasure_manifest.tsv with a unified rdtsc harness.
# TSV columns: instance<TAB>digest_bits<TAB>ref<TAB>opt<TAB>our (WSL paths)
set -u
ROOT=<WORKSPACE>
cd "$ROOT"
OUT=$ROOT/_remeasure_runs
mkdir -p "$OUT"

# Build fair rdtsc harness with a 512-byte digest buffer (2048-bit XOF safe).
SRC=$ROOT/delivery_cap/LLH-1.0.0/test/speed.c
sed 's/unsigned char dig\[128\];/unsigned char dig[512];/' "$SRC" > "$OUT/speed.c"
gcc -O2 -o "$OUT/speed" "$OUT/speed.c" -ldl || { echo BUILD_FAIL; exit 1; }

n=0
while IFS=$'\t' read -r inst bits ref opt our; do
  inst="${inst%$'\r'}"; bits="${bits%$'\r'}"; ref="${ref%$'\r'}"; opt="${opt%$'\r'}"; our="${our%$'\r'}"
  [ -z "$inst" ] && continue
  n=$((n+1))
  for r in 1 2 3; do
    "$OUT/speed" "$our" "$opt" "$bits" > "$OUT/${inst}_${r}.txt" 2>"$OUT/${inst}_${r}.err" || {
      echo "RUN_FAIL $inst $r"; cat "$OUT/${inst}_${r}.err"; }
  done
  echo "MEASURED $n $inst bits=$bits"
done < "$ROOT/_remeasure_manifest.tsv"
echo REMEASURE_ALL_DONE rows=$n
