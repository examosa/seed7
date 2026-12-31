#!/usr/bin/env python3
"""Verify Cosmopolitan APE header integrity, embedded /zip/lib contents, and SHA-256 invariance."""

from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

APE_MAGICS = (b"MZqFpD=", b"jartsr=")
MACHO_MAGICS = (
    b"\xfe\xed\xfa\xce",
    b"\xce\xfa\xed\xfe",
    b"\xfe\xed\xfa\xcf",
    b"\xcf\xfa\xed\xfe",
    b"\xca\xfe\xba\xbe",
    b"\xbe\xba\xfe\xca",
)
READ_LIMIT = 8192
ASSIMILATE_COND = 'if [ x"$1" = x--assimilate ]; then'


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_ape_header_and_stub(path: Path) -> None:
    with path.open("rb") as fh:
        header = fh.read(READ_LIMIT)

    if header.startswith(b"\x7fELF"):
        raise AssertionError(f"{path}: binary appears assimilated into ELF (starts with \\x7fELF)")
    if header.startswith(MACHO_MAGICS):
        raise AssertionError(f"{path}: binary appears assimilated into Mach-O")
    if not header.startswith(APE_MAGICS):
        raise AssertionError(
            f"{path}: unexpected header magic {header[:8]!r}; expected one of {APE_MAGICS}"
        )

    stub_start = header.find(b"o=$(command")
    if stub_start == -1:
        raise AssertionError(f"{path}: missing embedded APE shell loader stub")
    stub_end = header.find(b"\x00", stub_start)
    if stub_end == -1:
        stub_end = len(header)
    stub = header[stub_start:stub_end].decode("latin1")

    if_stack: list[str] = []
    exec_rw_count = 0
    for raw_line in stub.splitlines():
        line = raw_line.strip()
        if line.startswith("if "):
            if_stack.append(line)
        elif line == "fi":
            if if_stack:
                if_stack.pop()
        if "exec 7<>" in line:
            exec_rw_count += 1
            if ASSIMILATE_COND not in if_stack:
                raise AssertionError(
                    f"{path}: unguarded self-modifying 'exec 7<>' outside --assimilate branch: {line}"
                )

    print(
        f"{path}: unassimilated APE magic {header[:7].decode('ascii')!r} "
        f"({exec_rw_count} exec 7<> site(s), all gated behind --assimilate)"
    )


def verify_embedded_zip(path: Path) -> None:
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
    s7i_files = [n for n in names if n.endswith(".s7i")]
    comp_s7i_files = [n for n in s7i_files if n.startswith("lib/comp/")]

    print(
        f"{path}: {len(s7i_files)} embedded .s7i files "
        f"({len(comp_s7i_files)} under lib/comp/)"
    )
    if "lib/seed7_05.s7i" not in s7i_files:
        raise AssertionError(f"{path}: lib/seed7_05.s7i missing from embedded zip")
    if len(s7i_files) <= 200:
        raise AssertionError(f"{path}: expected >200 .s7i files, got {len(s7i_files)}")
    if len(comp_s7i_files) <= 40:
        raise AssertionError(
            f"{path}: expected >40 lib/comp/*.s7i files, got {len(comp_s7i_files)}"
        )


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(f"Usage: {argv[0]} PRISTINE[:EXECUTED] ...", file=sys.stderr)
        return 2

    checked_pristine: dict[Path, str] = {}
    for spec in argv[1:]:
        if ":" in spec:
            pristine_str, executed_str = spec.split(":", 1)
            pristine_path = Path(pristine_str)
            executed_path = Path(executed_str)
        else:
            pristine_path = Path(spec)
            executed_path = None

        if pristine_path not in checked_pristine:
            verify_ape_header_and_stub(pristine_path)
            verify_embedded_zip(pristine_path)
            checked_pristine[pristine_path] = sha256_file(pristine_path)

        if executed_path is not None:
            pristine_hash = checked_pristine[pristine_path]
            executed_hash = sha256_file(executed_path)
            if pristine_hash != executed_hash:
                raise AssertionError(
                    f"SHA-256 mismatch between pristine {pristine_path} ({pristine_hash}) "
                    f"and executed {executed_path} ({executed_hash})"
                )
            print(f"SHA-256 unchanged: {pristine_path} == {executed_path} ({pristine_hash})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
