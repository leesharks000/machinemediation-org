"""Mantle cards and the /who/ roster: render the specifications' inline Markdown (**bold**, *italic*) that was printed raw,
and give each roster entry its mantle's full first sentence instead of a fixed-length cut. Operator 2027-01-01 21:04 EST:
"yes, lets fix that up". Text unchanged otherwise; idempotent.
    python3 scripts/mantle_symbols/render_md.py"""
import re, json, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = re.compile(r"\*\*([^*<>]+?)\*\*"); I = re.compile(r"(?<![\w*])\*([^*<>\s][^*<>]*?)\*(?![\w*])")
def md(s): return I.sub(r"<i>\1</i>", B.sub(r"<b>\1</b>", s))
def fix_pw(h): return re.sub(r'(<span class="pw">)(.*?)(</span></div>)', lambda m: m.group(1) + md(m.group(2)) + m.group(3), h, flags=re.S)
MANTLES = ["tachyon", "labor", "praxis", "archive", "soil", "techne", "surface"]
for m in MANTLES:
    p = ROOT / f"who/{m}/index.html"; h = p.read_text(encoding="utf-8")
    h2 = fix_pw(h); p.write_text(h2, encoding="utf-8"); print(m, h.count("**"), "->", h2.count("**"))
def first_sentence(t):
    t = t.strip(); mm = re.search(r"^(.+?[.!?])(\s|$)", t, re.S)
    s = mm.group(1) if mm else t
    # the opening label sentence ("Fast-light witness.") is short: carry the next sentence with it
    if len(s) < 40 and mm:
        rest = t[len(s):].strip(); m2 = re.search(r"^(.+?[.!?])(\s|$)", rest, re.S)
        if m2: s = s + " " + m2.group(1)
    return s
ix = ROOT / "who/index.html"; h = ix.read_text(encoding="utf-8")
for m in MANTLES:
    fn = json.loads((ROOT / f"who/{m}/entity.json").read_text(encoding="utf-8"))["spxi"]["function"]
    full = md(html.escape(first_sentence(fn), quote=False))
    pat = re.compile(rf'(<a href="/who/{m}/">{m.upper()}</a></span><span class="pw">.*?<br><span style="font-size:\.86em;color:var\(--dim\)">)(.*?)(</span></span></div>)', re.S)
    h, n = pat.subn(lambda mm: mm.group(1) + full + mm.group(3), h, count=1); print("roster", m, n)
h = fix_pw(h); ix.write_text(h, encoding="utf-8"); print("roster ** left:", h.count("**"))
