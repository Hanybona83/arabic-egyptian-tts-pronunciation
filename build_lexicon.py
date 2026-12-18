# -*- coding: utf-8 -*-
"""يبني معجم القاف من نصوص الكورس.

الفكرة اللي اتعلمناها بالتجربة (١٨ ديسمبر ٢٠٢٦):
  * التشكيل الكامل للنص بيبوّظ العامية المصرية — ممنوع.
  * تشكيل المصطلحات بس (المعجم) بيحسّن نطق القاف في الكلمات المفردة.
  * الكلمة المفردة السادة بتنطق صح، لكن جوّه جملة طويلة ممكن تتقلب همزة — يعني
    المشكلة سياق مش حرف. المعجم مش بديل عن مراجعة سمعية.
  * الأفعال اليومية (بقت/يبقى/قال/قادر) تتساب على الهمزة — القاعدة للأسماء
    والمصطلحات بس (قرار/قيمة/صفقة/قناة/علاقة/نقطة).

الاستخدام:
    python build_lexicon.py narration/ -o qaf_lexicon.json
"""
import argparse, glob, json, re, collections

WORD = re.compile(r"[\u0621-\u064A]+")
FINAL_CASE = "\u064B\u064C\u064F\u0650"

# أفعال وكلمات يومية تتساب زي ما هي (قاف ← همزة في العامية)
VERBS = set("""يبقى بيبقى بقت بتبقى بيبقوا فبيبقى بيقول تقول تبقى بتقولك بتتقاس تقولهم
بتقيسك بتقدر تقدر يقدر أقدر قادر هيبقى هتبقى قال هيقول بتقول بتقرا قراها قراية تقولك
بيقولك يقولك بيقولوا يقفلها تتقفل بتقفل اتقفلت هتقفل بيقفل بتقدم بيقدمها بتتقال تتقاس
بتتقرأ بتقرأ بيقرر بتقرر تقرر قررتوا بيقارن بتقارن بيتقارن بتتقرا بيتقري بيتقروا بتقراه
بتقراها وبيتقرا وبتتقاس وبيتقاس بيقابله بيفرق هيفرق بتفرق بتفقد بيفقد فتفقدها بيثق بيوقف
هيوقفك بيتوقف ووقف توقف نوقف وقف تقف تقفز بتقتل بتقلل تقلل قلل يقلل بتقل هتقل بيقل
بيقلله بينقص بتقنع تقنع بتقنعك هتقيسه فمتقيسهوش هيقيس تقيس وقيس بيتفوقوا بيتناقش واتناقش
يتنقل بينتقل نقل هيخلق بيخلق اقطع بيوقع وافق اتفق بيوثق بيتوثق تعاقد نتقلد أقولها اتراقب
يتقاس بيتقاس بيقفل وبتقفل هتقدر هتقلل هيوقف هيقفل بيقفلها تقفل تقفلها بقى قدر قلت أقول
يقول""".split())

# استثناءات يدوية: الأداة بتغلط فيها
MANUAL = {
    "قنوات": "قَنَوَات", "وقنوات": "وَقَنَوَات", "قناة": "قَنَاة", "والقناة": "وَالْقَنَاة",
    "العلاقة": "الْعَلَاقَة", "لفوق": "لِفَوْق", "عقد": "عَقْد", "قوي": "قَوِيّ",
    "ووقت": "وَوَقْت", "بأرقام": "بِأَرْقَام", "بقيمة": "بِقِيمَة", "أقل": "أَقَلّ",
}

def strip_final(v):
    return v[:-1] if len(v) > 2 and v[-1] in FINAL_CASE else v

def build(files, tashkeel_fn):
    cnt = collections.Counter()
    for f in files:
        for w in WORD.findall(open(f, encoding="utf-8").read()):
            if "ق" in w:
                cnt[w] += 1
    lex = {}
    for w in cnt:
        if w in VERBS or len(w) < 2:
            continue
        if w in MANUAL:
            lex[w] = MANUAL[w]; continue
        try:
            v = strip_final(tashkeel_fn(w).strip())
        except Exception:
            v = w
        lex[w] = v if "ق" in v else w
    return lex, cnt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", help="مجلد أو ملفات نص")
    ap.add_argument("-o", "--out", default="qaf_lexicon.json")
    a = ap.parse_args()
    files = sorted(glob.glob(a.corpus + "/*.txt")) if not a.corpus.endswith(".txt") else [a.corpus]
    import sys; sys.path.insert(0, "tashkeel")
    from mishkal.tashkeel import TashkeelClass
    tk = TashkeelClass()
    lex, cnt = build(files, tk.tashkeel)
    json.dump(lex, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(lex)} entry from {len(files)} file(s)")

if __name__ == "__main__":
    main()
