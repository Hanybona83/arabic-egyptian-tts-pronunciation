# Voice brief - delivery style and text engineering

Requirements recorded from Dr Hany, 2026-12-18.

## Delivery
- Confident, calm, persuasive; warm professional tone suitable for a training course.
- Medium pace. Short natural pauses (~1 s) at commas and full stops.
- Light emphasis on key words - no monotone, no robotic reading.

## Text engineering before generation
1. Precise punctuation, used to control breathing pauses.
2. Full diacritisation on every word that can be read more than one way
   (قَلْب، قَنَاة، قَرَار، مَنْطِق، تَوَقُّع). This is the first line of defence for the qaf.
3. Split long sentences into short direct ones.
4. Performance directives.

## Directives must become real execution, never text
The TTS reads brackets out loud. Every directive has to be implemented:
- `[short pause]` -> insert 300 ms of silence in the rendered audio.
- `[emphatic]` -> raise `exaggeration` for that segment only.
- `[breath]` -> 150 ms pause plus a small gain dip.
No bracket may ever reach the text passed to the model.

## Acceptance gate
Every sentence passes an automatic back-check before it is used:
1. Synthesise the sentence.
2. Transcribe it with ASR (faster-whisper, Arabic).
3. Compare with the intended sentence word by word (Levenshtein on normalised words).
4. Reject a sentence if a word is missing, changed, or a qaf turned into a hamza.
5. Regenerate with a different seed, up to 5 attempts. Record permanent failures in `failures.txt`.

A course is "clean" only when the gate passes; it is never a promise.
