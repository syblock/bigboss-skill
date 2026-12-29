#!/usr/bin/env python3
"""Token cost per Claude Code agent. Usage: python3 agent_cost.py <regex> [hours=24]

Scans $CLAUDE_CONFIG_DIR/projects (default ~/.claude/projects) transcripts whose first prompt matches <regex> (subagents count
under their own file). Weighted = input + 1.25*cache_write + 0.1*cache_read + 5*output,
a relative unit, not a bill. Other harnesses keep logs elsewhere and are not read.
"""
import collections, datetime, glob, json, os, re, sys, time

if len(sys.argv) < 2:
    sys.exit(__doc__)
pattern, hours = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 24
root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
rows = []
for path in glob.glob(root + "/**/*.jsonl", recursive=True):
    if time.time() - os.path.getmtime(path) > hours * 3600:
        continue
    first, usage, times = None, {}, []
    for line in open(path, errors="ignore"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("timestamp"):
            times.append(datetime.datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")))
        message = entry.get("message") or {}
        if entry.get("type") == "user" and first is None:
            content = message.get("content")
            if isinstance(content, list):
                content = " ".join(p.get("text", "") for p in content if isinstance(p, dict))
            first = content or None
        if entry.get("type") == "assistant" and message.get("usage"):
            usage[message.get("id")] = message["usage"]
    if not usage or not times or not re.search(pattern, first or "", re.I):
        continue
    total, peak = collections.Counter(), 0
    for u in usage.values():
        context = 0
        for key in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"):
            total[key] += u.get(key) or 0
            if key != "output_tokens":
                context += u.get(key) or 0
        peak = max(peak, context)
    weighted = (total["input_tokens"] + 1.25 * total["cache_creation_input_tokens"]
                + 0.1 * total["cache_read_input_tokens"] + 5 * total["output_tokens"]) / 1e6
    minutes = (max(times) - min(times)).total_seconds() / 60
    label = " ".join(re.sub(r"^\[T3 Code:.*?\]\s*", "", first, flags=re.S).split())[:70]
    rows.append((weighted, sum(total.values()) / 1e6, total["output_tokens"] / 1e3, peak / 1e3, len(usage), minutes, label))

all_weighted = sum(r[0] for r in rows) or 1
print("share  weighted_M  raw_M  out_k  peak_k  calls  wall_min  first prompt")
for w, raw, out, peak, calls, minutes, label in sorted(rows, reverse=True):
    print(f"{100 * w / all_weighted:4.0f}%  {w:10.2f}  {raw:5.1f}  {out:5.0f}  {peak:6.0f}  {calls:5d}  {minutes:8.0f}  {label}")
