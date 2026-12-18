# The qaf rule: what the tests actually showed

A qaf layer built from a word list is not enough on its own. Measured with
Chatterbox-Egyptian (MIT), 18 Dec 2026, on real course narration.

1. **A word alone is read correctly.** "قنوات البيع" as a standalone clip comes
   out with a proper qaf.
2. **The same word inside a long sentence drifts.** In a 33-word paragraph the
   same word came out as a glottal stop. The failure is context, not the letter.
3. **Diacritics help but do not guarantee it.** Adding tashkeel to the word
   reduced the drift but did not remove it.
4. **Joined prefixes make it worse.** The paragraph had "وقنوات" (waw attached).
   Splitting the prefix is worth trying before anything else.
5. **Everyday verbs stay colloquial.** Verbs such as بقت / يبقى / قال / قادر keep
   the glottal stop on purpose. The qaf rule applies to nouns and terms only.

Practical conclusion: treat the lexicon as a first pass, then listen to the
rendered paragraph. If a term drifts, regenerate that paragraph (seeded runs are
not deterministic) or split the clause. Do not assume a diacritized word will
survive inside a sentence.

## Files

- `qaf_lexicon.json` — 369 entries: every noun/term token containing ق in the
  corpus, vocalized. Daily verbs excluded. Manual overrides for words the
  diacritizer gets wrong (e.g. وقنوات → وَقَنَوَات).
- `build_lexicon.py` — regenerates the lexicon from a narration corpus.

## Usage

```bash
python build_lexicon.py narration/ -o qaf_lexicon.json
```

Then apply it word by word to the narration text before synthesis, and review the
rendered audio for the terms that matter.
