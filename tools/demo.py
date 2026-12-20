#!/usr/bin/env python3
"""Demo-Kopie der Website zum Ansehen (z. B. als Referenz auf rheinlanddigitalwerk.de).

Nur die öffentlichen Seiten mit Bildern und Speisekarte – ohne Server-Teil (api/), Tablet-System,
Kasse, Service Worker und Google-Dateien. Bestellen ist abgeschaltet (SHOP.demo), oben steht ein
Demo-Hinweis mit Link zur echten Website, und jede Seite hat „noindex“, damit Google die Kopie
nicht neben der echten Website zeigt.

Aufruf:  python3 tools/build_pages.py && python3 tools/demo.py [ziel.zip]
"""
import re, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIEL = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "neusser-demo.zip"
ECHT = "https://neusser-doner-pizza.de/"
SEITEN = ["index.html", "speisekarte.html", "ueber-uns.html", "bestellen.html", "impressum.html", "datenschutz.html"]
WEG_ORDNER = ("api/", "bestellsystem/", "tools/", "druck/", "data/", ".github/")
WEG_DATEIEN = {"kasse.html", "sw.js", "robots.txt", "sitemap.xml", "manifest.webmanifest", ".htaccess",
               "CLAUDE.md", "README.md", ".gitignore", "assets/js/kasse.js"}

BANNER = ('<div class="demo-banner" role="note">Demo-Ansicht · Website von '
          '<a href="https://www.rheinlanddigitalwerk.de/">Rheinland Digitalwerk</a> für Neusser Döner &amp; Pizza · '
          f'Bestellen nur auf <a href="{ECHT}">neusser-doner-pizza.de</a></div>')
CSS = """
/* Demo-Kopie (tools/demo.py) */
.demo-banner { position: relative; z-index: 60; padding: 8px 16px; background: #3A1C05; color: #FFF; font: 600 14px/1.4 system-ui, sans-serif; text-align: center; }
.demo-banner a { color: #F9C015; }
"""


def seite_umbauen(html: str) -> str:
    html = re.sub(r'\s*<meta name="robots"[^>]*>', "", html)
    html = re.sub(r'\s*<meta name="google-site-verification"[^>]*>', "", html)
    html = re.sub(r'\s*<link rel="manifest"[^>]*>', "", html)
    html = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", html, flags=re.S)
    html = html.replace("<head>", '<head>\n  <meta name="robots" content="noindex, nofollow">', 1)
    html = re.sub(r'\s*<button class="install-btn[^"]*"[^>]*data-install[^>]*>.*?</button>', "", html, flags=re.S)
    html = re.sub(r'(<body[^>]*>)', r'\1\n  ' + BANNER, html, count=1)
    # Seiten, die es in der Demo nicht gibt, auf die echte Website verlinken
    html = re.sub(r'href="kasse\.html"', f'href="{ECHT}kasse.html"', html)
    return html


def main():
    dateien = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    n = 0
    with zipfile.ZipFile(ZIEL, "w", zipfile.ZIP_DEFLATED) as z:
        for f in dateien:
            if f.startswith(WEG_ORDNER) or f in WEG_DATEIEN or re.match(r"google\w+\.html$", f):
                continue
            if f.endswith(".html") and f not in SEITEN:
                continue
            pfad = ROOT / f
            if f.endswith(".html"):
                z.writestr(f, seite_umbauen(pfad.read_text(encoding="utf-8")))
            elif f == "assets/js/shop-daten.js":
                z.writestr(f, pfad.read_text(encoding="utf-8") + "window.SHOP.demo = true;\n")
            elif f == "assets/css/style.css":
                z.writestr(f, pfad.read_text(encoding="utf-8") + CSS)
            else:
                z.write(pfad, f)
            n += 1
    print(f"geschrieben: {ZIEL} ({n} Dateien)")


if __name__ == "__main__":
    main()
