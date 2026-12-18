"""Build the academic PDF with PyMuPDF Story from practical_report.md."""
from pathlib import Path
import html
import re
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "practical_report.md"
OUTPUT = ROOT / "output" / "pdf" / "İPEK_YZM5110_Practical.pdf"


def inline(text):
    text = html.escape(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)",
                  lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    return text


def to_html(markdown):
    lines = markdown.splitlines()
    result = ["<html><body>"]
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                parts = [part.strip() for part in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", p) for p in parts):
                    rows.append(parts)
                i += 1
            headers = rows[0]
            for row in rows[1:]:
                label = inline(row[0])
                details = " | ".join(
                    f"<strong>{inline(headers[j])}:</strong> {inline(row[j])}"
                    for j in range(1, min(len(headers), len(row)))
                )
                result.append(f"<p class='tablerow'><strong>{label}</strong><br/>{details}</p>")
            continue
        image_match = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", line)
        if image_match:
            result.append(f'<figure><img src="{html.escape(image_match.group(2))}" width="480"/><figcaption>{inline(image_match.group(1))}</figcaption></figure>')
            i += 1
            continue
        if line.startswith("# "):
            result.append(f"<h1>{inline(line[2:])}</h1>")
            i += 1
            continue
        if line.startswith("## "):
            result.append(f"<h2>{inline(line[3:])}</h2>")
            i += 1
            continue
        if line.startswith("- "):
            result.append(f"<p class='bullet'>&bull; {inline(line[2:])}</p>")
            i += 1
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(("# ", "## ", "|", "- ")):
            para.append(lines[i].strip())
            i += 1
        result.append(f"<p>{inline(' '.join(para))}</p>")
    result.append("</body></html>")
    return "\n".join(result)


CSS = """
body { font-family: sans-serif; font-size: 8.6pt; line-height: 1.27; color: #202832; }
h1 { font-size: 18pt; color: #193a54; margin-bottom: 12pt; }
h2 { font-size: 11.5pt; color: #193a54; margin-top: 10pt; margin-bottom: 4pt; }
p { margin-top: 0; margin-bottom: 5pt; }
p.bullet { margin-left: 13pt; }
p.tablerow { margin-left: 7pt; padding: 3pt 6pt; border-left: 2pt solid #8aa7b8; font-size: 7.8pt; margin-bottom: 3pt; }
figure { margin: 8pt 0 10pt 0; text-align: center; }
figcaption { font-size: 7.5pt; color: #435867; margin-top: 3pt; }
a { color: #165c84; }
code { color: #174a68; font-family: monospace; }
"""


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    from build_report_figures import architecture, final_test, exploratory
    architecture(); final_test(); exploratory()
    story = pymupdf.Story(to_html(SOURCE.read_text(encoding="utf-8")), user_css=CSS,
                          archive=pymupdf.Archive(str(ROOT)))
    writer = pymupdf.DocumentWriter(str(OUTPUT))
    page_rect = pymupdf.paper_rect("a4")
    content_rect = pymupdf.Rect(48, 45, page_rect.width - 48, page_rect.height - 47)
    page_count = 0
    while True:
        device = writer.begin_page(page_rect)
        more, _ = story.place(content_rect)
        story.draw(device)
        writer.end_page()
        page_count += 1
        if not more:
            break
    writer.close()
    print(f"{OUTPUT} ({page_count} pages)")


if __name__ == "__main__":
    main()


