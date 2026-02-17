#!/usr/bin/env python3
"""Reverse-base64 decoder used by the challenge."""

from __future__ import annotations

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


if __name__ == "__main__":
    import sys
    # Ensure there is an argument provided to avoid an IndexError
    if len(sys.argv) < 2:
        print("Usage: python3 bb_decode.py <string_or_file>")
        sys.exit(1)
        
    arg = sys.argv[1]
    if arg.endswith(".txt"):
        s = open(arg, "r").read().strip()
    else:
        s = arg.strip()

    raw = bb_decode(s)
    print(raw.decode("utf-8", errors="replace"))
