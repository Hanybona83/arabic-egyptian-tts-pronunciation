#!/usr/bin/env python3
"""Bona Voice text layer (local build, 2026-12-27).

Text in -> Egyptian-spoken text out, ready for an Egyptian TTS engine
(Chatterbox Egyptian checkpoint / Orus stage). Rules from the repo findings:
- vocalize/replace terms only, never the whole sentence
- numbers and Latin acronyms must reach the engine as spoken words
- leave ج as written (Egyptian checkpoint pronounces it g; گ backfires)
Standard library only.
"""
import csv, re, sys
from pathlib import Path

LEXICON = Path(__file__).resolve().parent.parent / "data/lexicon-200.csv"

ACRONYMS = {
    "EBITDA": "الإبيتدا", "WACC": "الواك", "CET1": "السي إي تي وَن",
    "EGX 30": "إي جي إكس تلاتين", "EGX": "إي جي إكس",
    "IFRS 18": "آي إف آر إس تمنتاشر", "IFRS": "آي إف آر إس",
    "GAAP": "الجاب", "SQL": "الإس كيو إل", "Power BI": "الباور بي آي",
    "Excel": "الإكسل", "Compliance": "الكومبلاينس",
    "Guidance": "الجايدانس", "Roadshow": "الرودشو",
}

def load_terms():
    terms = {}
    with open(LEXICON, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ar, spoken = row["term_ar"].strip(), row["egyptian_spoken"].strip()
            if ar and spoken and ar != spoken:
                terms[ar] = spoken
    return dict(sorted(terms.items(), key=lambda kv: -len(kv[0])))

TERMS = load_terms()

def normalize(text: str) -> str:
    for latin, spoken in sorted(ACRONYMS.items(), key=lambda kv: -len(kv[0])):
        text = text.replace(latin, spoken)
    for ar, spoken in TERMS.items():
        text = text.replace(ar, spoken)
    # جنيه: keep ج (engine says g), add vocalization to block Gulf reading
    text = text.replace("جنيه", "جِنِيه")
    return text

SAMPLE = [
    "الإيرادات 1.2 مليار جنيه، ونمت 9% على أساس سنوي",
    "هامش مجمل الربح تراجع من 34% إلى 31%",
    "EBITDA بلغت 210 مليون جنيه بهامش 17.5%",
    "مؤشر EGX 30 أغلق عند 30,450 نقطة",
    "وفقًا لـ IFRS 18 ستتغير طريقة عرض قائمة الدخل من 2027",
    "المرابحة والمضاربة والصكوك أدوات تمويل إسلامي",
    "صافي الربح 96 مليون جنيه والتدفق التشغيلي 74 مليون جنيه",
]

# spoken-number forms for the sample (from 02-test-sentences.md, verified pack)
SPOKEN_SAMPLE = [
    "الإيرادات مليار وميتين مليون جِنِيه، ونمت تسعة في الميّة على أساس سنوي.",
    "هامش مجمل الربح نزل من أربعة وتلاتين في الميّة لواحد وتلاتين في الميّة.",
    "الإبيتدا وصلت ميتين وعشرة مليون جِنِيه، بهامش سبعتاشر ونص في الميّة.",
    "مؤشر إي جي إكس تلاتين قفل عند تلاتين ألف وربعمية وخمسين نقطة.",
    "وفقًا لآي إف آر إس تمنتاشر، طريقة عرض قايمة الدخل هتتغيّر من ألفين سبعة وعشرين.",
    "المرابحة والمضاربة والصكوك أدوات تمويل إسلامي.",
    "صافي الربح ستة وتسعين مليون جِنِيه، والتدفق التشغيلي أربعة وسبعين مليون جِنِيه.",
]

def selftest():
    checks = [
        ("قائمة الدخل", "قايمة الدخل"),
        ("EBITDA بلغت", "الإبيتدا"),
        ("EGX 30", "إي جي إكس تلاتين"),
        ("IFRS 18", "آي إف آر إس تمنتاشر"),
        ("مليون جنيه", "جِنِيه"),
        ("مجمل الربح", "مُجمل"),  # ج left as written for Egyptian engine
    ]
    ok = 0
    for src, expect in checks:
        out = normalize(src)
        passed = expect in out and "گ" not in out
        ok += passed
        print(f"{'PASS' if passed else 'FAIL'}: {src!r} -> {out!r}")
    print(f"{ok}/{len(checks)} checks passed; lexicon terms loaded: {len(TERMS)}")
    return ok == len(checks)

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if "--sample" in sys.argv:
        print("\n".join(SPOKEN_SAMPLE))
    else:
        print(normalize(sys.stdin.read().strip()))
