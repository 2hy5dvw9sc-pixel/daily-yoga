"""Sets the version in index.html from its contents. Run before every release, so phones notice the update."""
import hashlib, pathlib, re
p = pathlib.Path(__file__).resolve().parent.parent / "index.html"
s = p.read_text(); pat = r'(name="version" content=")[^"]*'
v = hashlib.sha256(re.sub(pat, r"\1", s, count=1).encode()).hexdigest()[:10]
p.write_text(re.sub(pat, r"\g<1>" + v, s, count=1)); print("version", v)
