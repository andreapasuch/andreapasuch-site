#!/usr/bin/env python3
"""
Genera le sottopagine vCard, i file .vcf e i QR code a partire da contacts.json.

Uso (dalla cartella _generatore):
    pip install segno
    python3 build.py

Per ogni contatto crea, nella cartella del sito (quella sopra a _generatore):
    c/<slug>/index.html        pagina con il riquadro dei dati e il pulsante
    c/<slug>/<slug>.vcf        file vCard scaricato dal pulsante
    qr/<slug>.png, .svg        QR code che punta a  <base_url>/c/<slug>/
"""
import html
import json
from pathlib import Path

import segno

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
CFG = json.loads((HERE / "contacts.json").read_text(encoding="utf-8"))
BASE = CFG["base_url"].rstrip("/")


def vesc(s: str) -> str:
    """Escape dei caratteri speciali vCard."""
    return (s.replace("\\", "\\\\").replace(";", "\\;")
             .replace(",", "\\,").replace("\n", "\\n"))


def make_vcf(c: dict) -> str:
    full = f'{c["first_name"]} {c["last_name"]}'.strip()
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f'N:{vesc(c["last_name"])};{vesc(c["first_name"])};;;',
        f"FN:{vesc(full)}",
    ]
    if c.get("org"):
        lines.append(f'ORG:{vesc(c["org"])}')
    if c.get("title"):
        lines.append(f'TITLE:{vesc(c["title"])}')
    if c.get("phone"):
        lines.append(f'TEL;TYPE=CELL,VOICE:{c["phone"]}')
    if c.get("email"):
        lines.append(f'EMAIL;TYPE=INTERNET,WORK:{c["email"]}')
    if c.get("url"):
        lines.append(f'URL:{c["url"]}')
    if c.get("note"):
        lines.append(f'NOTE:{vesc(c["note"])}')
    lines.append("END:VCARD")
    return "\r\n".join(lines) + "\r\n"          # la vCard richiede fine riga CRLF


def pretty_phone(p: str) -> str:
    if p.startswith("+39") and len(p) == 13:
        return f"+39 {p[3:6]} {p[6:]}"
    return p


def make_page(c: dict) -> str:
    e = html.escape
    full = f'{c["first_name"]} {c["last_name"]}'.strip()
    role = " · ".join(x for x in (c.get("title"), c.get("org")) if x)
    rows = []
    if c.get("phone"):
        rows.append(f'<dt>Telefono</dt><dd><a href="tel:{e(c["phone"])}">{e(pretty_phone(c["phone"]))}</a></dd>')
    if c.get("email"):
        rows.append(f'<dt>Email</dt><dd><a href="mailto:{e(c["email"])}">{e(c["email"])}</a></dd>')
    if c.get("url"):
        rows.append(f'<dt>Sito web</dt><dd><a href="{e(c["url"])}">{e(c["url"].split("://", 1)[-1])}</a></dd>')
    if c.get("note"):
        rows.append(f'<dt>Note</dt><dd>{e(c["note"])}</dd>')
    role_html = f'<p class="role">{e(role)}</p>' if role else ""
    vcf = f'{c["slug"]}.vcf'
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="theme-color" content="#2b2b2b">
  <title>{e(full)} – contatto</title>
  <link rel="stylesheet" href="../../style.css">
</head>
<body>
  <main class="vcard-card">
    <div class="head">
      <p class="brand"><a href="../../">Mr Pasuch</a></p>
      <p class="tag">I solve problems</p>
    </div>
    <div class="rule"></div>

    <div class="reels" aria-hidden="true"><span></span><span></span></div>

    <section class="vcard-box" aria-label="Scheda contatto">
      <h1>{e(full)}</h1>
      {role_html}
      <dl>
        {"".join(rows)}
      </dl>
    </section>

    <a class="add-btn" href="{vcf}" type="text/vcard">＋ Aggiungi ai contatti</a>
    <p class="hint">
      iPhone / Mac: tocca il pulsante e conferma «Aggiungi contatto».<br>
      Android: scarica il file e aprilo con l'app Contatti.
    </p>

    <div class="dots" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
  </main>
</body>
</html>
"""


def main() -> None:
    (SITE / "qr").mkdir(exist_ok=True)
    for c in CFG["contacts"]:
        slug = c["slug"]
        d = SITE / "c" / slug
        d.mkdir(parents=True, exist_ok=True)
        # newline="" evita che Python converta i CRLF
        with open(d / f"{slug}.vcf", "w", encoding="utf-8", newline="") as f:
            f.write(make_vcf(c))
        (d / "index.html").write_text(make_page(c), encoding="utf-8")

        qr = segno.make(f"{BASE}/c/{slug}/", error="m")
        qr.save(SITE / "qr" / f"{slug}.png", scale=12, border=3)
        qr.save(SITE / "qr" / f"{slug}.svg", scale=12, border=3)
        print(f"ok  {slug}: {BASE}/c/{slug}/")


if __name__ == "__main__":
    main()
