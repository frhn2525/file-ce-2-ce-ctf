#!/usr/bin/env python3
"""Extract code object (.pyc payload) from PyInstaller PYZ archive.

Usage:
  python extract_pyz.py /path/to/chall chall

It will print basic info and optionally write out marshaled code object.
"""

from __future__ import annotations

import sys
import marshal
import zlib
from dataclasses import dataclass


@dataclass
class PyzEntry:
    name: str
    typ: int
    pos: int
    length: int


def load_pyz(path: str):
    data = open(path, "rb").read()
    pyz_off = data.find(b"PYZ\0")
    if pyz_off == -1:
        raise SystemExit("PYZ\0 not found — not a PyInstaller onefile (or different format).")

    # For PyInstaller, TOC offset is stored as big-endian at pyz_off+8
    toc_rel = int.from_bytes(data[pyz_off + 8 : pyz_off + 12], "big")
    toc_abs = pyz_off + toc_rel

    toc = marshal.loads(data[toc_abs:])
    # toc items: (name, (typ, pos, length))
    entries: list[PyzEntry] = []
    for name, (typ, pos, length) in toc:
        entries.append(PyzEntry(name=name, typ=typ, pos=pos, length=length))

    return data, pyz_off, entries


def extract_module(data: bytes, pyz_off: int, entries: list[PyzEntry], modname: str):
    for e in entries:
        if e.name == modname:
            blob = data[pyz_off + e.pos : pyz_off + e.pos + e.length]
            dec = zlib.decompress(blob)
            # dec contains marshaled code object
            co = marshal.loads(dec)
            return co
    raise KeyError(f"module not found in PYZ: {modname}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python extract_pyz.py /path/to/chall <module_name>")
        raise SystemExit(2)

    path = sys.argv[1]
    mod = sys.argv[2]

    data, pyz_off, entries = load_pyz(path)
    print(f"[+] PYZ found at offset: 0x{pyz_off:x}")
    print(f"[+] Entries: {len(entries)}")

    # Show a few names
    for e in entries[:20]:
        print(" -", e.name)

    co = extract_module(data, pyz_off, entries, mod)
    print(f"[+] Extracted code object for module: {mod}")
    print("    co_name:", co.co_name)
    print("    co_filename:", co.co_filename)
    print("    co_consts len:", len(co.co_consts))

    # Optional: write marshaled code object to file
    out = f"{mod}.marshal"
    with open(out, "wb") as f:
        f.write(marshal.dumps(co))
    print(f"[+] Wrote marshaled code object to: {out}")


if __name__ == "__main__":
    main()
