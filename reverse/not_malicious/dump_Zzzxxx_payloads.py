#!/usr/bin/env python3
"""Decode BB payload and split by ZZZXXX marker.

Usage:
  python dump_zzzxxx_payloads.py '<bb_encoded_payload>'
"""

from __future__ import annotations
import ast
import sys

alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
CHARS = alphabet[::-1]

def bb_decode(s: str) -> bytes:
    override = s.count("=")
    s2 = s.replace("=", "A")
    bits = ""
    for ch in s2:
        bits += format(CHARS.index(ch), "06b")
    out = bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))
    return out[:-override] if override else out

def try_extract_bytes_literal(mid: str) -> bytes | None:
    mid = mid.strip()
    if not (mid.startswith("b'") or mid.startswith('b"')):
        return None
    try:
        val = ast.literal_eval(mid)
        if isinstance(val, (bytes, bytearray)):
            return bytes(val)
    except Exception:
        return None
    return None

def main():
    if len(sys.argv) != 2:
        # Cek jika argumen adalah file .txt
        print("Usage: python dump_zzzxxx_payloads.py '<bb_encoded_payload_or_filename>'")
        sys.exit(2)

    arg = sys.argv[1]
    # Tambahan: Biar bisa baca langsung dari file bb_00x.txt
    if arg.endswith(".txt"):
        try:
            with open(arg, "r") as f:
                content = f.read().strip()
        except Exception as e:
            print(f"Error reading file: {e}")
            sys.exit(1)
    else:
        content = arg

    try:
        decoded = bb_decode(content)
        text = decoded.decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Error decoding: {e}")
        sys.exit(1)

    parts = text.split("ZZZXXX")
    print(f"[+] split parts: {len(parts)}")

    for i, p in enumerate(parts):
        print("\n" + "=" * 60)
        print(f"[part {i}] len={len(p)}")
        print(p[:400])
        if len(p) > 400:
            print("... (truncated) ...")

    if len(parts) >= 3:
        mid = parts[1]
        ct = try_extract_bytes_literal(mid)
        if ct is not None:
            print("\n[+] Extracted ciphertext bytes literal:")
            print(f"    length: {len(ct)}")
            print(f"    head: {ct.hex()[:32]}")

if __name__ == "__main__":
    main()
