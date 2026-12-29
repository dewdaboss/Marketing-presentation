#!/usr/bin/env python3
"""Build self-contained versions of the cafe presentation.

- cafe-presentation-standalone.html : fonts + GSAP fully embedded (works offline, anywhere)
- cafe-presentation-live.html       : Google Fonts (CDN) + GSAP embedded (lightweight, for hosting)
"""
import base64
import re

SRC = "cafe-presentation.html"
GSAP = "vendor/gsap.min.js"

with open(SRC, "r", encoding="utf-8") as f:
    base_html = f.read()
with open(GSAP, "r", encoding="utf-8") as f:
    gsap_js = f.read()


def embed_fonts(html: str) -> str:
    def repl(m):
        path = m.group(1)
        with open(path, "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode("ascii")
        return "url(data:font/woff2;base64,%s) format('woff2')" % b64
    return re.sub(r"url\('(vendor/fonts/[^']+\.woff2)'\)", repl, html)


def inline_gsap(html: str) -> str:
    return html.replace('<script src="vendor/gsap.min.js"></script>',
                        "<script>%s</script>" % gsap_js)


# ---------- standalone (offline) ----------
standalone = embed_fonts(base_html)
standalone = inline_gsap(standalone)
with open("cafe-presentation-standalone.html", "w", encoding="utf-8") as f:
    f.write(standalone)

# ---------- live (Google Fonts + inlined GSAP) ----------
live = base_html
# drop the self-hosted @font-face <style> block
live = re.sub(r"<style>\s*@font-face.*?</style>", "", live, flags=re.S)
# add Google Fonts links
gf = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800'
    '&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">'
)
live = live.replace(
    '<meta name="viewport" content="width=device-width, initial-scale=1.0" />',
    '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n' + gf,
)
live = inline_gsap(live)
with open("cafe-presentation-live.html", "w", encoding="utf-8") as f:
    f.write(live)

print("standalone bytes:", len(standalone.encode("utf-8")))
print("live bytes:", len(live.encode("utf-8")))
print("done")
