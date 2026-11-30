import re, json, math, statistics, os

ROOT = r'<WORKSPACE>'
RUNS = os.path.join(ROOT, '_remeasure_runs')
SITE = os.path.join(ROOT, '_site_push_tmp','data','instances.json')

rows=[]
for line in open(os.path.join(ROOT,'_remeasure_manifest.tsv'),encoding='utf-8'):
    line=line.rstrip('\n').rstrip('\r')
    if not line.strip(): continue
    inst,bits,ref,opt,our=line.split('\t'); rows.append((inst,int(bits)))

num=re.compile(r'^\s*\d+\s+[\d.]+\s+([\d.]+)\s*$',re.M)
def section(txt, name):
    m=re.search(r'-- '+re.escape(name)+r'[^\n]*--\s*(.*?)(?=\n-- |\Z)',txt,re.S)
    if not m: return None
    v=[float(x) for x in num.findall(m.group(1))]
    return v if len(v)==8 else None
def read(path, sec):
    return section(open(path,encoding='utf-8',errors='replace').read(), sec)

site=json.load(open(SITE,encoding='utf-8'))
byinst={r['instance']:r for r in site['instances']}
xof={r['instance'] for r in site['instances'] if 'baseline_note' in r}

out={}
for inst,bits in rows:
    # pass A: speed our opt -> baseline=off(opt), ours=our
    A_off=[]; A_our=[]; ok=True
    for r in (1,2,3):
        p=os.path.join(RUNS,f'{inst}_{r}.txt')
        a=read(p,'baseline (official optimized)'); b=read(p,'ours (CryptoCode AVX2)')
        if not a or not b: ok=False; break
        A_off.append(a); A_our.append(b)
    if not ok: print('A_FAIL',inst); continue
    off_med=[statistics.median([x[i] for x in A_off]) for i in range(8)]
    our_med=[statistics.median([x[i] for x in A_our]) for i in range(8)]

    # pass B: speed ref opt -> baseline=opt(off), ours=ref. only for rows that have it
    ref_med=None
    if all(os.path.exists(os.path.join(RUNS,f'{inst}_ref_{r}.txt')) and
           '-- ours' in open(os.path.join(RUNS,f'{inst}_ref_{r}.txt'),encoding='utf-8',errors='replace').read()
           for r in (1,2,3)):
        B_ref=[]
        for r in (1,2,3):
            b=read(os.path.join(RUNS,f'{inst}_ref_{r}.txt'),'ours (CryptoCode AVX2)')
            if not b: B_ref=None; break
            B_ref.append(b)
        if B_ref: ref_med=[statistics.median([x[i] for x in B_ref]) for i in range(8)]

    old=byinst[inst]
    if inst in xof:
        # declared OPT baseline = -O2 reference (ref_*.so). pass B 'ours' section = ref.
        if not ref_med: print('XOF_NO_REF',inst); continue
        base=ref_med
        ref_col=ref_med[3]
    else:
        base=off_med  # official optimized
        ref_col=ref_med[3] if ref_med else float(old['ref'])
    sp=[base[i]/our_med[i] for i in range(8)]
    gm=math.exp(sum(math.log(x) for x in sp)/8)
    out[inst]=dict(opt=base[3], our=our_med[3], ref=ref_col, s4=sp[3], gm=gm,
                   xof=(inst in xof), have_ref=(ref_med is not None),
                   old_gm=float(old['gm']), old_opt=float(old['opt']), old_our=float(old['our']))

json.dump(out,open(os.path.join(ROOT,'_remeasure_final.json'),'w',encoding='utf-8'),indent=1)
print(f"{'instance':26} {'type':4} {'old_gm':>7} {'new_gm':>7} {'d':>7} {'new_ref':>9} {'new_opt':>9} {'new_our':>9}")
for inst,d in out.items():
    print(f"{inst:26} {'XOF' if d['xof'] else 'std':4} {d['old_gm']:>7.3f} {d['gm']:>7.3f} {d['gm']-d['old_gm']:>+7.3f} {d['ref']:>9.3f} {d['opt']:>9.3f} {d['our']:>9.3f}")
print('total',len(out))
