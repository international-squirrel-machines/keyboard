#!/usr/bin/env python3
"""Shim over pinned ism-hardware-build-tools ``build_keyboard_60_mod``.

Canonical source: ``international-squirrel-machines/ism-hardware-build-tools``.
This repository no longer vendors a near-copy. The shim loads the pinned
script from ``scripts-shared/``, ``.deps/build-tools/``, or ``build-tools-src/``
and patches ``OUT`` for the flattened ``60-percent/`` tree (upstream still
targets monorepo ``keyboard/60-percent/``).

Follow-up: bump ``BUILD_TOOLS_REF`` when build-tools lands flatten-aware
paths; drop this shim if the pin can be imported directly.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
_SCRIPTS = Path(__file__).resolve().parent

# Device ``scripts/ism_hw`` must win so ``util.REPO_ROOT`` is this checkout.
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))


def _find_canonical() -> Path:
    for root_name in ("scripts-shared", ".deps/build-tools", "build-tools-src"):
        candidate = _REPO / root_name / "build_keyboard_60_mod.py"
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        "Pinned ism-hardware-build-tools build_keyboard_60_mod.py not found "
        "(expected under scripts-shared/, .deps/build-tools/, or build-tools-src/). "
        "Clone/pin build-tools per README. Follow-up: bump pin when upstream OUT "
        "is flatten-aware."
    )


# Import device ism_hw before loading the canonical module so sys.modules
# keeps scripts/ism_hw (canonical inserts its own directory onto sys.path).
import ism_hw.util  # noqa: E402,F401

_path = _find_canonical()
_spec = importlib.util.spec_from_file_location("build_keyboard_60_mod", _path)
assert _spec is not None and _spec.loader is not None
_mod = importlib.util.module_from_spec(_spec)
sys.modules["build_keyboard_60_mod"] = _mod
if __name__ != "__main__":
    sys.modules[__name__] = _mod
_spec.loader.exec_module(_mod)

# Flatten-aware paths for this repository.
_mod.OUT = _REPO / "60-percent"
_mod.KICAD = _mod.OUT / "kicad"
_mod.FAB = _mod.OUT / "fab"
_mod.ISM_PRETTY = _REPO / "common" / "kicad" / "ISM.pretty"

if __name__ == "__main__":
    raise SystemExit(_mod.main())
