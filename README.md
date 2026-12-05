# ISM Keyboard

First device in the International Squirrel Machines line.

## Size variants

- `40-percent/`
- `60-percent/`
- `65-percent/`
- `75-percent/`
- `tkl/`
- `full-size/`
- `large/`
- `extra-large/`

Each variant has `kicad/`, `fab/`, `firmware/`, and `shell/` at the variant root. Shared KiCad assets come from a pinned [`ism-kicad-library`](https://github.com/international-squirrel-machines/ism-kicad-library) checkout staged as `.deps/library` and symlinked as `common/` (CI also uses relative `ln -sfn library .deps/common` for `${KIPRJMOD}/../../common/kicad`). Shared Python helpers come from a pinned [`ism-hardware-build-tools`](https://github.com/international-squirrel-machines/ism-hardware-build-tools) checkout (flattened root) exposed under `scripts/` beside the device generators. CAD verification uses [`ism-cad-verifier`](https://github.com/international-squirrel-machines/ism-cad-verifier) checked out as `tools/`. `scripts/build_keyboard_60_mod.py` is a thin shim over the pinned build-tools canonical (not a vendored near-copy); pin `c3c0c61` (flatten-aware `60-percent/` `OUT`).

## Generate

```bash
# pin + symlink shared repos (CI does this automatically)
git clone https://github.com/international-squirrel-machines/ism-kicad-library .deps/library
git -C .deps/library checkout 03ef1296e7b5082cb1ba091fed146666599f1cbb
ln -sfn .deps/library common
ln -sfn library .deps/common

git clone https://github.com/international-squirrel-machines/ism-hardware-build-tools .deps/build-tools
git -C .deps/build-tools checkout c3c0c61636a2f96c0ee50e68ff98bfe933381b8f
# Copy (do not symlink) ism_hw so util.REPO_ROOT stays the device checkout.
rm -rf scripts/ism_hw && cp -a .deps/build-tools/ism_hw scripts/ism_hw
# Expose the pinned tree so scripts/build_keyboard_60_mod.py can load the canonical.
ln -sfn .deps/build-tools scripts-shared

python3 scripts/build_keyboard_final.py   # 60%; see scripts/build_keyboard_*.py
cd 60-percent/shell && ./export.sh
```

## Status

Fab-ready: `40-percent/`, `60-percent/`, `65-percent/`, `75-percent/`, `tkl/`, `full-size/`, `large/`, `extra-large/`.

## Provenance

Preserve history from ISM `3be447bcde155a5777f463dc83b829b0590c9007` (org `main` after the initial split). The device tree is flattened so variants live at the repository root (no nested `keyboard/` prefix).
