#!/usr/bin/env python3
"""Bona Voice text layer v2 (2026-12-27).

Text in -> Egyptian-spoken text out, ready for an Egyptian TTS engine
(Chatterbox Egyptian checkpoint). Rules documented from listening tests:

R1  ج stays ج, never گ. The Egyptian checkpoint pronounces ج as g by
    itself; writing گ harms it. A generic Arabic engine saying j is an
    engine limitation that spelling cannot fix (verified 2026-12-27:
    user heard j/Gulf from the generic engine, and گ did not fix it).
R2  جنيه is vocalized جِنِيه to block the Gulf reading; ج itself is
    left for the Egyptian engine to say as g.
R3  ق is left as written: the Egyptian checkpoint says it as همزة
    (قفل، نقطة، قايمة). Respelling ق as ء was a generic-engine trick
    and is NOT used here. Lexical exception: قائمة -> قايمة (hamza->ya).
R4  Egyptian colloquial function words replace MSA ones
    (الآن->دلوقتي، لماذا->ليه، الذي/التي->اللي، ليس->مش ...).
R5  Latin acronyms reach the engine as spoken words.
R6  Digits reach the engine as Egyptian spoken numbers, including
    percents (في الميّة), decimals, multiples (مرة) and years.
R7  Vocalize/replace terms only, never the whole sentence.

Standard library only.
"""
import csv, re, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LEXICON = DATA / "lexicon-v2.csv"
if not LEXICON.exists():
    LEXICON = DATA / "lexicon-200.csv"

ACRONYMS = {
    "EBITDA": "الإبيتدا", "WACC": "الواك", "CET1": "السي إي تي وَن",
    "EGX 30": "إي جي إكس تلاتين", "EGX": "إي جي إكس",
    "IFRS 18": "آي إف آر إس تمنتاشر", "IFRS": "آي إف آر إس",
    "GAAP": "الجاب", "SQL": "الإس كيو إل", "Power BI": "الباور بي آي",
    "Excel": "الإكسل", "Compliance": "الكومبلاينس",
    "Guidance": "الجايدانس", "Roadshow": "الرودشو",
    "ROE": "العائد على حقوق الملكية", "ROA": "العائد على الأصول",
    "NIM": "هامش صافي الدخل من العائد", "NPL": "القروض المتعثرة",
    "LCR": "نسبة تغطية السيولة", "NSFR": "نسبة صافي التمويل المستقر",
    "EPS": "ربحية السهم", "IPO": "الطرح العام الأولي",
    "KYC": "اعرف عميلك", "AML": "مكافحة غسل الأموال",
    "ESG": "الحوكمة والبيئة والمجتمع", "KPI": "مؤشرات الأداء الرئيسية",
    "CFO": "المدير المالي", "CEO": "الرئيس التنفيذي",
    "IRR": "معدل العائد الداخلي", "NPV": "صافي القيمة الحالية",
    "DCF": "التدفقات النقدية المخصومة", "CAPEX": "النفقات الرأسمالية",
    "OPEX": "النفقات التشغيلية", "CAGR": "معدل النمو السنوي المركب",
    "YoY": "على أساس سنوي", "QoQ": "على أساس ربع سنوي",
}

# ---------- Egyptian number words (R6) ----------
_ONES = ["صفر", "واحد", "اتنين", "تلاتة", "أربعة", "خمسة", "ستة",
         "سبعة", "تمانية", "تسعة", "عشرة", "حداشر", "اتناشر",
         "تلتاشر", "أربعتاشر", "خمستاشر", "ستاشر", "سبعتاشر",
         "تمنتاشر", "تسعتاشر"]
_TENS = {20: "عشرين", 30: "تلاتين", 40: "أربعين", 50: "خمسين",
         60: "ستين", 70: "سبعين", 80: "تمانين", 90: "تسعين"}
_HUNDREDS = {100: "مية", 200: "ميتين", 300: "تلتمية", 400: "ربعمية",
             500: "خمسمية", 600: "ستمية", 700: "سبعمية",
             800: "تمنمية", 900: "تسعمية"}

def _under_1000(n: int) -> str:
    parts = []
    h, r = divmod(n, 100)
    if h:
        parts.append(_HUNDREDS[h * 100])
    if r:
        if r < 20:
            parts.append(_ONES[r])
        else:
            t, u = divmod(r, 10)
            parts.append(_TENS[t * 10] if not u
                         else f"{_ONES[u]} و{_TENS[t * 10]}")
    return " و".join(parts) if parts else "صفر"

def int_words(n: int) -> str:
    if n < 0:
        return "سالب " + int_words(-n)
    if 2000 <= n <= 2099:  # years: ألفين سبعة وعشرين
        return "ألفين" + ("" if n == 2000 else " " + _under_1000(n - 2000))
    if n < 1000:
        return _under_1000(n)
    parts = []
    for scale, one, two, few, many in (
            (10**9, "مليار", "مليارين", "مليارات", "مليار"),
            (10**6, "مليون", "مليونين", "ملايين", "مليون"),
            (10**3, "ألف", "ألفين", "آلاف", "ألف")):
        q, n = divmod(n, scale)
        if q:
            if q == 1:
                parts.append(one)
            elif q == 2:
                parts.append(two)
            elif q <= 10:
                parts.append(f"{_under_1000(q)} {few}")
            else:
                parts.append(f"{_under_1000(q)} {many}")
    if n:
        parts.append(_under_1000(n))
    return " و".join(parts)

def num_words(s: str) -> str:
    s = s.replace(",", "").replace("٬", "")
    if "." not in s and "٫" not in s:
        return int_words(int(s))
    whole, frac = re.split(r"[.٫]", s)
    w, f = int(whole), frac.rstrip("0")
    if not f:
        return int_words(w)
    if w == 0:  # 0.8 -> صفر فاصلة تمانية
        return "صفر فاصلة " + " ".join(_ONES[int(d)] for d in f)
    if f == "5":
        return int_words(w) + " ونص"
    if len(f) == 1:
        return f"{int_words(w)} و{_ONES[int(f)]} من عشرة"
    return f"{int_words(w)} و{int_words(int(f))} من مية"

_NUM = r"\d[\d,]*(?:\.\d+)?"

def _numbers(text: str) -> str:
    # scaled decimals first: 1.2 مليار -> مليار وميتين مليون
    def scaled(m):
        val, unit = m.group(1).replace(",", ""), m.group(2)
        if "." in val:
            whole, frac = val.split(".")
            if int(whole) >= 10:
                return f"{num_words(val)} {unit}"
            sub = {"مليار": "مليون", "مليون": "ألف"}.get(unit)
            if sub and len(frac) == 1 and frac != "0":
                head = int_words(int(whole)) + " " + unit if int(whole) > 1 \
                    else unit
                return f"{head} و{int_words(int(frac) * 100)} {sub}"
        return f"{num_words(val)} {unit}"
    text = re.sub(rf"({_NUM})\s*(مليار|مليون|تريليون|ألف)\b", scaled, text)
    text = re.sub(rf"({_NUM})\s*[%٪]", lambda m: num_words(m.group(1)) + " في الميّة", text)
    text = re.sub(rf"({_NUM})\s*x\b", lambda m: num_words(m.group(1)) + " مرة", text)
    text = re.sub(rf"-({_NUM})", lambda m: "سالب " + num_words(m.group(1)), text)
    text = re.sub(_NUM, lambda m: num_words(m.group(0)), text)
    return text

# ---------- lexicon ----------
def load_terms():
    terms = {}
    with open(LEXICON, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ar, spoken = row["term_ar"].strip(), row["egyptian_spoken"].strip()
            if ar and spoken and ar != spoken:
                terms[ar] = spoken
    return dict(sorted(terms.items(), key=lambda kv: -len(kv[0])))

TERMS = load_terms()
_AR = r"؀-ۿ"  # Arabic block, for word boundaries

def normalize(text: str) -> str:
    text = text.replace("گ", "ج")  # R1: never feed گ to the Egyptian engine
    text = re.sub(r"الـ\s*(?=[A-Za-z])", "", text)  # الـ Compliance -> الكومبلاينس
    for latin, spoken in sorted(ACRONYMS.items(), key=lambda kv: -len(kv[0])):
        text = re.sub(rf"(?<![A-Za-z]){re.escape(latin)}(?![A-Za-z])",
                      spoken, text)
    # detach و/ب/ف + ال so lexicon terms match (والضرائب -> و الضرايب)
    text = re.sub(rf"(?<![{_AR}])([وبف])ال(?=[{_AR}])", r"\1 ال", text)
    for ar, spoken in TERMS.items():
        text = re.sub(rf"(?<![{_AR}])(و)?{re.escape(ar)}(?![{_AR}])",
                      lambda m, sp=spoken: (m.group(1) or "") + sp, text)
    text = re.sub(rf"(?<![{_AR}])([وبف]) ال", r"\1ال", text)  # reattach prefixes
    text = _numbers(text)  # R6
    # R2 safety net if جنيه survived (e.g. attached suffixes)
    text = text.replace("جنيه", "جِنِيه").replace("جِنِيهِ", "جِنِيه")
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
        ("الإيرادات 1.2 مليار جنيه", "مليار وميتين مليون جِنِيه"),
        ("نمت 9%", "تسعة في الميّة"),
        ("الهامش 17.5%", "سبعتاشر ونص في الميّة"),
        ("النسبة 0.8", "صفر فاصلة تمانية"),
        ("أغلق عند 30,450 نقطة", "تلاتين ألف وربعمية وخمسين نقطة"),
        ("من 2027", "ألفين سبعة وعشرين"),
        ("مضاعف 9.1x", "تسعة وواحد من عشرة مرة"),
        ("الآن سوف نرى لماذا", "دلوقتي هنشوف ليه"),
        ("النتائج والضرائب", "النتايج والضرايب"),
        ("ROE وNPL", "العائد على حقوق"),
        ("گنيه", "جِنِيه"),  # R1 guard: گ input is repaired, never emitted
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
        print("\n".join(normalize(s) for s in SAMPLE))
    else:
        print(normalize(sys.stdin.read().strip()))
