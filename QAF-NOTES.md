# Qaf (ق) behaviour notes - Chatterbox Multilingual, Arabic, CPU

Measured 2026-12-18 on Colab CPU (torch 2.6.0, chatterbox-tts 0.1.7, 2 vCPU).
Voice: Dr Hany clone, reference 28.74 s. Generation params: exaggeration 0.5, cfg_weight 0.5, temperature 0.8.
Gate: faster-whisper `small`, Arabic, transcript compared word-by-word after stripping diacritics.

## Results

### Test 1 - the four acceptance words as an isolated list
Text: `قَنَاة. صَفْقَة. إِغْلَاق. وَيِتْكِتِب.`
4.56 s audio, 183 s generation.
ASR: `كامير، صفقة، أدمر، ويد كتب`
- قَنَاة  FAIL  (heard "كامير")
- صَفْقَة PASS
- إِغْلَاق FAIL (heard "أدمر")
- وَيِتْكِتِب FAIL (heard "ويد كتب")

### Test 2 - same words inside a natural sentence, fully vocalised
Text: `الْقَنَاة بَتَقْفَل الصَّفْقَة، وَبَعْد الْإِغْلَاق وَيِتْكِتِب التَّقْرِير.`
5.12 s audio, 165 s generation.
ASR: `او انهتوا متكفر الصفقة وبعد الهلاء ويتكتبوا التقرير`
- الْقَنَاة  FAIL -> "انهتوا"  (same failure mode as the original "قنوات" -> "أنوات")
- الصَّفْقَة PASS
- الْإِغْلَاق FAIL -> "هلاء"
- وَيِتْكِتِب PASS

### Test 3 - alternate spellings (ه instead of ة, no hamza on ال)
Text: `الْقَنَه بَتَقْفَل الصَّفْقَه، وَبَعْد الْاِغْلَاق وَيِتْكِتِب التَّقْرِير.`
5.96 s audio, 179 s generation.
ASR: `القنة هو بتقفى للصفقه وبعد إرلاق ويتكتب التقريب`
- الْقَنَه  PARTIAL - heard "القنة": the qaf IS there
- الصَّفْقَه PARTIAL - heard "للصفقه": qaf present, spelling shifted
- الْاِغْلَاق FAIL -> "إرلاق"
- وَيِتْكِتِب PASS

## Pattern
1. Qaf **sukun inside a word** (صَفْقَة) is stable - passed in every test.
2. Qaf **at the start of a word after the definite article** (الْقَنَاة, الْإِغْلَاق) collapses to a glottal stop or is dropped. This is the reported production bug.
3. Full diacritisation alone does not fix it.
4. Writing the final taa marbuta as ه (قَنَه, صَفْقَه) produced a recognised qaf in the ASR - the strongest lead, but not yet isolated from other factors.

## Hypotheses to test next (cheap, no training)
- Drop `ال` before any qaf-initial word and start the clause with the word.
- Prefer ه over ة on qaf-final nouns.
- Keep qaf words out of clause-initial position when `ال` is required.
- Re-test each variant 3 times with different seeds to separate signal from sampling noise.

## Known environment traps
- `chatterbox-tts` pulls torch 2.6 and breaks a preinstalled torchvision (`@torch.library.register_fake("torchvision::nms")` ImportError). Fix: `pip uninstall -y torchvision`.
- `faster-whisper` + old PyAV raises `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. Fix: pass a numpy array instead of a file path, or upgrade `av`.
- CPU throughput: ~34x realtime (5.36 s of audio in 184 s). 56 lectures on CPU is not viable.
