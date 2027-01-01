"""Removes the stray hiss (like an extra "s") the voice model sometimes adds after the last word.

clean() is used when recording. Run this file to fix clips that already exist.
"""
import json, pathlib, re, subprocess
import numpy as np
SR, HOP, WIN = 24000, 240, 480

def _ending(text):
    w = re.sub(r"[^a-z0-9]", "", text.lower().split()[-1])
    if w.isdigit(): w = "hundred" if w == "100" else "x"
    if re.search(r"(s|x|z|ce|se|ze|ge|sh|ch|f|fe|ve|gh|th|the)$", w): return None       # a real hiss belongs here
    if re.search(r"(t|te|k|ke|p|pe)$", w): return 0.13, 0.06                             # a short puff is natural
    if re.search(r"(d|de)$", w): return 0.04, 0.03
    return 0.03, 0.0

def clean(a, text):
    a = np.array(a, dtype=np.float32); n = (len(a) - WIN) // HOP
    fr = np.fft.rfftfreq(WIN, 1 / SR); lev, his = np.zeros(n), np.zeros(n)
    for i in range(n):
        x = a[i * HOP:i * HOP + WIN]; f = np.abs(np.fft.rfft(x * np.hanning(WIN))) ** 2
        lev[i] = np.sqrt(np.mean(x ** 2)); his[i] = f[fr > 3500].sum() / (f.sum() + 1e-12)
    end = int(np.where(lev > 0.004)[0][-1]) + 1; cut = None; rule = _ending(text)
    if rule:
        i, hiss = end - 1, 0
        while i > 0 and end - i < 45 and (his[i] > 0.4 or lev[i] < 0.006):
            hiss += his[i] > 0.4 and lev[i] > 0.003; i -= 1
        if hiss * HOP / SR >= rule[0] and end - i < 45: cut = (i + 1) * HOP + int(rule[1] * SR)
    stop = min(len(a), cut if cut else end * HOP + int(0.06 * SR)); a = a[:stop]
    m = min(len(a), int((0.03 if cut else 0.01) * SR)); a[-m:] *= np.linspace(1, 0, m)
    return np.concatenate([a, np.zeros(int(0.08 * SR), dtype=np.float32)]), bool(cut)

def read(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, dtype="<f4")
def write(path, a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "56k", str(path)], input=a.astype("<f4").tobytes(), check=True)

if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    for v in ("heart", "emma"):
        fixed = []
        for l in json.loads((root / "tools/voice-lines.json").read_text()):
            p = root / "voice" / v / (l["id"] + ".mp3"); a = read(p); b, cut = clean(a, l["text"])
            if cut or len(a) - len(b) > SR * 0.15: write(p, b)
            if cut: fixed.append((l["text"], round((len(a) - len(b)) / SR + 0.08, 2)))
        print(v, "trimmed", len(fixed), "clips, most removed:", sorted(fixed, key=lambda x: -x[1])[:5])
