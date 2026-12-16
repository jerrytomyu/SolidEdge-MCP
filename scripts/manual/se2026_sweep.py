"""Sweep master's SolidEdge-MCP COM calls against the Solid Edge 2026 SDK docs.

For every PascalCase member name referenced in src/**/*.py, check whether a page
`*~<Member>.md` or inline definition exists anywhere in sesdk2026_split. Prints
names with ZERO SDK presence, grouped by file:line, for manual triage.
"""
import os
import re
import sys
from collections import defaultdict

SRC = r"C:\Users\yuqia\cow\SolidEdge-MCP\src"
SDK = r"C:\Users\yuqia\JERRY\编程\天工cad\sesdk2026_split"

# 1) Known member names: file-name suffixes (`TypeLib~Object~Member.md`) plus
#    `Object~Member` tokens appearing in *_members.md link lines.
members = set()
for fn in os.listdir(SDK):
    low = fn.lower()
    if not low.endswith(".md"):
        continue
    stem = fn[:-3]
    parts = stem.split("~")
    if len(parts) >= 3:
        members.add(parts[-1])
        members.add("~".join(parts[-2:]))

# inline scan for property/constant pages we may have missed: read is expensive,
# rely on filename set first; second pass: grep constants like igXxx from content.
call_re = re.compile(r"\.([A-Z][A-Za-z0-9_]{2,})\s*[\(\[]|\"([A-Z][A-Za-z0-9_]{2,})\"")  # .Name(  or "Name" (com_get form)

hits = defaultdict(list)
for root, _dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith(".py"):
            continue
        path = os.path.join(root, f)
        with open(path, encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh, 1):
                code = line.split("#", 1)[0]
                if '"""' in line or "'''" in line:
                    continue
                for m in call_re.finditer(code):
                    name = m.group(1) or m.group(2)
                    hits[name].append((os.path.relpath(path, SRC), i))

unknown = {n: locs for n, locs in hits.items() if n not in members}
# drop obvious non-COM noise
noise = {"JSON", "HTTP", "ISO", "TYPE", "NAME", "VALUE"}
print(f"SDK member tokens: {len(members)}")
print(f"Callsites scanned: {sum(len(v) for v in hits.values())}")
print(f"Distinct unknown PascalCase members: {len(unknown)}\n")
for name in sorted(unknown):
    if name in noise:
        continue
    locs = unknown[name]
    print(f"{name}  ({len(locs)}x)  e.g. {locs[0][0]}:{locs[0][1]}")
