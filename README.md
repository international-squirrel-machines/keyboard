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

Each variant has `kicad/`, `fab/`, `firmware/`, and `shell/` at the variant root. Shared KiCad assets come from a pinned [`ism-kicad-library`](https://github.com/international-squirrel-machines/ism-kicad-library) checkout symlinked as `common/`. Shared Python helpers come from a pinned [`ism-hardware-build-tools`](https://github.com/international-squirrel-machines/ism-hardware-build-tools) checkout (flattened root) exposed under `scripts/` beside the device generators.

## Generate

```bash
# pin + symlink shared repos (CI does this automatically)
git clone https://github.com/international-squirrel-machines/ism-kicad-library common-src
git -C common-src checkout 75ca79338607d014f96ca0aa0fdbeac130050ae1
ln -sfn common-src common

git clone https://github.com/international-squirrel-machines/ism-hardware-build-tools build-tools-src
git -C build-tools-src checkout 3b97d05f6cf80709f677e56f173c223b32064c65
# Copy (do not symlink) ism_hw so util.REPO_ROOT stays the device checkout.
rm -rf scripts/ism_hw && cp -a build-tools-src/ism_hw scripts/ism_hw

python3 scripts/build_keyboard_final.py   # 60%; see scripts/build_keyboard_*.py
cd 60-percent/shell && ./export.sh
```

## Status

Fab-ready: `40-percent/`, `60-percent/`, `65-percent/`, `75-percent/`, `tkl/`, `full-size/`, `large/`, `extra-large/`.

## Provenance and parity

Preserve history from ISM `3be447bcde155a5777f463dc83b829b0590c9007` (org `main` after the initial split). The device tree is flattened so variants live at the repository root (no nested `keyboard/` prefix).

The parity workflow compares this repository against
[`squirelworks/international-squirrel-machines@1e7f6c93`](https://github.com/squirelworks/international-squirrel-machines/tree/1e7f6c93bb9fa88a6060b67d5cb8532861da5914/keyboard):
UF2 bytes, regenerated KiCad/ERC/DRC/fab outputs (KiCad 8.0.9 container), and shell STL/STEP exports. STEP files keep the source’s bounding-box placeholders.
