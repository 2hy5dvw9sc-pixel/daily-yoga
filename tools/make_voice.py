"""Records every sentence with Kokoro, a free AI voice model (Apache 2.0). Run by GitHub Actions (.github/workflows/voice.yml)."""
import json, pathlib, subprocess, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline
ROOT = pathlib.Path(__file__).resolve().parent.parent
VOICES = {"emma": ("b", "bf_emma"), "heart": ("a", "af_heart")}
lines = json.loads((ROOT / "tools/voice-lines.json").read_text())
for name, (lang, voice) in VOICES.items():
    out = ROOT / "voice" / name; out.mkdir(parents=True, exist_ok=True)
    want = {l["id"] for l in lines}
    for f in out.glob("*.mp3"):
        if f.stem not in want: f.unlink()
    pipe = None
    for l in lines:
        mp3 = out / (l["id"] + ".mp3")
        if mp3.exists(): continue
        pipe = pipe or KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
        a = np.concatenate([np.asarray(x[2]) for x in pipe(l["text"], voice=voice, speed=0.88)])
        loud = np.where(np.abs(a) > 0.01)[0]
        if not len(loud): sys.exit("silent clip: " + l["text"])
        a = a[max(0, loud[0] - 1200): loud[-1] + 3600]          # trim, keeping a short breath either side
        n = 240; a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
        rms = np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)); a = a * (0.11 / rms); a = a / max(1, np.abs(a).max() / 0.95)
        sf.write("/tmp/x.wav", a, 24000)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/x.wav", "-ac", "1", "-b:a", "48k", str(mp3)], check=True)
    (out / "index.json").write_text(json.dumps(sorted(want)) + "\n")
    print(name, len(list(out.glob("*.mp3"))), "clips")
