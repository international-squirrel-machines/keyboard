"""Compare repro builds with normalization limited to generated metadata."""
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

UUID = re.compile(rb"\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b")
DATE = re.compile(rb"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:?\d{2})?")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / ".deps" / "build-tools") not in sys.path:
    sys.path.insert(0, str(ROOT / ".deps" / "build-tools"))
try:
    from compare_openscad_stl import facets as stl_facets
except Exception:  # pragma: no cover - local syntax checks without deps
    stl_facets = None


def archive_data(path):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError(f"Duplicate archive names in {path}")
        contents = {}
        for name in names:
            data = archive.read(name)
            if name.endswith(".gbrjob"):
                job = json.loads(data)
                job.get("Header", {}).pop("CreationDate", None)
                data = json.dumps(job, sort_keys=True).encode()
            else:
                data = b"\n".join(
                    line for line in data.splitlines()
                    if b"TF.CreationDate" not in line and not line.startswith(b";Date:")
                )
            contents[name] = data
        return contents


def normalized(path, root):
    if path.suffix == ".zip":
        return archive_data(path)
    data = path.read_bytes()
    if path.suffix in (".stl", ".step"):
        return data
    data = data.replace(b"\r\n", b"\n").replace(str(root).encode(), b"<project-root>")
    if path.suffix == ".rpt":
        data = DATE.sub(b"<generated-date>", data)
    if path.suffix in (".kicad_sch", ".kicad_pcb", ".kicad_pro"):
        ids = {}
        data = UUID.sub(lambda match: ids.setdefault(
            match.group(), f"<id-{len(ids)}>".encode()
        ), data)
    return data


def same_output(source, candidate, root_left, root_right):
    if source.suffix == ".stl" and stl_facets is not None:
        return stl_facets(source) == stl_facets(candidate)
    return normalized(source, root_left) == normalized(candidate, root_right)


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
        elif not same_output(source, candidate, left, right):
            differences.append(f"Output differs: {relative}")
        else:
            print(f"Equivalent: {relative}")
    for difference in differences:
        print(difference, file=sys.stderr)
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
