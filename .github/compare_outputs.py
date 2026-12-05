"""Compare repro builds with normalization limited to generated metadata."""
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

UUID = re.compile(rb"\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b")
DATE = re.compile(rb"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:?\d{2})?")

ROOT = Path(__file__).resolve().parents[1]
BUILD_TOOLS = ROOT / ".deps" / "build-tools"
if BUILD_TOOLS.is_dir() and str(BUILD_TOOLS) not in sys.path:
    sys.path.insert(0, str(BUILD_TOOLS))

try:
    from compare_openscad_stl import facets as stl_facets
except Exception:  # pragma: no cover
    stl_facets = None

try:
    from kicad_pcb_order import canonical_board
except Exception:  # pragma: no cover
    canonical_board = None

try:
    from kicad_gerber_geometry import geometry as gerber_geometry
except Exception:  # pragma: no cover
    gerber_geometry = None


def manufacture_archive(path):
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"Corrupt archive: {path}")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError(f"Duplicate archive names in {path}")
        files = {}
        for name in names:
            data = archive.read(name)
            if name.endswith(".gbrjob"):
                job = json.loads(data)
                job.get("Header", {}).pop("CreationDate", None)
                files[name] = job
            elif gerber_geometry is not None and data.rstrip().endswith(b"M02*"):
                files[name] = gerber_geometry(data)
            else:
                files[name] = b"\n".join(
                    line for line in data.splitlines()
                    if b"TF.CreationDate" not in line
                    and not line.startswith((b";Date:", b"; Created by ", b"; DRILL file "))
                )
        return files


def normalized(path, root):
    if path.suffix == ".zip":
        return manufacture_archive(path)
    if path.suffix == ".kicad_pcb" and canonical_board is not None:
        return canonical_board(path.read_text())
    if path.suffix == ".stl" and stl_facets is not None:
        return stl_facets(path)
    data = path.read_bytes()
    if path.suffix == ".step":
        return data
    data = data.replace(b"\r\n", b"\n").replace(str(root).encode(), b"<project-root>")
    if path.suffix == ".rpt":
        data = DATE.sub(b"<generated-date>", data)
    if path.suffix in (".kicad_sch", ".kicad_pro"):
        ids = {}
        data = UUID.sub(lambda match: ids.setdefault(
            match.group(), f"<id-{len(ids)}>".encode()
        ), data)
    return data


def relative_outputs(board, mechanical):
    return [
        *(Path("kicad") / f"{board}.{suffix}" for suffix in
          ("kicad_pcb", "kicad_sch", "kicad_pro")),
        *(Path("kicad") / name for name in
          ("erc.rpt", "drc.rpt", "fp-lib-table", "sym-lib-table")),
        Path("fab/BOM.csv"),
        Path(f"fab/{board}-cpl.csv"),
        Path(f"fab/{board}-gerbers.zip"),
        *(Path("shell") / f"{stem}.{suffix}" for stem in mechanical
          for suffix in ("step", "stl")),
    ]


def main():
    command, left, right_or_board, *rest = sys.argv[1:]
    left = Path(left).resolve()
    if command == "remove":
        board, *mechanical = [right_or_board, *rest]
        for relative in relative_outputs(board, mechanical):
            (left / relative).unlink(missing_ok=True)
        return 0
    right = Path(right_or_board).resolve()
    board, *mechanical = rest
    differences = []
    for relative in relative_outputs(board, mechanical):
        source, candidate = left / relative, right / relative
        if (not source.is_file() or not candidate.is_file() or
                not source.stat().st_size or not candidate.stat().st_size):
            differences.append(f"Missing or empty output: {relative}")
        elif normalized(source, left) != normalized(candidate, right):
            differences.append(f"Output differs: {relative}")
        else:
            print(f"Equivalent: {relative}")
    for difference in differences:
        print(difference, file=sys.stderr)
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
