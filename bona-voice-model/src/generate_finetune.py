#!/usr/bin/env python3
"""Regenerate fine-tune sentences through the Bona Voice v2 text layer.

Base: the original 927 generated sentences, re-normalized with v2 rules
(R1-R7, 268-term lexicon, 36 acronyms). Expansion: lexicon examples and
template sentences for the 68 v2 terms, acronym sentences for all 36
acronyms, and number-heavy finance sentences. Everything is generated
from our own lexicon/templates; figures are fictional training numbers.
Deterministic: same inputs -> same output file. Stdlib only.
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from normalize_bona import normalize, ACRONYMS

rows, seen = [], set()

def add(text, source, term_id=""):
    text = normalize(text).strip()
    if text in seen or not (10 <= len(text) <= 220):
        return False
    assert not re.search(r"\d|[A-Za-z]|گ", text), text
    seen.add(text)
    rows.append({"id": f"BVFT-{len(rows)+1:04d}", "text": text,
                 "source": source, "term_id": term_id, "layer": "v2"})
    return True

# 1) original 927, re-normalized through v2
base = [json.loads(l) for l in
        open(ROOT / "data/finetune-sentences.jsonl", encoding="utf-8")]
# strip any previous v2 expansion so regeneration is idempotent
base = [r for r in base if r.get("layer") != "v2"
        or r["source"] in ("lexicon-example", "generated-template",
                           "generated-financial")]
base = base[:927]
for r in base:
    add(r["text"], r["source"], r.get("term_id", ""))
n_base = len(rows)

# 2) v2 lexicon: examples + templates for the 68 new terms
lex = list(csv.DictReader(open(ROOT / "data/lexicon-v2.csv",
                               encoding="utf-8-sig")))
new_terms = [r for r in lex if int(r["id"].split("-")[1]) > 200]
FIN_TEMPLATES = [
    "دلوقتي هنشوف {t} وتأثيرها على النتايج، لأنها ممكن تغيّر قرار الاستثمار كله.",
    "قبل ما تعتمد الرقم، راجع {t} مرة تانية، لأن أي غلطة فيها هتبان في القوايم.",
    "في الدرس ده هنشرح {t} بمثال عملي، وهنربطها بالسيولة والربحية مع بعض.",
]
NUM_TEMPLATES = [
    "{t} وصلت {n} مليون جنيه السنة دي، وده أعلى من السنة اللي فاتت.",
    "{t} اتحركت بنسبة {p}% في الربع الأخير، ولازم نفهم السبب قبل ما نحكم.",
]
COLLOQ_TEMPLATES = [
    "خلينا نستخدم كلمة {t} في كلامنا اليومي عشان الشرح يبقى قريب من الناس.",
    "لما تسمع {t} في المحاضرة، اعرف إننا بنتكلم بالمصري البسيط مش بالفصحى.",
]
nums = [12, 25, 40, 65, 80, 96, 120, 150, 210, 340]
pcts = [3, 5, 8, 9, 12, 15, 18, 22, 31, 40]
for i, r in enumerate(new_terms):
    add(r["example_sentence_ar"], "lexicon-example-v2", r["id"])
    spoken = r["egyptian_spoken"].strip()
    if r["category"] == "Egyptian Colloquial":
        for t in COLLOQ_TEMPLATES:
            add(t.format(t=spoken), "generated-template-v2", r["id"])
    else:
        for t in FIN_TEMPLATES:
            add(t.format(t=spoken), "generated-template-v2", r["id"])
        add(NUM_TEMPLATES[i % 2].format(t=spoken, n=nums[i % 10],
                                        p=pcts[i % 10]),
            "generated-financial-v2", r["id"])
n_lex = len(rows) - n_base

# 3) acronym sentences: all 36, raw Latin + digits in, spoken out
ACR_TEMPLATES = [
    "مؤشر {a} اتحسن ووصل {p}%، وده معناه إن الأداء بقى أقوى من قبل كده.",
    "لما نبص على {a} لازم نقارنه بالقطاع كله، مش برقم سنة واحدة بس.",
]
for i, acr in enumerate(sorted(ACRONYMS)):
    for t in ACR_TEMPLATES:
        add(t.format(a=acr, p=pcts[i % 10]), "generated-acronym-v2")
n_acr = len(rows) - n_base - n_lex

# 4) number-heavy finance sentences (percents, جنيه/قرش, multiples, years)
NUM_SENTENCES = [
    "الإيرادات {a} مليون جنيه، ونمت {p}% على أساس سنوي، والهامش بقى {q}%.",
    "صافي الربح {a} مليون جنيه، والتدفق التشغيلي {b} مليون جنيه بس.",
    "قيمة السهم العادلة {a} جنيه و{b} قرش، بصعود محتمل {p}%.",
    "الفايدة نزلت {a} نقطة أساس، يعني {p}%، وده هيقلل تكلفة الاقتراض.",
    "النسبة الجارية {a} مرة، وتغطية الفوايد {b} مرة، ودي علامة خطر.",
    "من سنة {y} والشركة بتوزع أرباح كل سنة من غير انقطاع.",
    "المخزون {a} يوم، والذمم المدينة {b} يوم، والذمم الداينة {c} يوم.",
    "الموازنة افترضت نمو {p}% وهامش {q}% ومصروفات {r}% من الإيرادات.",
]
for i in range(48):
    t = NUM_SENTENCES[i % len(NUM_SENTENCES)]
    add(t.format(a=20 + 7 * i % 180, b=15 + 5 * i % 90, c=30 + 3 * i % 60,
                 p=3 + i % 25, q=10 + i % 30, r=5 + i % 20,
                 y=2020 + i % 8), "generated-numbers-v2")
n_num = len(rows) - n_base - n_lex - n_acr

out = ROOT / "data/finetune-sentences.jsonl"
with open(out, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"base927={n_base} lexicon-v2={n_lex} acronyms={n_acr} "
      f"numbers={n_num} total={len(rows)}")
