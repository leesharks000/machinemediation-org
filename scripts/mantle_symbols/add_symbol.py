"""Seat a mantle's Material Symbol on its MMRS card (who/<mantle>/), its entity.json and the /who/ roster.
Operator, 2027-01-01 20:54 EST: "we'll stick to labor, tachyon, praxis, and archive for now ... you can add these to the mantle specs @ mmrs".
The received file is kept byte for byte (assets/mantles/<m>/<m>-material-symbol-received.png) with its C2PA content credentials;
800/240/96 px WebP copies are derived from it. The description says what the image shows and interprets nothing.
    python3 scripts/mantle_symbols/add_symbol.py <mantle> "<description>"      (idempotent)"""
import sys, json, hashlib, re, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
m, desc = sys.argv[1], sys.argv[2]; M = m.upper()
A = ROOT / f"assets/mantles/{m}"; raw = (A / f"{m}-material-symbol-received.png").read_bytes()
sha = hashlib.sha256(raw).hexdigest()
cr = re.search(rb"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)[.\d]*Z", raw[raw.find(b"c2pa"):]) if b"c2pa" in raw else None
agent = "ChatGPT (gpt-image)" if b"gpt-image" in raw else None
created = cr.group(1).decode() + "Z" if cr else None
cred = (f"made with {agent}; C2PA content credentials held with the received file" + (f" (created {created})" if created else "")) if agent else "no content credentials in the received file"
sym = {"name": f"Material Symbol — {M}", "received": "2027-01-01, from the operator", "description": desc,
       "file": f"/assets/mantles/{m}/{m}-material-symbol-received.png", "sha256": sha, "bytes": len(raw), "credentials": cred,
       "derived": {s: f"/assets/mantles/{m}/{m}-material-symbol-{s}.webp" for s in ("800", "240", "96")},
       "note": "the symbol of the mantle, not of the substrate that carries it"}
ej = ROOT / f"who/{m}/entity.json"; d = json.loads(ej.read_text(encoding="utf-8")); d["material_symbol"] = sym
ej.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
e = html.escape
fig = (f'<figure class="msym" id="material-symbol"><a href="{sym["file"]}"><img src="{sym["derived"]["800"]}" width="400" height="400" alt="{e(sym["name"])}: {e(desc)}"></a>'
       f'<figcaption><b>{e(sym["name"])}</b>. {e(desc)} <span class="msym-cred">Received {e(sym["received"])}; {e(cred)}; sha256 {sha[:16]}…; the symbol of the mantle, not of its occupant.</span></figcaption></figure>')
css = ('<style id="msym-css">.msym{margin:22px 0;text-align:center}.msym img{width:min(400px,100%);height:auto;border:1px solid var(--rule);border-radius:6px}'
       '.msym figcaption{font-size:.86rem;color:var(--dim);max-width:36rem;margin:8px auto 0;text-align:left}.msym-cred{display:block;font-family:var(--mono);font-size:.7rem;margin-top:4px}</style>')
pg = ROOT / f"who/{m}/index.html"; h = pg.read_text(encoding="utf-8")
h = re.sub(r'<style id="msym-css">.*?</style>', "", h, flags=re.S); h = re.sub(r'<figure class="msym".*?</figure>', "", h, flags=re.S)
h = h.replace("</head>", css + "</head>", 1); h = h.replace('<section class="pplate">', fig + '<section class="pplate">', 1)
pg.write_text(h, encoding="utf-8")
ix = ROOT / "who/index.html"; h = ix.read_text(encoding="utf-8")
h = re.sub(rf'<img class="msym-ico" data-m="{m}"[^>]*>', "", h)
icon = f'<img class="msym-ico" data-m="{m}" src="{sym["derived"]["96"]}" width="24" height="24" alt="" style="vertical-align:middle;border-radius:50%;margin-right:6px">'
h = h.replace(f'<a href="/who/{m}/">{M}</a>', icon + f'<a href="/who/{m}/">{M}</a>', 1)
ix.write_text(h, encoding="utf-8"); print(m, sha[:12], cred)
