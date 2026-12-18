#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Egyptian Arabic text normalization for TTS.

Three passes, in this order:

1. Latin acronyms -> Arabic phonetic spelling   (NPV -> إن بي في)
2. Numbers        -> Egyptian Arabic words      (118 -> مية وتمنتاشر, 9.5% -> تسعة فاصلة خمسة في المية)
3. Terminology    -> fixed, fully-vocalized forms, terms only (never the whole text)

The lexicon lives in lexicon_ar_eg_finance.csv and is applied word-by-word with
Arabic prefix support (و / ف / ب / ل / ك), so "والميزانية العمومية" keeps its
conjunction and still gets the vocalized term.

Deliberately NOT done here: full automatic diacritization of the whole text.
It damages Egyptian colloquial Arabic (see README).

Usage:
    python3 normalize_ar_eg.py input.txt > output.txt
    python3 normalize_ar_eg.py --selftest
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEXICON_FILE = os.path.join(HERE, "lexicon_ar_eg_finance.csv")

# Arabic letters and digits, used for word boundaries. Deliberately excludes
# Arabic punctuation such as ، ؛ ؟ which must not block a match.
AR_LETTER = r"\w\u0621-\u064A\u0660-\u0669\u066E-\u06D3"
AR_PREFIXES = "وفبلك"

# ---------------------------------------------------------------- acronyms

ACRONYMS = {
    "EBITDA": "إيبيتدا",
    "NPV": "إن بي في",
    "IRR": "آي آر آر",
    "WACC": "واك",
    "EBIT": "إيبت",
    "ROE": "آر أو إي",
    "ROI": "آر أو آي",
    "EPS": "إي بي إس",
    "KPI": "كي بي آي",
    "KPIs": "كي بي إيز",
    "IFRS": "آي إف آر إس",
    "GAAP": "جاب",
    "CFO": "سي إف أو",
    "CEO": "سي إي أو",
    "SWOT": "سوات",
    "PESTEL": "بيستل",
    "B2B": "بي تو بي",
    "B2C": "بي تو سي",
}

_ACRONYM_RE = re.compile(
    r"(?<![A-Za-z0-9])("
    + "|".join(sorted((re.escape(k) for k in ACRONYMS), key=len, reverse=True))
    + r")(?![A-Za-z0-9])"
)

# ---------------------------------------------------------------- numbers

_ONES = ["صفر", "واحد", "اتنين", "تلاتة", "أربعة", "خمسة", "ستة", "سبعة", "تمانية", "تسعة"]
_TEENS = {
    10: "عشرة", 11: "حداشر", 12: "اتناشر", 13: "تلطاشر", 14: "أربعتاشر",
    15: "خمستاشر", 16: "ستاشر", 17: "سبعتاشر", 18: "تمنتاشر", 19: "تسعتاشر",
}
_TENS = {
    20: "عشرين", 30: "تلاتين", 40: "أربعين", 50: "خمسين",
    60: "ستين", 70: "سبعين", 80: "تمانين", 90: "تسعين",
}
_HUNDREDS = {
    100: "مية", 200: "ميتين", 300: "تلتمية", 400: "ربعمية", 500: "خمسمية",
    600: "ستمية", 700: "سبعمية", 800: "تمنمية", 900: "تسعمية",
}

_SCALES = (
    (10 ** 9, "مليار", "مليارين"),
    (10 ** 6, "مليون", "مليونين"),
    (1000, "ألف", "ألفين"),
)

_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

_NUMBER_RE = re.compile(
    r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:[.٫](\d+))?([ \t]*(?:%|٪))?"
)


def _under_1000(n: int) -> str:
    parts = []
    hundreds = (n // 100) * 100
    rest = n % 100
    if hundreds:
        parts.append(_HUNDREDS[hundreds])
    if rest:
        if rest in _TEENS:
            parts.append(_TEENS[rest])
        elif rest < 10:
            parts.append(_ONES[rest])
        else:
            tens, ones = (rest // 10) * 10, rest % 10
            if ones:
                parts.append(_ONES[ones] + " و" + _TENS[tens])
            else:
                parts.append(_TENS[tens])
    return " و".join(parts)


def int_to_words(n: int) -> str:
    """Cardinal number in Egyptian Arabic words."""
    if n == 0:
        return "صفر"
    if n < 0:
        return "سالب " + int_to_words(-n)
    parts = []
    for value, singular, dual in _SCALES:
        count, n = divmod(n, value)
        if not count:
            continue
        if count == 1:
            parts.append(singular)
        elif count == 2:
            parts.append(dual)
        else:
            parts.append(_under_1000(count) + " " + singular)
    if n:
        parts.append(_under_1000(n))
    return " و".join(parts)


def _number_replacement(match: re.Match) -> str:
    integer = int(match.group(1).replace(",", ""))
    fraction = match.group(2)
    percent = match.group(3)  # includes any whitespace before the % sign
    words = int_to_words(integer)
    if fraction:
        words += " فاصلة " + " ".join(_ONES[int(d)] for d in fraction)
    if percent:
        words += " في المية"
    return words


def convert_numbers(text: str) -> str:
    return _NUMBER_RE.sub(_number_replacement, text)


# ---------------------------------------------------------------- lexicon

def load_lexicon(path: str = LEXICON_FILE):
    """Return [(term, vocalized), ...] from the CSV."""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            term = (row.get("term") or "").strip()
            vocalized = (row.get("vocalized") or "").strip()
            if term and vocalized:
                rows.append((term, vocalized))
    return rows


def _term_variants(term: str, vocalized: str):
    """A definite term also matches without its initial "ال"."""
    variants = [(term, vocalized)]
    if term.startswith("ال") and len(term) > 3 and vocalized.startswith("ال"):
        variants.append((term[2:], vocalized[2:]))
    return variants


def build_patterns(lexicon):
    patterns = []
    for term, vocalized in sorted(lexicon, key=lambda item: len(item[0]), reverse=True):
        for written, spoken in _term_variants(term, vocalized):
            pattern = re.compile(
                r"(?<![" + AR_LETTER + r"])([" + AR_PREFIXES + r"]{0,2})"
                + re.escape(written)
                + r"(?![" + AR_LETTER + r"])"
            )
            patterns.append((pattern, spoken))
    return patterns


def apply_lexicon(text: str, patterns=None) -> str:
    if patterns is None:
        patterns = build_patterns(load_lexicon())
    for pattern, spoken in patterns:
        text = pattern.sub(lambda m, spoken=spoken: m.group(1) + spoken, text)
    return text


def apply_acronyms(text: str) -> str:
    return _ACRONYM_RE.sub(lambda m: ACRONYMS[m.group(1)], text)


# ---------------------------------------------------------------- public API

def normalize(text: str, lexicon_patterns=None) -> str:
    """Normalize Egyptian Arabic narration text for TTS."""
    text = text.translate(_ARABIC_DIGITS)
    text = apply_acronyms(text)
    text = convert_numbers(text)
    text = apply_lexicon(text, lexicon_patterns)
    return text


def normalize_file(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return normalize(handle.read())


def _selftest() -> int:
    patterns = build_patterns(load_lexicon())
    cases = [
        ("118", "مية وتمنتاشر"),
        ("9.5%", "تسعة فاصلة خمسة في المية"),
        ("2,500", "ألفين وخمسمية"),
        ("118 مليون", "مية وتمنتاشر مليون"),
        ("EBITDA", "إيبيتدا"),
        ("NPV", "إن بي في"),
        ("قائمة الدخل", "قَائِمَةِ الدَّخْل"),
        ("في قائمة الدخل", "في قَائِمَةِ الدَّخْل"),
        ("والميزانية العمومية", "والمِيزَانِيَّةِ العُمُومِيَّة"),
        ("الإيرادات", "الإِيرَادَات"),
        ("إيرادات", "إِيرَادَات"),
    ]
    failures = 0
    for source, expected in cases:
        got = normalize(source, patterns)
        if got != expected:
            failures += 1
            print("FAIL  %-28r -> %r (expected %r)" % (source, got, expected))
        else:
            print("ok    %-28r -> %r" % (source, got))
    print("\n%d/%d passed" % (len(cases) - failures, len(cases)))
    return 1 if failures else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", nargs="?", help="text file to normalize; stdin if omitted")
    parser.add_argument("--selftest", action="store_true", help="run the built-in checks")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    if args.file:
        sys.stdout.write(normalize_file(args.file))
    else:
        sys.stdout.write(normalize(sys.stdin.read()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
