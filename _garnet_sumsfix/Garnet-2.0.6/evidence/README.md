# Re-measurement evidence — Garnet-2.0.0

This directory contains the raw per-tier samples, row-level manifest (`rows.json`),
cleaned harness/parser copies, and harness hashes used to re-measure the instances in
this package on 2026-11-29.

- Units: cpB = `tsc_ticks_per_byte` from a constant-frequency RDTSC proxy (TSC ≈ 2.4192 GHz), **not hardware core cycles**.
- GM = geometric mean of `opt / our` over 8 message sizes (S1–S8), using the 3-round per-size medians.
- Samples are named `<instance>_<1..3>.txt`; each has a baseline section and an ours section.
- XOF rows: the declared OPT baseline is the `-O2` reference build; see `baseline_note` on the site.
- QILIN rows: measured after the w10 upgrade with the official ten-flag build.
- Garnet-768 uses the package's static bench (`prebuilt/*.a`) rather than a dlopen `.so`.

## Honest limitation

The samples, harness scripts, parser copies, and binary sha256 manifest can reproduce
the published GM and bind the declared binary identities. **They do not include a
per-run formal execution log (command line, environment snapshot, timestamp) that
would independently prove which `.so` was loaded at measurement time.** No such log
was captured during the 2026-11-29 pass, and none has been reconstructed here.

Internal local paths in the copied scripts were replaced with `<WORKSPACE>`.

`rows.json` may contain `binary_sha256_from_manifest` fields that are `null` for
Garnet-768 (static bench) and for any row whose original manifest was not recoverable.


## Sample identities (audit closure 2026-11-29)

- `rows.json` records `recalc_gm` computed from the bundled samples with
  **per-size median of three rounds, then geometric mean of opt/our** — the
  same method used for the published GM. `recalc_delta` is near zero.
- Normal rows: `<instance>_1/2/3.txt` (speed our vs baseline).
- XOF rows also include `<instance>_ref_1/2/3.txt`: the `-O2` guide-reference
  baseline samples (`speed ref off`, take the `ours` section = ref). The site's
  declared OPT column for XOF is this reference build, not the site-flags `-O3` build.
- QILIN rows use the w10 implementation with the official ten-flag build.
- Garnet-768 uses `Garnet-768-perf_raw.csv` (static three-way bench; non-PIC asm).

## Reproduction run logs / 复现运行日志

`evidence/runlog/<instance>.runlog.txt` is a **NEW reproduction** (2026-11-29),
NOT the original publication-time log. Each logs the command, cwd, UTC start/end,
uname / gcc / CPU flags, harness sha256, our & baseline `.so` sha256 before and
after, actual `LD_DEBUG=libs` dlopen paths, and **three independent timed rounds,
each with its own stdout and process exit code**. For XOF rows the baseline is the
declared `-O2` reference; Garnet-768 uses a static bench log. These logs prove what
THIS run loaded; they cannot retroactively prove the earlier measurement.


## Garnet-768 static bench run-log refresh (2026-11-29)
The Garnet-768 run log was regenerated with three genuinely distinct fresh invocations of the static bench harness (2026-11-29 13:23Z-13:24Z); each round contains its own CSV payload and exit_code=0. This replaces the earlier log whose three CSV sections were identical.

## Static library identity fix (2026-11-29)

This package ships the exact `Garnet-768-tier/prebuilt/` artifacts used by the refreshed static-bench reproduction: `bench_*`, `libgarnet768_*.a`, and the object files. The run log records both the archive hashes and the bench executable hashes so the linked program and its static libraries are bound in one record.

