"""Create a small animated replay of saved final-test examples.

Usage: python scripts/build_demo_gif.py
Requires Pillow; no model, network, or private documents.
"""
import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "final_test"
OUT = ROOT / "output" / "demo" / "demo_replay.gif"


def rows(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    path = Path("C:/Windows/Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def frame(title, subtitle, fields, color):
    image = Image.new("RGB", (1280, 720), "#f4f7f9")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1280, 98), fill=color)
    draw.text((54, 28), title, font=font(34, True), fill="white")
    draw.text((54, 126), subtitle, font=font(24, True), fill="#17374f")
    y = 198
    for label, value in fields:
        draw.text((54, y), label, font=font(19, True), fill="#34516a")
        y += 30
        # Wrap long values without hiding the reference or decision.
        words = str(value).split()
        lines, current = [], ""
        for word in words:
            trial = (current + " " + word).strip()
            if draw.textlength(trial, font=font(21)) > 1160 and current:
                lines.append(current)
                current = word
            else:
                current = trial
        if current:
            lines.append(current)
        for line in lines:
            draw.text((54, y), line, font=font(21), fill="#162b3a")
            y += 28
        y += 22
    draw.text((54, 672), "Replay from committed final-test CSV; no live model inference", font=font(15), fill="#607789")
    return image


def main():
    data = rows("verification_v2_predictions.csv")
    invoice = next(r for r in data if r["mode"] == "image" and r["document_type"] == "invoice"
                   and r["correct"] == "1" and r["decision"] == "supported")
    wrong = next(r for r in data if r["document_id"] == "contract_000093"
                 and r["field"] == "contract_amount" and r["mode"] == "ocr")
    right = next(r for r in data if r["document_id"] == "contract_000093"
                 and r["field"] == "contract_amount" and r["mode"] == "image")
    degraded = next(r for r in rows("degraded_image_predictions.csv")
                    if r["condition"] == "blank_page")
    images = [
        frame("Typical answer: supported", invoice["document_id"],
              [("Question", invoice["question"]), ("Reference", invoice["reference"]),
               ("Image answer", invoice["prediction"]), ("Verifier", invoice["decision"])], "#17614f"),
        frame("Failure: shared OCR error", wrong["document_id"],
              [("Question", wrong["question"]), ("Reference", wrong["reference"]),
               ("Wrong OCR answer approved", wrong["prediction"]),
               ("Correct image answer contradicted", right["prediction"])], "#983c39"),
        frame("Missing visual evidence", degraded["document_id"],
              [("Reference", degraded["reference"]), ("Blank-page answer", degraded["prediction"]),
               ("Interpretation", "The model declined to provide an amount.")], "#345a78"),
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    images[0].save(OUT, save_all=True, append_images=images[1:], duration=[4000, 5000, 4000], loop=0)
    print(OUT)


if __name__ == "__main__":
    main()
