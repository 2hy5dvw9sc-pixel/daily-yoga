"""Tests the pose checker with a fake camera and a stand-in for MediaPipe.

The stand-in returns body points taken from the app's own skeletons, so this tests the
scoring and the screens, not how well MediaPipe sees a real person.
"""
import functools, http.server, pathlib, threading
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://localhost:{srv.server_port}/"
STUB = """export const FilesetResolver={forVisionTasks:async()=>({})};
export const PoseLandmarker={createFromOptions:async()=>({detectForVideo:v=>({landmarks:window.fake?[window.fake(v.videoWidth,v.videoHeight)]:[]})})};"""
POINTS = """window.pts=(id,m=1,noise=0)=>{const v=yoga.solve(id,yoga.holdAt(id)),p=Array.from({length:33},()=>[0,0,0]),n=()=>(Math.random()-.5)*noise,put=(i,q)=>p[i]=[q[0]*m+n(),q[1]+n(),1];
[0,1].forEach(i=>{put(11+i,v.sh);put(13+i,v.A[i][0]);put(15+i,v.A[i][1]);put(23+i,v.z.p);put(25+i,v.L[i][0]);put(27+i,v.L[i][1])});return p};
window.pretend=(id,m)=>window.fake=(w,h)=>pts(id,m,3).map(q=>({x:.5+q[0]*1.6/w,y:.92-q[1]*1.6/h,visibility:q[2]}));"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
    c = b.new_context(viewport={"width": 390, "height": 844}, permissions=["camera"])
    pg = c.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/vision_bundle.mjs", lambda r: r.fulfill(body=STUB, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
    pg.goto(URL, wait_until="domcontentloaded"); pg.evaluate(POINTS)
    print(pg.evaluate("""()=>{const ids=Object.keys(yoga.CHECK),out=[];let self=100,flip=100;for(const a of ids){self=Math.min(self,yoga.judge(pts(a),a).score);flip=Math.min(flip,yoga.judge(pts(a,-1),a).score);for(const z of ids)if(z!==a)out.push([yoga.judge(pts(z),a).score,z+' judged as '+a])}
      out.sort((x,y)=>y[0]-x[0]);return JSON.stringify({perfect:self,mirrored:flip,mostConfused:out.slice(0,6),median:out[out.length>>1][0]})}"""))
    print("standing still judged as:", pg.evaluate("""()=>{const p=Array.from({length:33},()=>[0,0,0]),P=(i,x,y)=>p[i]=[x,y,1];[[11,0,148],[12,0,148],[13,5,120],[14,-5,120],[15,6,94],[16,-6,94],[23,0,92],[24,0,92],[25,0,48],[26,0,48],[27,0,5],[28,0,5]].forEach(q=>P(...q));return Object.keys(yoga.CHECK).map(i=>{const j=yoga.judge(p,i);return i+' '+j.score}).join(', ')+' | tree tips: '+yoga.judge(p,'tree').tips.join(' ')+' | chair tips: '+yoga.judge(p,'chair').tips.join(' ')}"""))
    print("half hidden:", pg.evaluate("()=>{const p=pts('tree');[25,26,27,28].forEach(i=>p[i][2]=0);return yoga.judge(p,'tree')}"))
    pg.click("#chk"); pg.select_option("#cpose", "tree"); pg.screenshot(path="/tmp/cam0.png")
    pg.evaluate("pretend('tree',-1)"); pg.click("#cgo")
    pg.wait_for_selector("#live:not([hidden])"); pg.click("#cgo"); pg.wait_for_timeout(3000); pg.screenshot(path="/tmp/cam1.png")
    pg.wait_for_selector("#res:not([hidden])", timeout=20000); print("tree held as tree:", pg.inner_text("#res").replace("\n", " "))
    pg.evaluate("pretend('chair',1)"); pg.click("#cgo"); pg.wait_for_timeout(500)
    pg.wait_for_selector("#res:not([hidden])", timeout=20000); print("chair held as tree:", pg.inner_text("#res").replace("\n", " ")); pg.wait_for_timeout(300); pg.screenshot(path="/tmp/cam2.png"); print('advice missing for:', pg.evaluate("yoga.noAdvice()"))
    pg.evaluate("window.fake=null"); pg.click("#cgo"); pg.wait_for_timeout(16500); print("nobody there:", pg.inner_text("#cmsg"))
    track = pg.evaluate_handle("document.getElementById('cv').srcObject.getTracks()[0]")
    pg.click("#cflip"); pg.wait_for_timeout(800); print("after switching camera, old track:", track.evaluate("t=>t.readyState"))
    track = pg.evaluate_handle("document.getElementById('cv').srcObject.getTracks()[0]")
    pg.click("#cdone"); pg.wait_for_timeout(100); print("after Done, track:", track.evaluate("t=>t.readyState"))
    pg.click("#start")
    while not pg.is_visible("#pchk"): pg.click("#next")
    pg.click("#pchk"); print("from session:", pg.input_value("#cpose"), "| paused:", pg.evaluate("document.getElementById('pause').textContent"))
    print("overflow:", pg.evaluate("document.documentElement.scrollWidth-innerWidth"), "| script errors:", errs or "none")
    b.close()
