#!/usr/bin/env python3
"""log_parse - Log file parser with pattern matching and aggregation."""
import sys, re
from collections import Counter, defaultdict

class LogEntry:
    def __init__(self, timestamp="", level="", message="", source="", raw=""):
        self.timestamp = timestamp
        self.level = level
        self.message = message
        self.source = source
        self.raw = raw

def parse_log_line(line, pattern=None):
    if pattern is None:
        pattern = r"^(\S+ \S+)\s+(\w+)\s+\[([^\]]*)\]\s+(.*)$"
    m = re.match(pattern, line)
    if m:
        groups = m.groups()
        return LogEntry(
            timestamp=groups[0] if len(groups) > 0 else "",
            level=groups[1] if len(groups) > 1 else "",
            source=groups[2] if len(groups) > 2 else "",
            message=groups[3] if len(groups) > 3 else "",
            raw=line)
    return LogEntry(raw=line, message=line)

def parse_logs(text, pattern=None):
    return [parse_log_line(line, pattern) for line in text.strip().split("\n") if line.strip()]

def count_levels(entries):
    return Counter(e.level for e in entries if e.level)

def filter_level(entries, level):
    return [e for e in entries if e.level.upper() == level.upper()]

def search(entries, keyword):
    return [e for e in entries if keyword.lower() in e.message.lower()]

def group_by_source(entries):
    groups = defaultdict(list)
    for e in entries:
        groups[e.source].append(e)
    return dict(groups)

def test():
    logs = """2024-01-01 10:00:00 INFO [app] Server started
2024-01-01 10:00:01 ERROR [db] Connection failed
2024-01-01 10:00:02 WARN [app] High memory usage
2024-01-01 10:00:03 INFO [app] Request processed
2024-01-01 10:00:04 ERROR [net] Timeout"""
    entries = parse_logs(logs)
    assert len(entries) == 5
    assert entries[0].level == "INFO"
    assert entries[1].source == "db"
    counts = count_levels(entries)
    assert counts["INFO"] == 2
    assert counts["ERROR"] == 2
    errors = filter_level(entries, "ERROR")
    assert len(errors) == 2
    found = search(entries, "connection")
    assert len(found) == 1
    groups = group_by_source(entries)
    assert len(groups["app"]) == 3
    assert len(groups["db"]) == 1
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("log_parse: Log parser. Use --test")
