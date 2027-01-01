"""Records a Wikipedia article in the Heart voice. Run by GitHub Actions (.github/workflows/listen.yml).

python tools/record_article.py "Read aloud: Octopus"                      the whole article
python tools/record_article.py "Read aloud (introduction): Octopus"       only the opening
python tools/record_article.py --list                                     rebuild listen/articles/index.json
"""
import json, pathlib, re, subprocess, sys, urllib.parse, urllib.request
import numpy as np
from voice_clean import SR, clean
OUT = pathlib.Path(__file__).resolve().parent.parent / "listen" / "articles"
SKIP = {"see also", "references", "notes", "external links", "further reading", "bibliography", "sources", "citations",
        "footnotes", "explanatory notes", "works cited", "notes and references", "gallery", "general and cited references"}
ABBR = re.compile(r"(?:\b(?:Mr|Mrs|Ms|Dr|Prof|St|Sr|Jr|Gen|Col|Lt|Sgt|Capt|Rev|Hon|No|Vol|vs|cf|ca|c|approx|e\.g|i\.e|etc|Inc|Ltd|Co|Mt|Ft|fl|b|d|r)|\b[A-Z])\.$")

def fetch(title):
    q = urllib.parse.urlencode(dict(action="query", prop="extracts|pageprops", ppprop="disambiguation", explaintext=1,
                                    exsectionformat="wiki", redirects=1, format="json", formatversion=2, titles=title))
    req = urllib.request.Request("https://en.wikipedia.org/w/api.php?" + q,
                                 headers={"User-Agent": "daily-yoga-listen/1.0 (https://github.com/2hy5dvw9sc-pixel/daily-yoga)"})
    page = json.load(urllib.request.urlopen(req, timeout=60))["query"]["pages"][0]
    if page.get("missing") or page.get("invalid") or not page.get("extract"): sys.exit("No article called: " + title)
    if "disambiguation" in page.get("pageprops", {}): sys.exit("That name covers several articles. Pick one: " + title)
    return page

def tidy(s):
    """Drop what makes no sense aloud: formulas' source code, phonetic spellings, citation marks, emptied brackets."""
    while "{\\displaystyle" in s:
        a = s.index("{\\displaystyle"); depth = 0
        for b in range(a, len(s)):
            depth += (s[b] == "{") - (s[b] == "}")
            if not depth: break
        s = s[:a] + " " + s[b + 1:]
    s = re.sub(r"\[(?:\d+|[a-z]|note \d+|citation needed)\]", "", s)
    s = re.sub(r"(?<![\w/])/[^/\s][^/]{0,40}[ˈˌəɪʊɛɔæɑʌːθðʃʒŋɒɜɡ][^/]{0,40}/|\[[^\]]*[ˈˌəɪʊɛɔɑːθðʃʒŋ][^\]]*\]", "", s)
    s = re.sub(r"(?<=[\s(;])\S*[A-Za-zəˈ]+-\S*ə\S*|(?<=[\s(;])\S*ə\S*-[A-Za-zə]+\S*?(?=[\s);,])", lambda m: ")" * m[0].count(")"), s)   # respellings such as OK-tə-pəs
    s = re.sub(r"\(\s*[;,:\s]+", "(", s); s = re.sub(r"[;,:\s]+\)", ")", s); s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\bc\.\s*(?=\d)", "circa ", s)
    return re.sub(r"\s+([,.;:!?])", r"\1", re.sub(r"\s+", " ", s)).strip()

def sentences(par):
    out = []
    for bit in re.split(r"(?<=[.!?])(?=\s+[\"“'‘(]?[A-Z0-9])|(?<=[.!?][\"”’)])(?=\s+[A-Z0-9])", par):
        if out and ABBR.search(out[-1]): out[-1] += bit
        else: out.append(bit.strip())
    return [s.strip() for s in out if re.search(r"[A-Za-z0-9]", s)]

def script(text, intro):
    """Returns [kind, sentence] pairs. Kinds: h heading, p first sentence of a paragraph, s any other sentence."""
    out, skip, held = [], 0, []
    for raw in text.split("\n"):
        h = re.match(r"^(=+)\s*(.*?)\s*=+\s*$", raw)
        if h:
            if intro: break
            n = len(h[1])
            if skip and n > skip: continue
            skip = n if h[2].lower() in SKIP else 0
            held = [(m, t) for m, t in held if m < n]           # a heading is only said once text follows it
            if not skip: held.append((n, tidy(h[2])))
            continue
        s = sentences(tidy(raw)) if not skip else []
        if s:
            out += [["h", t] for _, t in held]; held = []
            out += [["s" if i else "p", x] for i, x in enumerate(s)]
    return out

def record(page, intro):
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    lines = [["h", page["title"]]] + script(page["extract"], intro)
    OUT.mkdir(parents=True, exist_ok=True); mp3 = OUT / f"{page['pageid']}.mp3"
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "56k", str(mp3)], stdin=subprocess.PIPE)
    at, said = 0, []
    def put(a):
        nonlocal at
        enc.stdin.write(np.asarray(a, dtype="<f4").tobytes()); at += len(a)
    for i, (kind, text) in enumerate(lines):
        # Same voice, pace and levels as the yoga clips in make_voice.py.
        got = [np.asarray(x[2]) for x in pipe(text if text[-1] in ".!?" else text + ".", voice="af_heart", speed=0.88) if x[2] is not None]
        a = np.concatenate(got) if got else np.zeros(1)
        loud = np.where(np.abs(a) > 0.01)[0]
        if len(loud) < 480: continue
        a = a[max(0, loud[0] - 1200): loud[-1] + 3600]
        n = 240; a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
        a = a * (0.11 / np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2))); a = clean(a / max(1, np.abs(a).max() / 0.95), text)[0]
        if said: put(np.zeros(int(SR * {"h": 1.2, "p": .7, "s": .3}[kind])))
        said.append([round(at / SR, 2), kind, text]); put(a)
        if i % 50 == 0: print(f"{i}/{len(lines)} sentences, {at / SR / 60:.0f} min", flush=True)
    enc.stdin.close()
    if enc.wait() or len(said) < 2: sys.exit("Nothing was recorded")
    url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(page["title"].replace(" ", "_"))
    (OUT / f"{page['pageid']}.json").write_text(json.dumps(dict(id=page["pageid"], title=page["title"], url=url, intro=intro, secs=round(at / SR), lines=said), ensure_ascii=False) + "\n")
    print("recorded", page["title"], round(at / SR / 60, 1), "minutes")

def rebuild():
    items = [json.loads(f.read_text()) for f in OUT.glob("[0-9]*.json")]
    (OUT / "index.json").write_text(json.dumps([{k: a[k] for k in ("id", "title", "intro", "secs")} for a in sorted(items, key=lambda a: a["title"].lower())], ensure_ascii=False) + "\n")

if __name__ == "__main__":
    if sys.argv[1] == "--list": rebuild()
    else:
        m = re.match(r"Read aloud( \(introduction\))?:\s*(.+)$", sys.argv[1].strip())
        if not m: sys.exit("Expected: Read aloud: <article>")
        name = m[2].strip(); link = re.match(r"https?://en\.(?:m\.)?wikipedia\.org/wiki/([^?#]+)", name)
        record(fetch(urllib.parse.unquote(link[1]) if link else name), bool(m[1]))
