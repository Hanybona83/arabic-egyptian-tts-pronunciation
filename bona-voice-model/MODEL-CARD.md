---
language: [arz, ar]
license: apache-2.0
base_model: AliAbdallah/egyptian-arabic-tts-chatterbox
tags: [tts, egyptian-arabic, finance, bona-voice]
---

# Bona Voice — Egyptian Finance TTS

Egyptian Arabic (عامية مصرية) text-to-speech for financial/accounting
course narration. Generic fixed Egyptian voice; not a clone of any person.

- Base: Chatterbox Multilingual (Resemble AI, MIT) with the Egyptian
  checkpoint `AliAbdallah/egyptian-arabic-tts-chatterbox` (Apache-2.0).
- Owned layer: 268-term Egyptian finance + colloquial pronunciation lexicon (v2),
  spoken acronym/number normalization (36 acronyms, Egyptian number words), 1,329 generated Egyptian finance sentences (v2 layer).
- Pronunciation targets: ج = g, ق = ء, «جنيه» Egyptian, spoken numbers
  and acronyms (EBITDA, WACC, CET1, EGX 30, IFRS 18).
- Commercial use: permitted under MIT/Apache-2.0 with attribution and
  license notices retained. Outputs carry the base model's inaudible
  PerTh watermark.
- Limitations: requires GPU for practical inference; dialect quality is
  gated by the 40-sentence acceptance test in `tests/acceptance.md`;
  not for impersonating any real person.
