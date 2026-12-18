# Handoff: OpenVoice V2 tone-color conversion (Orus -> Dr Hany voice)

## Goal
Source speech (Orus TTS output, clean Egyptian pronunciation) -> convert timbre to Dr Hany using his 29 s reference.
Text/pronunciation comes from the source TTS; only speaker timbre changes.

## License (verified 2026-12-18)
- GitHub `myshell-ai/OpenVoice` -> license: MIT (API reports MIT; LICENSE file "Copyright 2024 MyShell.ai", full MIT text).
- README: "3. Free Commercial Use. Starting from April 2024, both V2 and V1 are released under MIT License. Free for commercial use." and "OpenVoice V1 and V2 are MIT Licensed. Free for both commercial and research use."
- Hugging Face `myshell-ai/OpenVoiceV2` -> tag `license:mit`.
=> Commercially usable. Keep attribution (MIT notice) in the repo/docs.

## Install
```
pip install -q git+https://github.com/myshell-ai/OpenVoice.git
```
No PyPI package. Requirements pulled: torch, torchaudio, librosa, faster-whisper, wavmark, pydub, eng-to-ipa, inflect, unidecode, tensorboard, etc.
Tested here with torch 2.6.0 CPU + Python 3.13 (Colab).

## Checkpoints
```
from huggingface_hub import snapshot_download
ck = snapshot_download("myshell-ai/OpenVoiceV2", allow_patterns=["converter/*"])
```
Only `converter/` is needed for tone-color conversion (config.json + checkpoint.pth). `base_speakers/` is for MeloTTS base TTS, not needed here.

## Audio prep (important)
ToneColorConverter runs at 22050 Hz. Convert BOTH files first:
```
ffmpeg -y -i src.wav  -ac 1 -ar 22050 src22.wav
ffmpeg -y -i ref.wav  -ac 1 -ar 22050 ref22.wav
```
The speaker-embedding extractor (se_extractor) resamples to 16 kHz internally and uses faster-whisper for VAD, so it needs clean single-speaker audio. Reference here is 28.7 s; the Orus clip is 9.24 s.

## Conversion
```
import torch
from openvoice import se_extractor
from openvoice.api import ToneColorConverter

c = ToneColorConverter(f"{ck}/converter/config.json", device="cpu")
c.load_ckpt(f"{ck}/converter/checkpoint.pth")

tgt_se, _ = se_extractor.get_se("ref22.wav", c, vad=True)   # Dr Hany timbre
src_se, _ = se_extractor.get_se("src22.wav", c, vad=True)   # Orus timbre

c.convert(
    audio_src_path="src22.wav",
    src_se=src_se,
    tgt_se=tgt_se,
    output_path="converted.wav",
    # tau=0.3,          # default; lower = closer to source, higher = closer to target timbre
    # message="@MyShell" # watermark text baked into the output; pass "" to skip
)
```
Notes:
- `tau` default 0.3. If the result sounds too much like Orus, raise toward 0.5-0.7; if it sounds unstable/robotic, lower toward 0.1-0.2.
- `message` writes a wavmark watermark. Default embeds "@MyShell". For course output you likely want `message=""` (no watermark) - verify the signature accepts it in the installed version (`inspect.signature(ToneColorConverter.convert)`).
- V2 also accepts `watermark` in some builds; check the signature rather than guessing.

## Pitfalls hit in this session (Colab CPU)
1. `faster-whisper` fails with `TypeError: open() got an unexpected keyword argument 'metadata_errors'` (PyAV too old for the installed faster-whisper). Fix: pass a numpy float32 array instead of a file path, or `pip install -U av`.
2. Installing `chatterbox-tts` downgrades torch to 2.6 and breaks the preinstalled torchvision (`@torch.library.register_fake("torchvision::nms")` ImportError). Fix: `pip uninstall -y torchvision` if anything imports transformers/torchvision.
3. Colab free CPU runtimes were recycled every ~10 minutes ("Allocating runtime"), wiping /content. That is why nothing completed there - not a code problem.
4. Colab free GPU quota on this account is exhausted: "Cannot connect to GPU backend ... usage limits".

## Assets
- Source (Orus): `orus.wav` (9.24 s, 24 kHz mono)
- Reference (Dr Hany): `Bona-Reference-29s-d2fab1f1.wav` (28.74 s, 48 kHz mono)
- Script: `tc.py` (same flow as above, prints timings and base64 of the result)
