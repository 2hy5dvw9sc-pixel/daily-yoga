"""Writes tools/voice-lines.json: every sentence the app can say. Run after changing any wording."""
import json, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(e.stack[:400]))
    pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded"); pg.wait_for_timeout(300)
    assert not errs, errs
    lines = pg.evaluate("yoga.allLines()"); b.close()
assert len({l["id"] for l in lines}) == len(lines), "two sentences share an id"
(ROOT / "tools/voice-lines.json").write_text(json.dumps(lines, indent=0, ensure_ascii=False) + "\n")
print(len(lines), "sentences,", sum(len(l["text"]) for l in lines), "characters")
