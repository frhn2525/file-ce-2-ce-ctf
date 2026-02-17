#!/usr/bin/env python3
import re
import urllib.parse
from collections import defaultdict

with open('access.log', 'r') as f:
    lines = f.readlines()

pattern = re.compile(
    r'CAST\((\w+)%20AS%20NCHAR\).*?LIMIT%200%2C1\)%2C(\d+)%2C1\)\)(%3E|%21%3D|%3C|%3D)(\d+)',
    re.IGNORECASE
)

results = defaultdict(lambda: defaultdict(list))

for line in lines:
    match = re.search(r'family=(.+?) HTTP', line)
    if not match:
        continue
    
    payload_raw = match.group(1)
    payload = urllib.parse.unquote(payload_raw)
    
    m = re.search(
        r"CAST\((\w+)\s+AS\s+NCHAR\).*?LIMIT\s+0,1\),(\d+),1\)\)(>|!=|<|=)(\d+)",
        payload, re.IGNORECASE
    )
    if m:
        column = m.group(1)
        position = int(m.group(2))
        operator = m.group(3)
        threshold = int(m.group(4))
        results[column][position].append((operator, threshold))

print("[*] Extracted blind SQLi data reconstruction:\n")
for column in sorted(results.keys()):
    print(f"Column: {column}")
    reconstructed = ""
    for pos in sorted(results[column].keys()):
        comparisons = results[column][pos]
        
        confirmed = None
        for op, val in comparisons:
            if op == "!=":
                confirmed = val
                break
        
        if confirmed is not None:
            char = chr(confirmed)
            reconstructed += char
        else:
            gt_true_max = 0
            gt_false_min = 999
            for op, val in comparisons:
                if op == ">":
                    pass
            
            if comparisons:
                last_op, last_val = comparisons[-1]
                reconstructed += f"[?{last_val}]"
            else:
                reconstructed += "?"
    
    print(f"  Value: {reconstructed}")
    print(f"  Positions: {sorted(results[column].keys())}")
    print()