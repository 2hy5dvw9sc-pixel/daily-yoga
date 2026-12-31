"""Checks the poses and app flow, then renders docs/poses.gif and docs/poses.png.

Needs Python with playwright and Pillow. Run: python3 tools/check.py
"""
import io
import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

REACH = """() => { const {P,X,solve}=yoga, bad=[];
for (const id in X) { let t=0; for (const [name,secs] of X[id].f) { t+=secs-.01; const v=solve(id,t);
  v.z.l.forEach((q,i)=>{const e=v.L[i][1],d=Math.hypot(q[0]-e[0],q[1]-e[1]); if(d>1.5) bad.push([id,name,'leg'+i+' short by',+d.toFixed(1)]); if(v.L[i][0][1]<2) bad.push([id,name,'knee under floor',+v.L[i][0][1].toFixed(1)])});
  v.z.a.forEach((q,i)=>{const e=v.A[i][1],d=Math.hypot(q[0]-e[0],q[1]-e[1]); if(d>1.5) bad.push([id,name,'arm'+i+' short by',+d.toFixed(1)]); if(v.A[i][0][1]<2) bad.push([id,name,'elbow under floor',+v.A[i][0][1].toFixed(1)])});
  if(v.hd[1]<9) bad.push([id,name,'head under floor',+v.hd[1].toFixed(1)]); } } return bad }"""

SHEET = """() => { const d=document.createElement('div'); d.id='sheet';
d.style.cssText='position:absolute;top:0;left:0;z-index:9;width:900px;display:grid;grid-template-columns:repeat(5,1fr);gap:10px;padding:14px;background:#ffc9b0;color:#2b1a4a;font:600 14px sans-serif;text-align:center';
document.body.append(d); window.sheet=Object.keys(yoga.X).map(id=>{const c=document.createElement('div'),b=document.createElement('div'),l=document.createElement('span');l.textContent=yoga.X[id].n;c.append(b,l);d.append(c);const o=yoga.figure(id,b);o.seen=false;return o}) }"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    pg.wait_for_timeout(3500)
    bad = pg.evaluate(REACH)
    print("pose problems:", *bad, sep="\n  ") if bad else print("pose problems: none")
    print("sideways overflow:", pg.evaluate("document.documentElement.scrollWidth-innerWidth"))
    pg.screenshot(path="/tmp/home.png")
    pg.click("#start")
    pg.wait_for_timeout(6500)
    pg.screenshot(path="/tmp/play.png")
    for _ in range(8):
        pg.click("#next")
    print("after skipping:", pg.inner_text("#pname"), "| log:", pg.evaluate("localStorage.getItem('daily-yoga')"))
    pg.click("#close")

    # Let a session run to its end on a fast clock.
    fast = b.new_page(viewport={"width": 390, "height": 844})
    fast.on("pageerror", lambda e: errs.append(str(e)))
    fast.add_init_script("const r=requestAnimationFrame.bind(window);let n=0;window.requestAnimationFrame=f=>r(()=>f(n+=250))")
    fast.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    fast.click("#mins button")
    fast.click("#start")
    fast.wait_for_function("document.getElementById('ctl').hidden", timeout=90000)
    print("after full run:", fast.inner_text("#pname"), "|", fast.inner_text("#cue"))
    fast.close()

    s = b.new_page(viewport={"width": 900, "height": 900}, color_scheme="light")
    s.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    s.evaluate(SHEET)
    s.add_style_tag(content="body>*:not(#sheet){visibility:hidden}")
    # Pause the live loop's drawing; step every figure through one full cycle.
    s.evaluate("""() => { window.step=u=>sheet.forEach(o=>{const f=yoga.X[o.id].f,T=f.reduce((n,k)=>n+k[1],0);o.seen=true;o.t=u*T}) }""")
    frames = []
    n = 48
    for i in range(n):
        s.evaluate("u=>{step(u);return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))}", i / n)
        im = Image.open(io.BytesIO(s.locator("#sheet").screenshot())).convert("RGB")
        frames.append(im)
    # A still of every pose held at the end of its last-but-one step.
    s.evaluate("""() => { for(const o of sheet){const f=yoga.X[o.id].f,i=Math.min(1,f.length-1);o.seen=true;o.t=f.slice(0,i+1).reduce((n,k)=>n+k[1],0)-.3} }""")
    s.wait_for_timeout(120)
    s.locator("#sheet").screenshot(path=str(DOCS / "poses.png"))
    small = [f.resize((720, round(f.height * 720 / f.width)), Image.LANCZOS) for f in frames]
    pal = small[0].quantize(64)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in small]
    out[0].save(DOCS / "poses.gif", save_all=True, append_images=out[1:], duration=180, loop=0, optimize=True)
    print("script errors:", errs or "none")
    b.close()
