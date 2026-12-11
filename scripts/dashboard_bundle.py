#!/usr/bin/env python3
"""The dashboard archive: core's release asset that products install (US-17, spec 541; ADR-0060, ADR-0062).

One archive per release, `ai-factory-dashboard-vX.Y.Z.tar.gz`, holds the regular files of the
dashboard's build (`dashboard/dist`) at relative POSIX paths, without a top directory and without the
build's internal `.vite/` directory. `pack` is deterministic: sorted names, owner and group 0, mode
0644, one modification time for every member (the tagged commit's), USTAR (no PAX time headers) in
a gzip stream without a time or a file name – equal files give equal bytes, so the SHA-256 is the
archive's identity. `read` never extracts: it returns the members' bytes and refuses anything that
is not a plain relative path to a regular file, so a caller can never write outside its directory.

Used by `scripts/release.py publish` (pack, then the digest check before the tag) and by
`generator/factory/product.py` (product sync, `--check` and init read the archive of the lock's tag).
Standard library only.

Usage:
  dashboard_bundle.py pack --dist DIR --out FILE --mtime SECONDS   # prints the SHA-256
  dashboard_bundle.py read FILE                                     # lists path, size, sha256
Exit: 0 done, 1 refused (the reason on stderr), 64 usage.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import re
import sys
import tarfile
from pathlib import Path, PurePosixPath

PREFIX = "ai-factory-dashboard-"
SUFFIX = ".tar.gz"
TAG = re.compile(r"v\d+\.\d+\.\d+")
INDEX = "index.html"
SKIPPED = ".vite"  # Vite's build manifest directory: the page does not load it
MAX_MEMBERS = 2000
MAX_BYTES = 64 * 1024 * 1024  # unpacked; the bundle is about 2 MB
MODE = 0o644


def asset_name(tag: str) -> str:
    """The archive's name for a release tag `vX.Y.Z`."""
    if not TAG.fullmatch(tag or ""):
        raise ValueError(f"not a release tag vX.Y.Z: {tag!r}")
    return f"{PREFIX}{tag}{SUFFIX}"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _files(dist: Path) -> list[tuple[str, Path]]:
    if not dist.is_dir():
        raise ValueError(f"{dist}: not a directory (build the dashboard first)")
    found: list[tuple[str, Path]] = []
    for path in sorted(dist.rglob("*")):
        rel = path.relative_to(dist).as_posix()
        if rel.split("/")[0] == SKIPPED:
            continue
        if path.is_symlink():
            raise ValueError(f"{rel}: a symbolic link; the archive holds regular files only")
        if path.is_file():
            found.append((rel, path))
    if not found:
        raise ValueError(f"{dist}: no files")
    if INDEX not in {rel for rel, _ in found}:
        raise ValueError(f"{dist}: no {INDEX}")
    return sorted(found)


def pack_bytes(dist: Path, mtime: int) -> bytes:
    """The archive of `dist` as bytes (see the module docstring)."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for rel, path in _files(dist):
            data = path.read_bytes()
            info = tarfile.TarInfo(rel)
            info.size, info.mtime, info.mode = len(data), int(mtime), MODE
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            try:
                tar.addfile(info, io.BytesIO(data))
            except ValueError as exc:  # a name USTAR cannot hold
                raise ValueError(f"{rel}: {exc}") from None
    out = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=out, mtime=0, compresslevel=9) as stream:
        stream.write(raw.getvalue())
    return out.getvalue()


def pack(dist: Path, out: Path, mtime: int) -> str:
    """Write the archive of `dist` to `out`; returns its SHA-256."""
    data = pack_bytes(dist, mtime)
    out.write_bytes(data)
    return sha256(data)


def _check_name(name: str) -> str:
    if not name or "\\" in name or name.startswith("/") or PurePosixPath(name).is_absolute():
        raise ValueError(f"{name!r}: not a relative path")
    parts = name.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"{name!r}: an empty, '.' or '..' path component")
    return name


def read(data: bytes) -> dict[str, bytes]:
    """The members of an archive by relative path; ValueError naming the member it refuses."""
    try:
        tar = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    except (tarfile.TarError, OSError, EOFError) as exc:
        raise ValueError(f"not a gzip tar archive ({exc})") from None
    members: dict[str, bytes] = {}
    folded: dict[str, str] = {}
    total = 0
    try:
        with tar:
            for count, info in enumerate(tar, start=1):
                if count > MAX_MEMBERS:
                    raise ValueError(f"more than {MAX_MEMBERS} members")
                name = _check_name(info.name)
                if not info.isreg():
                    raise ValueError(f"{name!r}: not a regular file")
                if name in members:
                    raise ValueError(f"{name!r}: a duplicate member")
                other = folded.get(name.casefold())
                if other is not None:
                    raise ValueError(f"{name!r}: differs from {other!r} only by case")
                total += info.size
                if total > MAX_BYTES:
                    raise ValueError(f"more than {MAX_BYTES} bytes unpacked")
                handle = tar.extractfile(info)
                content = handle.read() if handle is not None else b""
                if len(content) != info.size:
                    raise ValueError(f"{name!r}: truncated")
                members[name] = content
                folded[name.casefold()] = name
    except (tarfile.TarError, OSError, EOFError) as exc:
        raise ValueError(f"not a valid archive ({exc})") from None
    if INDEX not in members:
        raise ValueError(f"no {INDEX}" if members else "an empty archive")
    return members


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    packing = sub.add_parser("pack", help="pack a built dashboard")
    packing.add_argument("--dist", type=Path, required=True)
    packing.add_argument("--out", type=Path, required=True)
    packing.add_argument("--mtime", type=int, required=True, help="every member's time (Unix seconds)")
    reading = sub.add_parser("read", help="check an archive and list its members")
    reading.add_argument("archive", type=Path)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 64 if exc.code else 0
    try:
        if args.command == "pack":
            print(pack(args.dist, args.out, args.mtime))
        else:
            for name, content in read(args.archive.read_bytes()).items():
                print(f"{name}\t{len(content)}\t{sha256(content)}")
    except (ValueError, OSError) as exc:
        print(f"dashboard_bundle: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
