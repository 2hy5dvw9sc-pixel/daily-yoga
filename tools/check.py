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

PLANS = """() => { const {make,S,M,FOCUS,AVOID,asks,works,lv}=yoga, keep=[S.level,S.mins], av=Object.keys(AVOID); let n=0, min=99; const bad=[];
for (S.level=0;S.level<5;S.level++) for (S.mins of [5,10,15,20]) for (const mood of ['',...Object.keys(M)]) for (const f of [[],...Object.keys(FOCUS).map(x=>[x])]) for (let b=0;b<32;b++) for (let d=0;d<7;d++) {
  const q={mood,focus:f,avoid:av.filter((_,i)=>b>>i&1)}, l=make(q,d); n++; min=Math.min(min,l.length);
  if (new Set(l).size!==l.length||l[0]!=='seat'||l.at(-1)!=='rest'||l.some(i=>lv(i)>S.level||asks(i).some(a=>q.avoid.includes(a)))) bad.push([S.level,S.mins,mood,f,q.avoid,d,l]);
  if (!b&&f.length&&f[0]!=='balance'&&!l.some(i=>works(i).includes(f[0]))) bad.push(['focus missed',mood,f,l]); }
[S.level,S.mins]=keep; return n+' plans, shortest '+min+' poses, problems: '+(bad.length?bad.length+' '+JSON.stringify(bad.slice(0,3)):'none') }"""

SHEET = """() => { const d=document.createElement('div'); d.id='sheet';
d.style.cssText='position:absolute;top:0;left:0;z-index:9;width:1200px;display:grid;grid-template-columns:repeat(8,1fr);gap:10px;padding:14px;background:#ffc9b0;color:#2b1a4a;font:600 13px sans-serif;text-align:center';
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
    while pg.is_visible("#next"):
        pg.click("#next")
    print("after skipping:", pg.inner_text("#pname"), "| log:", pg.evaluate("localStorage.getItem('daily-yoga')"))
    pg.click("#close")

    for i, name in enumerate(["novice", "beginner", "improver", "advanced", "guru"]):
        pg.click(f"#level button:nth-child({i + 1})")
        for d in range(7):
            pg.click(f"#week button:nth-child({d + 1})")
            hard = pg.evaluate("[...document.querySelectorAll('#list h3')].map(h=>h.textContent)")
            assert len(hard) == len(set(hard)) and len(hard) >= 6, (name, d, hard)
        print(name, "routines ok, overflow", pg.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(pg.evaluate("(()=>{const k=Object.keys(yoga.X),t=k.filter(i=>!yoga.asks(i)),u=new Set(yoga.R.flatMap(d=>d[2]).flatMap(l=>l.split(' ')));return k.length+' poses, not in any routine: '+k.filter(i=>!u.has(i)).join(' ')+', above level: '+yoga.R.flatMap(d=>d[2].flatMap((l,n)=>l.split(' ').filter(i=>!yoga.X[i]||yoga.lv(i)>n))).join(' ')})()"))
    pg.fill("#find", "hips"); pg.select_option("#flv", "0")
    print("search hips, novice:", pg.evaluate("[...document.querySelectorAll('#grid h3')].map(h=>h.textContent).join(', ')"))
    pg.fill("#find", "zzz"); print("no match note shown:", pg.is_visible("#none")); pg.fill("#find", ""); pg.select_option("#flv", "")
    print(pg.evaluate(PLANS))
    pg.click("#level button:nth-child(3)")
    pg.click("#build")
    for t in ["Stiff", "Back", "Hips", "Weight on my wrists"]:
        pg.click(f"#make button:text-is('{t}')")
    pg.screenshot(path="/tmp/form.png")
    pg.click("#qgo")
    print("plan:", pg.inner_text("#rname"), "|", pg.inner_text("#rmeta"), "|", pg.evaluate("[...document.querySelectorAll('#list h3')].map(h=>h.textContent).join(', ')"))
    pg.reload(wait_until="domcontentloaded")
    print("after reload:", pg.inner_text("#rname"))
    pg.evaluate("scrollTo(0,0)")
    pg.wait_for_timeout(5500)
    pg.screenshot(path="/tmp/guru.png")

    # Let a session run to its end on a fast clock.
    fast = b.new_page(viewport={"width": 390, "height": 844})
    fast.on("pageerror", lambda e: errs.append(str(e)))
    fast.add_init_script("const r=requestAnimationFrame.bind(window);let n=0;window.requestAnimationFrame=f=>r(()=>f(n+=250))")
    fast.add_init_script("""window.heard=[];const fake={speaking:false,pending:false,getVoices:()=>[['Eddy','en-GB'],['Daniel','en-GB','compact.Daniel'],['Daniel','en-GB','Daniel'],['Daniel','en_GB','super-compact.Daniel'],['Zarvox','en-US'],['Samantha','en-US'],['Serena (Premium)','en-GB'],['Thomas','fr-FR']].map(([name,lang,id])=>({name,lang,voiceURI:id||name})),cancel(){this.speaking=false},speak(u){heard.push(u.text);this.speaking=true;setTimeout(()=>{u.onstart&&u.onstart();setTimeout(()=>{this.speaking=false;u.onend&&u.onend()},40)},5)}};Object.defineProperty(window,'speechSynthesis',{value:fake})""")
    fast.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    # The stand-in voices are not real SpeechSynthesisVoice objects, so accept any object.
    fast.evaluate("window.SpeechSynthesisUtterance=function(t){this.text=t}")
    fast.click("#vopen")
    print("voices offered:", fast.evaluate("[...document.querySelectorAll('#vlist span')].map(x=>x.textContent).join(', ')"))
    fast.click("#vlist button:nth-child(2)")
    fast.screenshot(path="/tmp/voice.png")
    print("picked:", fast.evaluate("yoga.S.vname"), "| sample:", fast.evaluate("heard[0]"))
    fast.click("#vdone")
    fast.click("#mins button")
    fast.click("#start")
    fast.wait_for_function("document.getElementById('ctl').hidden", timeout=120000)
    print("after full run:", fast.inner_text("#pname"), "|", fast.inner_text("#cue"))
    heard = fast.evaluate("heard")
    print("voice lines:", len(heard), *heard[:9], "...", heard[-1], sep="\n  ")
    fast.close()

    s = b.new_page(viewport={"width": 1200, "height": 900}, color_scheme="light")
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
    s.evaluate("""() => { for(const o of sheet){const f=yoga.X[o.id].f,i=o.id==='head'?2:Math.min(1,f.length-1);o.seen=true;o.t=f.slice(0,i+1).reduce((n,k)=>n+k[1],0)-.3} }""")
    s.wait_for_timeout(120)
    s.locator("#sheet").screenshot(path=str(DOCS / "poses.png"))
    small = [f.resize((960, round(f.height * 960 / f.width)), Image.LANCZOS) for f in frames]
    pal = small[0].quantize(64)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in small]
    out[0].save(DOCS / "poses.gif", save_all=True, append_images=out[1:], duration=180, loop=0, optimize=True)
    print("script errors:", errs or "none")
    b.close()
