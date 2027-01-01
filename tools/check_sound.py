"""Renders 60 seconds of each music style and reports loudness, so clipping or silence shows up."""
import base64, pathlib, sys
import numpy as np
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    for style in pg.evaluate("Object.keys(yoga.STYLES)"):
        d = pg.evaluate("""async s=>{const c=new OfflineAudioContext(2,24000*60,24000),g=c.createGain();g.gain.value=.5;g.connect(c.destination);yoga.compose(c,g,s).fill(60);
          const b=await c.startRendering(),o=new Uint8Array(b.getChannelData(0).buffer);let t='';for(let i=0;i<o.length;i+=32768)t+=String.fromCharCode(...o.subarray(i,i+32768));return btoa(t)}""", style)
        a = np.frombuffer(base64.b64decode(d), dtype="<f4")
        sec = [float(np.sqrt(np.mean(a[i*24000:(i+1)*24000]**2))) for i in range(60)]
        f = np.abs(np.fft.rfft(a[24000*10:24000*50])); fr = np.fft.rfftfreq(24000*40, 1/24000)
        print(f"{style}: peak {np.abs(a).max():.2f}, loudness {20*np.log10(np.mean(sec[6:])+1e-9):.0f} dB, quietest/loudest second after fade-in {min(sec[8:]):.3f}/{max(sec[8:]):.3f}, biggest jump {np.abs(np.diff(a)).max():.3f}, centre {np.sum(f*fr)/np.sum(f):.0f} Hz")
        np.save(f"/tmp/{style}.npy", a)
    b.close()
