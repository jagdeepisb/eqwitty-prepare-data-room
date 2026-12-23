"""Build the offline reading edition from the canonical sources. Requires Markdown 3.7."""
import base64
import html
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "editions"
CHAPTERS = {
    "methodology.md": "method", "catalogue.md": "catalogue", "review-cycle.md": "review",
    "templates/decision-record.md": "registers", "templates/review-cycle.md": "worksheets",
    "examples/worked-example.md": "worked-room", "examples/review-cycle.md": "worked-review",
    "prompts/master.md": "prompt", "tools/README.md": "comparison",
    "examples/credit-comparison.json": "comparison-input", "examples/manifest.json": "manifest",
    "research/sources.md": "sources", "NOTICE.md": "rights",
    "LICENSE.md": "licensing", "LICENSES/CC-BY-4.0.txt": "content-terms",
    "LICENSES/MIT.txt": "code-terms",
    "assets/notices/SpaceGrotesk-OFL.txt": "display-font-terms",
    "assets/notices/DMSans-OFL.txt": "body-font-terms",
}
TITLES = {"content-terms": "CC BY 4.0", "code-terms": "MIT",
          "comparison-input": "Credit comparison input", "manifest": "Example manifest",
          "display-font-terms": "Space Grotesk font notice", "body-font-terms": "DM Sans font notice"}


def chapter(path, anchor):
    source = (ROOT / path).read_text(encoding="utf-8")
    if anchor == "prompt":
        return ('<section id="prompt"><h2>Master AI prompt</h2><p>Copy the complete prompt into an authorized private session.</p>'
                '<button type="button" id="copy">Copy prompt</button> <output id="status" aria-live="polite"></output>'
                '<label for="prompt-text">Complete prompt</label><textarea id="prompt-text" readonly spellcheck="false">'
                + html.escape(source) + '</textarea></section>')
    if anchor in TITLES:
        return (f'<section id="{anchor}"><h2>{TITLES[anchor]}</h2><details><summary>Read full text</summary>'
                f'<pre tabindex="0">{html.escape(source)}</pre></details></section>')

    def link(match):
        dest = html.unescape(match[1])
        if dest.startswith("https://"):
            return match[0]
        local = posixpath.normpath(posixpath.join(posixpath.dirname(path), dest))
        return f'href="#{CHAPTERS[local]}"'

    body = markdown.markdown(source, extensions=["tables", "fenced_code"])
    body = re.sub(r'href="([^"]+)"', link, body)
    body = re.sub(r'<(/?)h([1-5])>', lambda m: f'<{m[1]}h{int(m[2]) + 1}>', body)
    body = body.replace("<table>", '<div class="wide" tabindex="0" role="region" aria-label="Scrollable table"><table>')
    body = body.replace("</table>", "</table></div>")
    return f'<section id="{anchor}">{body}</section>'


def font(family, weight, filename):
    payload = base64.b64encode((EDITION / "fonts" / filename).read_bytes()).decode("ascii")
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
            f"src:url(data:font/ttf;base64,{payload}) format('truetype')}}")


def render():
    contents = "".join(chapter(path, anchor) for path, anchor in CHAPTERS.items())
    faces = "".join([font("Space Grotesk", 700, "SpaceGrotesk-Bold.ttf"),
                     font("DM Sans", 400, "DMSans-Regular.ttf"), font("DM Sans", 700, "DMSans-Bold.ttf")])
    css = (EDITION / "reader.css").read_text(encoding="utf-8")
    script = (EDITION / "reader.js").read_text(encoding="utf-8")
    mark_node = ET.parse(ROOT / "assets/banner-light.svg").getroot().find("{*}g")
    mark_node.set("fill", "currentColor")
    for element in mark_node.iter():
        element.tag = element.tag.split("}")[-1]
    mark = ET.tostring(mark_node, encoding="unicode")
    wordmark = f'<svg viewBox="34 18 118 34" width="118" height="34" role="img" aria-label="eqwitty.">{mark}</svg>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Prepare Your Data Room · eqwitty.</title><style>{faces}{css}</style></head><body>
<a class="skip" href="#method">Skip to methodology</a>
<header id="top">{wordmark}<span>Founder resources</span></header>
<main><div class="intro"><h1>Prepare Your Data Room</h1>
<p>Decide which claims your records support, what needs another check and what a named reader may receive.</p>
<nav aria-label="Contents"><a href="#method">Methodology</a><a href="#registers">Workpapers</a>
<a href="#worked-room">Worked examples</a><a href="#prompt">Master AI prompt</a><a href="#sources">Sources</a></nav></div>
{contents}</main><footer><a href="#top">Back to contents</a><a href="#rights">Rights and attribution</a></footer>
<script>{script}</script></body></html>
"""


if __name__ == "__main__":
    sys.stdout.buffer.write(render().encode("utf-8"))
