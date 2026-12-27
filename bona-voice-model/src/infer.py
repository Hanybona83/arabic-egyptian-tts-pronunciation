#!/usr/bin/env python3
"""Bona Voice inference: Arabic text -> pronunciation layer -> Egyptian TTS.
Requires GPU in practice (Colab T4). Run: python infer.py --text "..." --out out.wav
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from normalize_bona import normalize

def load_model(device="cuda", checkpoint=None):
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device=device)
    if checkpoint:  # our fine-tuned weights, else public Egyptian checkpoint
        from safetensors.torch import load_file
        model.t3.load_state_dict(load_file(checkpoint, device=device), strict=False)
    else:
        from huggingface_hub import hf_hub_download
        from safetensors.torch import load_file
        p = hf_hub_download("AliAbdallah/egyptian-arabic-tts-chatterbox", "model.safetensors")
        model.t3.load_state_dict(load_file(p, device=device), strict=False)
    model.t3.eval(); model.s3gen.eval(); model.ve.eval()
    return model

def speak(model, text, out_path, exaggeration=0.5, cfg_weight=0.5, temperature=0.8):
    import soundfile as sf
    spoken = normalize(text)
    wav = model.generate(spoken, language_id="ar", exaggeration=exaggeration,
                         cfg_weight=cfg_weight, temperature=temperature)
    sf.write(out_path, wav.squeeze().cpu().numpy(), model.sr)
    return spoken

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", default="bona-out.wav")
    ap.add_argument("--checkpoint", default=None, help="path to our fine-tuned safetensors")
    a = ap.parse_args()
    m = load_model(checkpoint=a.checkpoint)
    print("spoken form:", speak(m, a.text, a.out))
    print("written:", a.out)
