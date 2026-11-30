#!/usr/bin/env bash
# Serial rdtsc measurement for 65 rows (all except Garnet-768, which uses static prebuilt bench).
# Uses the shared LLH speed.c harness with dig[512]; 3 rounds x 8 sizes, sequential.
set -uo pipefail
WS=<WORKSPACE>
cd "$WS"
mkdir -p _orig66_runs
cp _orig_test/AFS-TrEDM-1.0.0/AFS-TrEDM-1.0.0/build/Reference-512.so /dev/null 2>/dev/null || true
# compile harness from LLH speed.c with dig[512]
H=_orig66_runs/speed.c
cp delivery_cap/LLH-1.0.0/test/speed.c "$H"
sed -i 's/unsigned char dig\[128\];/unsigned char dig[512];/' "$H"
gcc -O2 -o _orig66_runs/speed "$H" -ldl
if [ ! -x _orig66_runs/speed ]; then echo "HARNESS_BUILD_FAILED"; exit 1; fi
python3 - <<'PY'
import json
m=json.load(open('_orig66_manifest.json',encoding='utf-8'))
def w(p): return p.replace('C:\\','/mnt/c/').replace('\\','/')
with open('_orig66_runs/list.tsv','w',encoding='utf-8',newline='\n') as f:
    for r in m:
        if r.get('special') or 'paths' not in r: continue
        p=r['paths']
        f.write('\t'.join([r['instance'],str(r['digest_bits']),w(p['our']),w(p['opt']),w(p['ref'])])+'\n')
PY
while IFS=$'\t' read -r inst bits our opt ref; do
  inst="${inst%$'\r'}"; bits="${bits%$'\r'}"; our="${our%$'\r'}"; opt="${opt%$'\r'}"; ref="${ref%$'\r'}"
  for r in 1 2 3; do
    _orig66_runs/speed "$our" "$opt" "$bits" > "_orig66_runs/${inst}_${r}.txt" 2>"_orig66_runs/${inst}_${r}.err" || echo "ERR|$inst|$r|$?"
  done
  echo "DONE|$inst"
done < _orig66_runs/list.tsv
echo "ORIG66_ALL_DONE rows=$(wc -l < _orig66_runs/list.tsv)"
