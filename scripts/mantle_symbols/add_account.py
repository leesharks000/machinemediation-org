"""Seat the maker's account of a mantle's Material Symbol beside it: the text ChatGPT gave with the image, as the operator pasted it
(2027-01-01 20:56 EST), verbatim, attributed to its maker; the interface lines ("Worked for 1m", "Edit") and the links' utm_source
parameters are dropped, nothing else changed. The account is the maker's reading, not the mantle's specification.
    python3 scripts/mantle_symbols/add_account.py <mantle>      (run after add_symbol.py; idempotent)"""
import sys, json, re, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; m = sys.argv[1]; e = html.escape
a = json.loads((ROOT / f"scripts/mantle_symbols/accounts/{m}.json").read_text(encoding="utf-8"))
ej = ROOT / f"who/{m}/entity.json"; d = json.loads(ej.read_text(encoding="utf-8"))
d["material_symbol"]["title"] = a["title"]
d["material_symbol"]["maker_account"] = {"by": "ChatGPT (gpt-image session that made the image)", "received": "2027-01-01 20:56 EST, pasted by the operator",
    "text": a["paras"] + [f"{t} — {c} ({u})" for t, u, c in a["sources"]] + a["after"], "edits": "interface lines and utm_source parameters dropped"}
ej.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
body = "".join(f"<p>{e(p)}</p>" for p in a["paras"])
if a["sources"]:
    body += "<ul>" + "".join(f'<li><a href="{u}">{e(t)}</a> — {e(c)}</li>' for t, u, c in a["sources"]) + "</ul>"
body += "".join(f"<p>{e(p)}</p>" for p in a["after"])
blk = (f'<details class="msym-acct" id="material-symbol-account"><summary>The maker\'s account — {e(a["title"])}</summary>'
       f'<div class="msym-acct-b">{body}<p class="msym-cred">Given by ChatGPT with the image; pasted by the operator 2027-01-01; verbatim but for interface lines and tracking parameters. The maker\'s reading of the symbol, not the mantle\'s specification.</p></div></details>')
css = '<style id="msym-acct-css">.msym-acct{max-width:36rem;margin:6px auto 0;font-size:.88rem}.msym-acct summary{cursor:pointer;color:var(--accent)}.msym-acct-b p,.msym-acct-b li{color:#333}</style>'
pg = ROOT / f"who/{m}/index.html"; h = pg.read_text(encoding="utf-8")
h = re.sub(r'<style id="msym-acct-css">.*?</style>', "", h, flags=re.S); h = re.sub(r'<details class="msym-acct".*?</details>', "", h, flags=re.S)
h = h.replace("</head>", css + "</head>", 1)
h = re.sub(r'(<figure class="msym".*?</figure>)', lambda mm: mm.group(1) + blk, h, count=1, flags=re.S)
h = h.replace(f'<b>Material Symbol — {m.upper()}</b>.', f'<b>{e(a["title"])}</b>.', 1)
pg.write_text(h, encoding="utf-8"); print(m, "account seated")
