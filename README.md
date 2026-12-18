# Arabic (Egyptian) TTS pronunciation layer

A small, dependency-free text layer that makes Arabic TTS engines pronounce **Egyptian
Arabic financial and business narration** correctly. It ships an 81-term vocalized
lexicon, an acronym map and an Egyptian number-to-words front end.

Everything here is text in, text out: no audio, no reference recordings, no voice
models. Point your engine's text input at this and nothing else changes.

## The problem

Arabic TTS engines handle Modern Standard Arabic reasonably and Egyptian Arabic
badly. In financial narration the failures cluster in three places: technical terms
come out with the wrong vowels, Latin acronyms are spelled out as letters or
skipped, and numbers are read digit by digit or in the wrong dialect. Listeners
notice the terms first, because that is where the meaning lives.

## What was tested

Chatterbox multilingual TTS with the Egyptian checkpoint, a cloned reference voice,
fixed seed and identical settings for every sample. The only variable was the text
layer. Five sentences covering the hardest terms, numbers and acronyms were rendered
before and after each change and compared by ear, with ASR transcripts as a
secondary check.

## Findings

### 1. Diacritics help on terminology only. Full diacritization hurts.

Restricting vocalization to a curated term lexicon is what improved accuracy. Running
automatic full-text diacritization (Mishkal) over the same narration made colloquial
Egyptian worse, not better: \`بقت\` came back as \`بِقَتّ\`, and \`العلاقة\` with a doubled
shadda (\`الْعَلَاَّقَة\`). Colloquial words are exactly the ones the diacritizer has no
model for, so it guesses, and the guess is what the engine pronounces.

The lesson: use a hand-checked lexicon for the terms that carry the meaning, and
leave the rest of the sentence unvocalized.

### 2. Writing \`گ\` for the Egyptian *g* confuses Chatterbox.

Substituting \`گ\` for \`ج\` to force a hard *g* (\`جدول\` -> \`گدول\`) works with some
Egyptian models. With Chatterbox it backfires: the ASR transcript of the \`گ\`
renditions was clearly worse than the untouched text. The Egyptian checkpoint already
pronounces \`ج\` as *g* on its own. So the default here leaves \`ج\` exactly as written,
and no character substitution is applied at all.

### 3. Numbers and Latin acronyms must be written phonetically.

Digits are read one by one, and \`EBITDA\` / \`NPV\` / \`IRR\` / \`KPI\` either get spelled
out as letters or dropped. Both must reach the engine as words:
\`118\` -> \`مية وتمنتاشر\`, \`9.5%\` -> \`تسعة فاصلة خمسة في المية\`, \`EBITDA\` -> \`إيبيتدا\`.

## Before / after

| input | normalized |
|---|---|
| صافي القيمة الحالية للتدفقات النقدية 118 مليون جنيه بمعدل خصم 9.5%. | صَافِي القِيمَةِ الحَالِيَّة للتَّدَفُّقَاتِ النَّقْدِيَّة مية وتمنتاشر مليون جنيه بمعدل خصم تسعة فاصلة خمسة في المية. |
| هامش الربح في قائمة الدخل أهم من حجم المبيعات. | هَامِشِ الرِّبْح في قَائِمَةِ الدَّخْل أهم من حجم المَبِيعَات. |
| الميزانية العمومية بتوضح حقوق الملكية ومجمع الإهلاك. | المِيزَانِيَّةِ العُمُومِيَّة بتوضح حُقُوقِ المِلْكِيَّة ومُجَمَّعِ الإِهْلَاك. |
| EBITDA و KPI من أهم مؤشرات الأداء. | إيبيتدا و كي بي آي من أهم مُؤَشِّرَاتِ الأَدَاء. |
| التضخم بيأثر على الميزان التجاري والسياسة النقدية. | التَّضَخُّم بيأثر على المِيزَانِ التِّجَارِي والسِّيَاسَةِ النَّقْدِيَّة. |

## Usage

\`\`\`bash
python3 normalize_ar_eg.py narration.txt > narration.normalized.txt
python3 normalize_ar_eg.py --selftest # 11 built-in checks
\`\`\`

As a library:

\`\`\`python
from normalize_ar_eg import normalize

spoken = normalize("صافي القيمة الحالية 118 مليون جنيه بمعدل خصم 9.5%.")
# صَافِي القِيمَةِ الحَالِيَّة مية وتمنتاشر مليون جنيه بمعدل خصم تسعة فاصلة خمسة في المية.
\`\`\`

Python 3.8+, standard library only. The lexicon is loaded from
\`lexicon_ar_eg_finance.csv\` next to the script, so you can extend it without
touching code.

## Files

| file | what it is |
|---|---|
| \`lexicon_ar_eg_finance.csv\` | 55 financial, accounting, economics and business terms: written form, fully vocalized form, Latin pronunciation, English equivalent, category |
| \`normalize_ar_eg.py\` | acronyms, Egyptian numbers, and lexicon application (terms only) |
| \`README.md\` | this file |
| \`LICENSE\` | MIT |

## Notes and limits

- The vocalized forms are fixed strings tuned for narration context. Many carry a
 genitive ending (\`قَائِمَةِ الدَّخْل\`) because they usually follow a preposition;
 adjust the CSV if your sentences need a different case.
- Only the listed terms are vocalized. A word outside the lexicon passes through
 untouched, which is deliberate: that is the finding above.
- The lexicon covers accounting, audit, finance, economics and business-development
 vocabulary. It is not a general-purpose dictionary.
- Numbers are rendered in Egyptian colloquial forms. For MSA output, replace the
 number tables in \`normalize_ar_eg.py\`.
- Verified against Chatterbox with an Egyptian checkpoint. Other engines benefit
 from the term lexicon and number front end, but the \`ج\` behaviour in finding 2 is
 engine-specific; test before assuming it.

## License

MIT. See \`LICENSE\`.

## The qaf rule

Egyptian colloquial turns ق into a glottal stop (بقى, قال, قادر). Formal
accounting and business terms keep their qaf (القيد, القرار, القيمة, قائمة الدخل).
A TTS engine trained on Egyptian flattens both to the glottal stop unless the term
is fully vocalized, so every qaf-initial term in the lexicon carries its vowels.
Colloquial words are deliberately left unvocalized: diacritizing them makes the
engine read them as MSA and damages the dialect.

Rule of thumb: vocalize the term, never the sentence.
