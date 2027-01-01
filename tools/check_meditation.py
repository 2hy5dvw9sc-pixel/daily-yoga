"""Checks every meditation at every length, then runs some on a fast clock."""
from playwright.sync_api import sync_playwright
import functools, http.server, pathlib, threading
ROOT = pathlib.Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(ROOT))); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 390, "height": 844}); errs = []; g.on("pageerror", lambda e: errs.append(e.stack[:300]))
    g.add_init_script("window.spoke=[];if(window.speechSynthesis)speechSynthesis.speak=u=>{spoke.push(u.text);setTimeout(()=>u.onend&&u.onend(),20)}")
    g.goto(f"http://localhost:{srv.server_port}/", wait_until="domcontentloaded"); g.wait_for_timeout(500)
    print(g.evaluate("""()=>{const o=[];for(const k in yoga.MED)for(const m of[3,5,10,15,20]){const l=yoga.plan(k,m*60).lines;let gap=0,tight=99,bad=0;l.forEach((q,i)=>{if(i){const d=q.at-l[i-1].at;if(d<0)bad++;gap=Math.max(gap,d);if(!q.b&&!l[i-1].b)tight=Math.min(tight,d-l[i-1].text.split(' ').length*.42)}});if(l.at(-1).at>m*60-3)bad++;o.push(`${k} ${m}m: ${l.length} lines, longest quiet ${Math.round(gap)}s, tightest ${tight.toFixed(1)}s${bad?' OUT OF ORDER':''}`)}return o.join('\\n')}"""))
    have = g.evaluate("(()=>{const h=yoga.have.heart;return h?yoga.allLines().filter(l=>!h.has(l.id)).map(l=>l.text):null})()"); print("lines without a recording:", have and len(have), (have or [])[:3])
    g.click("#mbtn"); g.screenshot(path="/tmp/m0.png"); g.click("#zlist [data-k=calm]"); g.click("#zmins [data-k='3']"); g.click("#zgo"); g.wait_for_timeout(900); print("music:", g.evaluate("!!yoga.gain||1"))
    for _ in range(40): g.evaluate("yoga.medTick(1)"); g.wait_for_timeout(30)
    g.screenshot(path="/tmp/m1.png"); g.click("#zpause"); t = g.inner_text("#ztime"); g.wait_for_timeout(400); print("pause holds:", t == g.inner_text("#ztime")); g.click("#zclose")
    g.click("#mbtn"); g.click("#zlist [data-k=sleep]"); g.click("#zgo"); g.wait_for_timeout(600); g.screenshot(path="/tmp/m2.png"); g.click("#zclose")
    g.click("#mbtn"); g.click("#zlist [data-k=breath]"); g.click("#zgo"); g.click("#med .vo")  # voice off: recordings cannot keep up with a fast clock
    for _ in range(400):
        g.evaluate("yoga.medTick(1)")
        if g.evaluate("yoga.sit().done"): break
        g.wait_for_timeout(15)
    print("finished:", g.inner_text("#zline"), "| log", g.evaluate("[yoga.S.log.length,yoga.S.sits,yoga.S.med,yoga.S.zm]")); g.click("#zclose"); g.wait_for_timeout(200); print("closed clean:", g.evaluate("!yoga.sit()&&!yoga.gain()"))
    g.click("#start")
    while g.is_visible("#next"): g.click("#next")
    g.click("#pmed"); g.wait_for_timeout(200); print("after yoga:", g.inner_text("#zh"), g.inner_text("#ztime"), "| errors:", errs or "none", "| overflow", g.evaluate("document.querySelector('#med').scrollWidth-document.querySelector('#med').clientWidth")); b.close()
