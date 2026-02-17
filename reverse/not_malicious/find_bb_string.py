import marshal
import re

BB_RE = re.compile(r'^[A-Za-z0-9+/=]{200,}$')

co = marshal.load(open("chall.marshal", "rb"))

hits = []
for i, c in enumerate(co.co_consts):
    if isinstance(c, str) and BB_RE.match(c) and (len(c) % 4 == 0):
        hits.append((i, len(c), c[:40], c[-40:]))

print(f"[+] candidates: {len(hits)}")
for k, (i, L, head, tail) in enumerate(hits[:30]):
    print(f"{k:02d}. const_index={i} len={L} head={head!r} tail={tail!r}")

# dump semua kandidat ke file biar gampang dicoba satu-satu
for k, (i, L, head, tail) in enumerate(hits):
    with open(f"bb_{k:03d}.txt", "w") as f:
        f.write(co.co_consts[i])
print("[+] dumped to bb_###.txt")
