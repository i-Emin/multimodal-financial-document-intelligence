"""Build the report PDF: analysis -> figures -> HTML -> PDF.

The HTML is printed by a locally installed Chromium-based browser (Edge, Chrome
or Chromium), which embeds fonts and keeps figures as vectors. Set the
REPORT_BROWSER environment variable if yours is not found automatically.

Run: python scripts/build_report.py [--skip-analysis]
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "practical_report.md"
OUTPUT = ROOT / "output" / "pdf" / "İPEK_YZM5110_Practical.pdf"
AUTHOR = "İbrahim Emin İpek"

CSS = """
@page { size: A4; margin: 19mm 19mm 20mm 19mm;
  @bottom-left { content: "YZM5110 Practical Project"; font: 7.5pt Arial, "Liberation Sans", sans-serif; color: #5c6470; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt Arial, "Liberation Sans", sans-serif; color: #5c6470; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: Cambria, "Liberation Serif", Georgia, serif; font-size: 10pt; line-height: 1.42;
  color: #191919; margin: 0; hyphens: manual; }
h1, h2, h3, table, figcaption, .meta, .tcap { font-family: Arial, "Liberation Sans", sans-serif; }
h1 { font-size: 18pt; line-height: 1.2; margin: 0 0 7pt; color: #0f2f57; }
h2 { font-size: 12.5pt; margin: 17pt 0 5pt; color: #0f2f57; break-after: avoid; }
h3 { font-size: 10pt; margin: 12pt 0 3pt; color: #191919; break-after: avoid; }
p { margin: 0 0 6.5pt; orphans: 3; widows: 3; }
ol, ul { margin: 0 0 7pt; padding-left: 17pt; } li { margin-bottom: 3pt; }
a { color: #1757ac; text-decoration: none; overflow-wrap: anywhere; }
code { font-family: Consolas, "Liberation Mono", monospace; font-size: 0.88em; overflow-wrap: anywhere; }
.meta { font-size: 8.4pt; line-height: 1.4; color: #3f4752; border-bottom: 0.8pt solid #b9c0c9; margin-bottom: 9pt; padding-bottom: 3pt; }
.meta p { margin-bottom: 3pt; }
.abstract { background: #f3f5f8; padding: 8pt 11pt 3pt; margin-bottom: 4pt; font-size: 9.6pt; }
figure { margin: 9pt 0 11pt; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
figcaption { font-size: 8pt; line-height: 1.35; color: #3f4752; text-align: left; margin-top: 4pt; }
.tcap { font-size: 8pt; color: #3f4752; margin: 9pt 0 3pt; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 7.9pt; line-height: 1.32; margin: 0 0 10pt; break-inside: avoid; }
table.long { break-inside: auto; font-size: 7.4pt; }
thead { display: table-header-group; } tr { break-inside: avoid; }
th { text-align: left; border-top: 1pt solid #191919; border-bottom: 0.7pt solid #191919; padding: 3pt 5pt; vertical-align: bottom; }
td { border-bottom: 0.4pt solid #d5dae0; padding: 3pt 5pt; vertical-align: top; }
tbody tr:last-child td { border-bottom: 1pt solid #191919; }
blockquote { margin: 0 0 8pt; padding: 5pt 10pt; background: #f3f5f8; font-size: 9.4pt; }
blockquote p { margin: 0; }
.refs p { font-size: 8.6pt; line-height: 1.35; margin-bottom: 4pt; padding-left: 15pt; text-indent: -15pt; }
"""


def include_files(text: str) -> str:
    return re.sub(r"<!-- include: (\S+) -->",
                  lambda m: (ROOT / m.group(1)).read_text(encoding="utf-8").strip(), text)


def to_html(source: str) -> str:
    title = re.search(r"^# (.+)$", source, re.M).group(1)
    body = markdown.markdown(include_files(source), extensions=["tables", "md_in_html", "sane_lists"])

    def figure(match):
        tag = match.group(0)
        path = re.search(r'src="([^"]+)"', tag).group(1)
        caption = markdown.markdown(re.search(r'alt="([^"]*)"', tag).group(1))
        plain = re.sub(r"<[^>]+>|\*\*", "", caption)
        inner = re.sub(r"^<p>|</p>$", "", caption)
        return (f'<figure><img src="{(ROOT / path).as_uri()}" alt="{plain}"/>'
                f"<figcaption>{inner}</figcaption></figure>")

    body = re.sub(r"<p><img [^>]+/></p>", figure, body)
    body = body.replace("<p><strong>Table ", '<p class="tcap"><strong>Table ')

    def columns(match):
        widths = [int(w) for w in match.group(1).split(",")]
        total = sum(widths)
        group = "".join(f'<col style="width:{100 * w / total:.2f}%"/>' for w in widths)
        kind = ' class="long"' if total == 100 and len(widths) == 7 and widths[1] == 16 else ""
        return f"<table{kind}><colgroup>{group}</colgroup>"

    body = re.sub(r"<!-- widths: ([\d,]+) -->\s*<table>", columns, body)
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>'
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def find_browser() -> str:
    candidates = [os.environ.get("REPORT_BROWSER"),
                  r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                  r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  *(shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"))]
    for path in candidates:
        if path and Path(path).exists():
            return path
    raise SystemExit("No Chromium-based browser found. Set REPORT_BROWSER to its full path.")


def print_pdf(html: str):
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page, raw = Path(folder) / "report.html", Path(folder) / "report.pdf"
        page.write_text(html, encoding="utf-8")
        subprocess.run([find_browser(), "--headless=new", "--disable-gpu", "--no-first-run",
                        f"--user-data-dir={Path(folder) / 'profile'}", "--no-pdf-header-footer",
                        "--generate-pdf-document-outline", f"--print-to-pdf={raw}", page.as_uri()],
                       check=True, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with pymupdf.open(raw) as pdf:
            pdf.set_metadata({**pdf.metadata, "author": AUTHOR,
                              "subject": "YZM5110 Multimodal Learning, Practical Project"})
            outline = pdf.get_toc(simple=False)
            for entry in outline:  # Chromium drops the space at a wrapped heading line
                if entry[0] == 1 and entry[2] == 1 and entry[1].startswith("Evidence-Grounded"):
                    entry[1] = re.search(r"<title>(.+?)</title>", html).group(1)
            pdf.set_toc(outline)
            pdf.save(OUTPUT, garbage=3, deflate=True)
            print(f"{OUTPUT.relative_to(ROOT)} ({len(pdf)} pages)")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if "--skip-analysis" not in sys.argv:
        import analyze_results
        analyze_results.main()
    import build_report_figures
    build_report_figures.build_all()
    print_pdf(to_html(SOURCE.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
