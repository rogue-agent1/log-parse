#!/usr/bin/env python3
"""Log parser — filter by level, time range, pattern; basic stats."""
import sys, re, collections
LEVELS={"DEBUG":0,"INFO":1,"WARN":2,"WARNING":2,"ERROR":3,"FATAL":4,"CRITICAL":4}
def parse_line(line):
    m=re.match(r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2})?.*?\b(DEBUG|INFO|WARN(?:ING)?|ERROR|FATAL|CRITICAL)\b(.*)",line,re.I)
    if m: return {"time":m.group(1),"level":m.group(2).upper(),"msg":m.group(3).strip(),"raw":line}
    return {"time":None,"level":None,"msg":line.strip(),"raw":line}
def cli():
    if len(sys.argv)<2: print("Usage: log_parse <file> [--level WARN] [--grep PATTERN] [--stats]"); sys.exit(1)
    with open(sys.argv[1]) as f: lines=f.readlines()
    min_level=LEVELS.get(sys.argv[sys.argv.index("--level")+1].upper(),0) if "--level" in sys.argv else 0
    grep=sys.argv[sys.argv.index("--grep")+1] if "--grep" in sys.argv else None
    entries=[parse_line(l) for l in lines]
    if "--stats" in sys.argv:
        counts=collections.Counter(e["level"] for e in entries if e["level"])
        for lvl in ["DEBUG","INFO","WARN","ERROR","FATAL"]:
            if counts.get(lvl): print(f"  {lvl:>8}: {counts[lvl]}")
        print(f"  {'TOTAL':>8}: {len(entries)}")
        return
    for e in entries:
        if e["level"] and LEVELS.get(e["level"],0)<min_level: continue
        if grep and not re.search(grep, e["raw"], re.I): continue
        print(e["raw"].rstrip())
if __name__=="__main__": cli()
