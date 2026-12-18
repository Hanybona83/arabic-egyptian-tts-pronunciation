import os, base64, subprocess, time, traceback
os.makedirs("/content/out", exist_ok=True)
def log(*a): print(" ".join(str(x) for x in a), flush=True)
try:
    from huggingface_hub import snapshot_download
    ck = snapshot_download("myshell-ai/OpenVoiceV2", allow_patterns=["converter/*"])
    log("ckpt", ck)
    for src, dst in [("/content/orus.wav","/content/orus22.wav"), ("/content/bona_ref.wav","/content/ref22.wav")]:
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-ac","1","-ar","22050",dst], check=True)
    log("audio ready")
    import torch
    from openvoice import se_extractor
    from openvoice.api import ToneColorConverter
    t0=time.time()
    c = ToneColorConverter(f"{ck}/converter/config.json", device="cpu")
    c.load_ckpt(f"{ck}/converter/checkpoint.pth")
    log("model loaded", round(time.time()-t0,1))
    t1=time.time()
    tgt_se, _ = se_extractor.get_se("/content/ref22.wav", c, vad=True)
    src_se, _ = se_extractor.get_se("/content/orus22.wav", c, vad=True)
    log("se extracted", round(time.time()-t1,1))
    t2=time.time()
    c.convert(audio_src_path="/content/orus22.wav", src_se=src_se, tgt_se=tgt_se,
              output_path="/content/out/converted.wav")
    log("CONVERTED in", round(time.time()-t2,1), "s")
    import torchaudio as ta
    w, sr = ta.load("/content/out/converted.wav")
    log("out dur", round(w.shape[-1]/sr,2), "sr", sr)
    b = base64.b64encode(open("/content/out/converted.wav","rb").read()).decode()
    print(f"===B64 converted.wav {len(b)}===", flush=True)
    for i in range(0,len(b),4000): print(b[i:i+4000], flush=True)
    print("===ENDB64 converted.wav===", flush=True)
except Exception as e:
    log("ERROR", repr(e)); log(traceback.format_exc())
