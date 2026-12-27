#!/usr/bin/env python3
"""Validate fine-tune sentences and emit train/val split (stdlib only)."""
import json, random
from pathlib import Path
root = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in open(root/"data/finetune-sentences.jsonl", encoding="utf-8")]
assert len(rows) >= 500, len(rows)
assert all(10 <= len(r["text"]) <= 220 for r in rows)
assert len({r["text"] for r in rows}) == len(rows), "duplicates"
random.seed(7); random.shuffle(rows)
cut = int(len(rows)*0.95)
for name, part in [("train", rows[:cut]), ("val", rows[cut:])]:
    with open(root/f"data/{name}.jsonl", "w", encoding="utf-8") as f:
        for r in part: f.write(json.dumps(r, ensure_ascii=False)+"\n")
    print(name, len(part))
print("OK total", len(rows))
