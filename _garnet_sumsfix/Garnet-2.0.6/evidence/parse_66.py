"""Parse 65-row rdtsc logs + Garnet-768 static bench -> _orig66_final.json.

For each row: parse 3 rounds x 8 sizes of baseline(opt)/ours from speed logs,
take per-size median of tsc_ticks_per_byte, sp = opt/our, GM = geomean(sp).
ref column: run a separate ref-vs-opt pass is NOT available for these 65 rows,
so retain the current site ref value (display-only), consistent with the 38-row
remeasure where ref was display-only for non-XOF rows too.
Garnet-768: use perf_raw.csv tsc_per_byte medians (reference/official/cryptcode).
"""
import json, os, re, statistics, math, csv
from collections import defaultdict

WS = r"<WORKSPACE>"
RUNS = os.path.join(WS, "_orig66_runs")
manifest = json.load(open(os.path.join(WS, "_orig66_manifest.json"), encoding="utf-8"))
site = json.load(open(os.path.join(WS, "_site_push_tmp/data/instances.json"), encoding="utf-8"))
site_by = {r["instance"]: r for r in site["instances"]}

SEC = re.compile(r"-- baseline[^\n]*--\s*(.*?)\s*-- ours[^\n]*--\s*(.*)", re.S)
ROW = re.compile(r"^\s*\d+\s+[\d.]+\s+([\d.]+)\s*$", re.M)

def parse_log(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    m = SEC.search(t)
    if not m:
        return None
    out = []
    for sec in (m.group(1), m.group(2)):
        vals = [float(x) for x in ROW.findall(sec)]
        out.append(vals)
    return out if len(out[0]) == 8 and len(out[1]) == 8 else None

final = {}
issues = []
for r in manifest:
    inst = r["instance"]
    old = site_by[inst]
    if r.get("special") == "garnet768_static":
        raw = os.path.join(WS, "_orig_test/Garnet-2.0.0/Garnet-2.0.0/Garnet-768-tier/results/perf_raw.csv")
        vals = defaultdict(lambda: defaultdict(list))
        for ln in open(raw, encoding="utf-8"):
            p = ln.strip().split(",")
            if len(p) < 6 or p[0] == "impl":
                continue
            vals[p[0]][int(p[1])].append(float(p[5]))
        sizes = [32, 128, 512, 1024, 4096, 8192, 16384, 65536]
        ref = [statistics.median(vals["reference"][s]) for s in sizes]
        opt = [statistics.median(vals["official"][s]) for s in sizes]
        our = [statistics.median(vals["cryptcode"][s]) for s in sizes]
        sp = [o / u for o, u in zip(opt, our)]
        gm = math.exp(sum(math.log(x) for x in sp) / len(sp))
        final[inst] = {"ref": ref, "opt": opt, "our": our, "sp": sp, "gm": gm,
                       "special": "garnet768_static"}
        continue
    base = os.path.join(RUNS, inst)
    rounds = []
    ok = True
    for i in (1, 2, 3):
        p = f"{base}_{i}.txt"
        parsed = parse_log(p) if os.path.isfile(p) else None
        if not parsed:
            issues.append((inst, f"bad round {i}")); ok = False; break
        rounds.append(parsed)
    if not ok:
        continue
    opt_med = [statistics.median([r[0][j] for r in rounds]) for j in range(8)]
    our_med = [statistics.median([r[1][j] for r in rounds]) for j in range(8)]
    sp = [o / u for o, u in zip(opt_med, our_med)]
    gm = math.exp(sum(math.log(x) for x in sp) / len(sp))
    final[inst] = {"ref": None, "opt": opt_med, "our": our_med, "sp": sp, "gm": gm,
                   "ref_display": old["ref"]}

print("parsed", len(final), "issues", len(issues), issues[:8])
for i in ("AFS-TrEDM-512", "MoFang-256", "MoFang-256-XOF", "Garnet-768", "ZC-DM-1536-512"):
    if i in final:
        d = final[i]
        print(i, "gm", round(d["gm"], 4), "sp0", round(d["sp"][0], 3), "sp7", round(d["sp"][7], 3))
json.dump(final, open(os.path.join(WS, "_orig66_final.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written _orig66_final.json")
