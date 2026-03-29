#!/usr/bin/env python3
"""log_parse - Log file analyzer."""
import sys, argparse, json, re
from collections import Counter, defaultdict

PATTERNS = {"apache": r'(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) \S+" (\d+) (\d+)', "nginx": r'(\S+) - \S+ \[([^\]]+)\] "(\S+) (\S+) \S+" (\d+) (\d+)', "syslog": r'(\S+ +\d+ \d+:\d+:\d+) (\S+) (\S+?)(?:\[\d+\])?: (.+)'}

def parse_line(line, fmt="auto"):
    for name, pattern in PATTERNS.items():
        m = re.match(pattern, line)
        if m:
            groups = m.groups()
            if name in ("apache", "nginx"):
                return {"format": name, "ip": groups[0], "time": groups[1], "method": groups[2], "path": groups[3], "status": int(groups[4]), "size": int(groups[5])}
            elif name == "syslog":
                return {"format": name, "time": groups[0], "host": groups[1], "service": groups[2], "message": groups[3]}
    return {"format": "unknown", "raw": line.strip()}

def main():
    p = argparse.ArgumentParser(description="Log parser")
    p.add_argument("file")
    p.add_argument("--top-ips", type=int, default=10)
    p.add_argument("--top-paths", type=int, default=10)
    p.add_argument("--errors", action="store_true")
    p.add_argument("--limit", type=int, default=0)
    args = p.parse_args()
    with open(args.file) as f:
        lines = f.readlines()
    if args.limit: lines = lines[:args.limit]
    entries = [parse_line(l) for l in lines if l.strip()]
    ips = Counter(e.get("ip","") for e in entries if e.get("ip"))
    paths = Counter(e.get("path","") for e in entries if e.get("path"))
    statuses = Counter(e.get("status",0) for e in entries if e.get("status"))
    errors = [e for e in entries if e.get("status", 0) >= 400]
    result = {"total_lines": len(entries), "formats": Counter(e["format"] for e in entries), "top_ips": ips.most_common(args.top_ips), "top_paths": paths.most_common(args.top_paths), "status_codes": dict(statuses)}
    if args.errors: result["errors"] = errors[:50]
    print(json.dumps(result, indent=2))

if __name__ == "__main__": main()
