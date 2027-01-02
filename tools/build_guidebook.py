"""Builds a guidebook PDF from the guide pages.
Usage: python tools/build_guidebook.py        docs/Guidebook.pdf, the 1.21.11 edition
       python tools/build_guidebook.py saga   docs/saga/Hogwarts-Saga-Guidebook.pdf
Needs: pip install markdown, and Chrome or Edge (set BROWSER to its path if it is not found).
"""
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import markdown

SAGA = sys.argv[1:] == ["saga"]
DOCS = Path(__file__).resolve().parent.parent / "docs" / ("saga" if SAGA else "")
REPO = "https://github.com/aaaditt/minecraft-harry-potter"
PAGES = ["getting-started", "wands-and-recipes", "spells", "install", "troubleshooting"]
if SAGA: PAGES = ["getting-started", "progression", "spells", "classes", "items", "brooms-and-quidditch", "places", "side-quests", "creatures", "install-and-server", "troubleshooting", "advancements", "bosses", "secrets"]
TITLE, EDITION = ("Hogwarts Saga", "Minecraft 26.3") if SAGA else ("Minecraft<br>Harry Potter", "Wizarding World edition, Minecraft 1.21.11")
CSS = """
@page { size: A4; margin: 18mm 17mm 18mm; @bottom-center { content: counter(page); font: 9pt Georgia; color: #7a6a4a } }
@page :first { margin: 0; @bottom-center { content: none } }
body { font: 10.5pt/1.5 'Segoe UI', Arial, sans-serif; color: #241d33; margin: 0 }
h1, h2, h3 { font-family: Georgia, serif; color: #3b2a63; break-after: avoid; line-height: 1.2 }
h1 { font-size: 25pt; border-bottom: 2px solid #c79a3a; padding-bottom: 6px; margin: 0 0 14px }
h2 { font-size: 15pt; margin: 20px 0 6px } h3 { font-size: 12pt }
section { break-before: page }
a { color: #5b3fa0; text-decoration: none }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.7pt }
th { background: #3b2a63; color: #fff; text-align: left } td, th { border: 1px solid #cfc6e2; padding: 5px 8px; vertical-align: top }
tr, img, pre { break-inside: avoid } tr:nth-child(even) td { background: #f6f3fb }
img { width: 104mm; display: block; margin: 8px 0; border-radius: 6px } img[src*='spell-wheel'], img[src$='.jpg'] { width: 150mm }
code { font-family: Consolas, monospace; font-size: 9.3pt; background: #efeaf8; padding: 1px 4px; border-radius: 3px; overflow-wrap: anywhere }
pre { background: #efeaf8; padding: 10px; border-radius: 6px } pre code { padding: 0 }
.cover { height: 297mm; box-sizing: border-box; background: #1b1626; color: #f3ecd9; text-align: center; padding: 88mm 25mm 0 }
.cover .t { font: bold 40pt/1.15 Georgia, serif; color: #e0b95b } .cover .s { font: 17pt Georgia, serif; margin-top: 8mm }
.cover .n { font-size: 10pt; margin-top: 62mm; color: #b8aed0 }
.toc { break-before: page } .toc li { margin: 7px 0; font-size: 12.5pt }
"""

def browser():
    names = [os.environ.get("BROWSER"), shutil.which("chrome"), shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("msedge")]
    for base in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        root = os.environ.get(base, "")
        names += [root + r"\Google\Chrome\Application\chrome.exe", root + r"\Microsoft\Edge\Application\msedge.exe"]
    return next((n for n in names if n and os.path.exists(n)), None) or exit("Chrome or Edge not found: set BROWSER")

def main():
    toc, body = [], []
    for page in PAGES:
        text = (DOCS / f"{page}.md").read_text(encoding="utf8")
        title = re.match(r"# (.+)", text).group(1)
        html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"], tab_length=3)
        html = re.sub(r'href="(?:docs/)?([\w-]+)\.md(?:#[\w-]*)?"', lambda m: f'href="#{m[1]}"' if m[1] in PAGES else m[0], html)
        html = re.sub(r'href="((?:\.\./)+)([^"]+)"', lambda m: f'href="{REPO}/blob/main/{"docs/" if SAGA and m[1] == "../" else ""}{m[2]}"', html)
        html = html.replace('src="images/', f'src="{(DOCS / "images").as_uri()}/')
        toc.append(f'<li><a href="#{page}">{title}</a></li>'); body.append(f'<section id="{page}">{html}</section>')
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{TITLE.replace("<br>", " ")}: Guidebook</title><style>{CSS}</style>
<div class="cover"><div class="t">{TITLE}</div><div class="s">The Guidebook</div><div class="n">{EDITION}<br>{REPO.removeprefix('https://')}<br><br>Unofficial fan project, not connected to J.K. Rowling, Warner Bros. or Mojang.</div></div>
<div class="toc"><h1>Contents</h1><ol>{''.join(toc)}</ol></div>{''.join(body)}</html>"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        src = Path(tmp, "guide.html"); src.write_text(doc, encoding="utf8"); out = DOCS / ("Hogwarts-Saga-Guidebook.pdf" if SAGA else "Guidebook.pdf")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profile", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                        f"--print-to-pdf={out}", src.as_uri()], check=True, timeout=170, capture_output=True)
    print(out, out.stat().st_size)

main()
