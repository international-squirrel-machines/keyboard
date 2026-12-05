#!/usr/bin/env bash
# Run a keyboard CAD generator inside the pinned KiCad 8.0.9 container.
set -euo pipefail

side="${1:?side}"
generator="${2:?generator}"
image="${KICAD_IMAGE:?KICAD_IMAGE}"
workspace="${GITHUB_WORKSPACE:?GITHUB_WORKSPACE}"

docker run --rm --network none --user 0:0 \
  --mount "type=bind,source=${workspace},target=/workspace" \
  --workdir /workspace --entrypoint /bin/bash "$image" -ec "
    set -euo pipefail
    git config --global --add safe.directory /workspace
    git config --global --add safe.directory /workspace/.deps/source
    git config --global --add safe.directory /workspace/.deps/library
    git config --global --add safe.directory /workspace/.deps/build-tools
    kicad-cli version | grep -E '^8\\.0\\.9'
    mkdir -p \"\$HOME/.config/kicad/8.0\"
    cp /usr/share/kicad/template/{sym-lib-table,fp-lib-table} \"\$HOME/.config/kicad/8.0/\"
    /usr/bin/python3 -B /workspace/.deps/build-tools/prepare_kicad_symbols.py /usr/share/kicad/symbols
    cd /workspace/parity/${side}
    export PYTHONPATH=/workspace/parity/${side}/scripts
    test -f common/kicad/ISM.kicad_sym
    test -f scripts/ism_hw/util.py
    /usr/bin/python3 -B \"scripts/${generator}\"
  "
