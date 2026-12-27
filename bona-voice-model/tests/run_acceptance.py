#!/usr/bin/env python3
"""Text-layer acceptance for Bona Voice v2.

Normalizes every acceptance sentence and checks the machine-verifiable
gates (no digits, no Latin acronyms, no گ, جنيه vocalized). The audio
gates (ج = g, جنيه Egyptian, ق = همزة, one fixed voice) still require
generating on the Egyptian checkpoint and listening sentence by sentence;
see acceptance.md. Usage: python3 tests/run_acceptance.py [--show]
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from normalize_bona import normalize

def main():
    show = "--show" in sys.argv
    lines = [l.strip() for l in
             (Path(__file__).parent / "acceptance-sentences.txt")
             .read_text(encoding="utf-8").splitlines() if l.strip()]
    failures = []
    for i, line in enumerate(lines, 1):
        out = normalize(line)
        problems = []
        if re.search(r"\d", out):
            problems.append("digits survived")
        if re.search(r"[A-Za-z]", out):
            problems.append("Latin survived")
        if "گ" in out:
            problems.append("گ emitted (R1 violation)")
        if "جنيه" in line and "جِنِيه" not in out:
            problems.append("جنيه not vocalized (R2 violation)")
        if problems:
            failures.append((i, line, out, problems))
        if show:
            print(f"{i:02d}. {out}")
    print(f"{len(lines) - len(failures)}/{len(lines)} sentences pass "
          f"text-layer gates")
    for i, line, out, problems in failures:
        print(f"FAIL {i}: {problems}\n  in:  {line}\n  out: {out}")
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())
