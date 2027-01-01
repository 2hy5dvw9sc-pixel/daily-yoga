"""Checks the recorded clips, then plays a session with them in a browser."""
import functools, http.server, json, pathlib, subprocess, threading
import numpy as np
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
lines = json.loads((ROOT / "tools/voice-lines.json").read_text())
for v in ("emma", "heart"):
    rate, bad, secs, loud = [], [], 0, []
    for l in lines:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(ROOT / f"voice/{v}/{l['id']}.mp3"), "-f", "f32le", "-ac", "1", "-ar", "24000", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, dtype="<f4"); d = len(a) / 24000; secs += d; r = len(l["text"]) / d; rate.append(r)
        loud.append(np.sqrt(np.mean(a**2)))
        if d < .4 or not 5 < r < 22 or np.abs(a).max() < .1: bad.append((l["text"], round(d, 1), round(r, 1)))
    print(f"{v}: {len(lines)} clips, {secs/60:.0f} min, {np.median(rate):.1f} characters a second, loudness spread {min(loud):.3f}-{max(loud):.3f}, odd ones: {bad[:12]}")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=user-gesture-required"]); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); got = []
    pg.on("response", lambda r: got.append((r.status, r.url.split("/")[-1])) if "/voice/" in r.url else None)
    pg.add_init_script("""window.spoke=[];const s=window.speechSynthesis;if(s)s.speak=u=>spoke.push(u.text);const st=AudioBufferSourceNode.prototype.start;window.played=[];AudioBufferSourceNode.prototype.start=function(t){if(!this.loop)played.push([+t.toFixed(1),+this.buffer.duration.toFixed(1)]);return st.apply(this,arguments)}""")
    pg.goto(f"http://localhost:{srv.server_port}/", wait_until="domcontentloaded"); pg.wait_for_timeout(600)
    pg.click("#vopen"); pg.wait_for_timeout(200)
    print("voices:", pg.evaluate("[...document.querySelectorAll('#vlist button')].map(x=>x.innerText.replace(/\\n/g,' ')+(x.ariaPressed==='true'?' *':'')).join(', ')"))
    pg.screenshot(path="/tmp/set.png"); pg.click("#mstyle [data-k=ocean]"); pg.click("#vlist button"); pg.wait_for_timeout(1500); pg.click("#vdone")
    pg.evaluate("played.length=0"); pg.click("#start"); pg.wait_for_timeout(28000); pg.screenshot(path="/tmp/play.png")
    print("session clips [start, length]:", pg.evaluate("played")); print("fell back to device voice:", pg.evaluate("spoke"), "| failed files:", [g for g in got if g[0] >= 400])
    pg.click("#pause"); print("music:", pg.evaluate("document.querySelector('#play .mu').textContent")); pg.click("#play .mu"); pg.click("#close")
    print("errors:", errs or "none"); b.close()
