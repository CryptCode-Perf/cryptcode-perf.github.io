# Garnet-2.0.0

This package contains the CryptCode optimized implementation and the reference /
baseline materials for the algorithm version Garnet-2.0.0. Build and verification start
from `build_and_verify.sh` at the package root; `SOURCE_MANIFEST.json` lists the
source files with hashes, `SHA256SUMS` covers every ordinary file from the package
root, and `acceptance.log` (when present) records the packaging-time verification.

Notes:
- Paths in `SHA256SUMS` and `SOURCE_MANIFEST.json` are relative to this package root.
- See `results/` for raw measurement records and `README.md` files in tier subdirectories
  for any tier-specific instructions.


## Re-measurement evidence

See `evidence/README.md` for per-tier raw samples, row-level manifest, harness copies and the honest run-log limitation.

## SHA256SUMS path convention fix (2026-11-30)

All `SHA256SUMS` entries are now relative to this package root (the directory that contains `SHA256SUMS`), so `sha256sum -c SHA256SUMS` succeeds from the extracted `Garnet-2.0.6/` directory.

