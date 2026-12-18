# Arabic (Egyptian) TTS pronunciation layer

A small, dependency-free text layer that makes Arabic TTS engines pronounce **Egyptian
Arabic financial and business narration** correctly. It ships an 81-term vocalized
lexicon, an acronym map and an Egyptian number-to-words front end.

Everything in the text layer is text in, text out: no audio, no reference
recordings, no voice models. Point your engine's text input at this and nothing
else changes.

The repository also documents the **voice stage** that sits after the text layer:
Orus for the reading, OpenVoice V2 for the timbre. That stage is documented, not
shipped - no audio files and no model weights live here.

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
| \`VOICE-BRIEF.md\` | delivery style, text engineering rules and the acceptance gate for the voice stage |
| \`HANDOFF-openvoice.md\` | OpenVoice V2 setup, checkpoints, tau, watermark and CPU pitfalls |
| \`QAF-NOTES.md\` | measured qaf behaviour: three ASR-checked tests and the variants still to test |
| \`tc.py\` | runnable tone-colour conversion script (source speech + reference -> converted wav) |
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

## Voice: the adopted pipeline

Two stages, each doing one job. Text and pronunciation come from the first stage,
timbre from the second. Nothing is fine-tuned and no voice model is trained.

| stage | what it does | engine | licence |
|---|---|---|---|
| 1. speak | turns the normalized text into clean Egyptian speech | Orus TTS | see its own terms |
| 2. timbre | swaps the speaker identity to the target voice | OpenVoice V2 tone-colour converter | MIT |

Stage 2 uses a 29 s reference recording of the target speaker and a `tau` of
**0.6**: high enough to carry the timbre, low enough to keep the articulation that
stage 1 produced. Lower `tau` keeps more of the source voice; higher pushes toward
the reference and can go unstable.

```python
from openvoice import se_extractor
from openvoice.api import ToneColorConverter

c = ToneColorConverter(f"{ck}/converter/config.json", device="cpu")
c.load_ckpt(f"{ck}/converter/checkpoint.pth")

tgt_se, _ = se_extractor.get_se("ref22.wav", c, vad=True)    # target speaker
src_se, _ = se_extractor.get_se("orus22.wav", c, vad=True)   # source speech

c.convert(audio_src_path="orus22.wav", src_se=src_se, tgt_se=tgt_se,
          output_path="converted.wav", tau=0.6, message="")
```

Both files must be converted to **22 050 Hz mono** first: the converter runs at
22.05 kHz and the speaker-embedding extractor resamples to 16 kHz internally.
`message=""` drops the wavmark watermark the default build embeds; check the
installed signature before relying on it. `HANDOFF-openvoice.md` has the full
setup, the checkpoint download and the pitfalls hit on a CPU-only runtime.

OpenVoice V2 is MIT licensed, so the converted output is usable commercially. Keep
the MIT notice with the code.

## Measured results

Recorded 2026-12-18 on a Colab CPU runtime (torch 2.6.0, 2 vCPU), 28.74 s reference
recording.

**Throughput.** The Orus stage runs at roughly **3x faster than real time** on a GPU
runtime. The earlier Chatterbox CPU path measured about **34x slower** than real
time (5.36 s of audio in 184 s) and was dropped for exactly that reason. A 17-lecture
course works out at roughly **$0.38** of GPU compute for the whole course.

**Qaf.** The qaf is the hard case: Egyptian colloquial turns the qaf into a glottal
stop, formal terms keep it. Three tests, each checked by ASR against the intended
sentence:

| position | example | result |
|---|---|---|
| qaf with sukun inside a word | `صَفْقَة` | passes consistently |
| qaf after the definite article | `الْقَنَاة`, `الْإِغْلَاق` | collapses to a glottal stop or drops |
| taa marbuta written as ha | `قَنَه` | qaf recovered in the ASR - strongest lead, not yet isolated |

Full method, transcripts and the variants still to test are in `QAF-NOTES.md`. The
short version: diacritizing the term is what fixes the qaf; diacritizing the whole
sentence damages the dialect.

**Acceptance.** Every sentence is synthesized, transcribed back and compared word by
word before it is used; a sentence that fails is regenerated with a new seed up to
five times. See `VOICE-BRIEF.md`.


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
