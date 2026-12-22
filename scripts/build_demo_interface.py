"""Build the offline demo page from the committed held-out test results.

The page replays saved results. It never runs a model or OCR.

    python scripts/build_demo_interface.py --pages <folder with the three page images>

The folder needs invoice_000017.png, contract_000093.png and contract_000002.png from
https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth (images/invoice, images/contract).
"""
from __future__ import annotations

import argparse
import base64
import csv
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.metrics import numeric_value  # noqa: E402

TEST = ROOT / "results" / "final_test"
TEMPLATE = Path(__file__).with_name("demo_interface_template.html")
OUTPUT = ROOT / "output" / "demo" / "demo_interface.html"

# The printed amount that answers the question, as (left, top, right, bottom) in full-size pixels.
# For contract_000093 this is the sentence in clause 3, because the saved OCR evidence came from it.
AMOUNTS = {
    "invoice_000017": (2166, 1976, 2410, 2050),
    "contract_000093": (1062, 1472, 1416, 1542),
    "contract_000002": (1868, 874, 2160, 950),
}
CASES = [
    dict(tab="Invoice", document="invoice_000017", field="vat_total", arm="image",
         english="What is the total VAT amount?"),
    dict(tab="Contract, OCR answer", document="contract_000093", field="contract_amount", arm="ocr",
         english="What is the contract amount?"),
    dict(tab="Contract, image answer", document="contract_000093", field="contract_amount", arm="image",
         english="What is the contract amount?"),
    dict(tab="Blank page", document="invoice_000017", field="vat_total", arm="image",
         english="What is the total VAT amount?", probe="blank_page"),
    dict(tab="Blurred page", document="contract_000002", field="contract_amount", arm="image",
         english="What is the contract amount?", probe="blur_radius_3"),
]


def read(name: str) -> list[dict]:
    with open(TEST / name, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def saved_rows() -> dict:
    """Join the saved policy decisions, checking that every joined row is the same answer."""
    predictions = read("verification_v2_predictions.csv")
    single, consensus = read("single_layout_ablation.csv"), read("prediction_consensus.csv")
    joined = {}
    for arm in ("ocr", "image"):
        parts = [[row for row in rows if row["mode"] == arm] for rows in (predictions, single, consensus)]
        assert len({len(part) for part in parts}) == 1
        for row, one, both in zip(*parts):
            assert row["document_id"] == one["document_id"] == both["document_id"]
            assert row["correct"] == one["correct"] == both["correct"] and row["field"] == both["field"]
            joined[(row["document_id"], row["field"], arm)] = dict(
                row, single_layout=one["decision"], consensus=both["decision"])
    return joined


def turkish(amount: str) -> str:
    whole, decimal = f"{float(amount):,.2f}".split(".")
    return whole.replace(",", ".") + "," + decimal


def marked(text: str, reference: str) -> list[str]:
    """Split a text into [before, false first digit, after]; the digit is empty if the amount is right."""
    digits = re.sub(r"\D", "", reference)
    match = re.search(r"\d[\d.,]*\d", text)
    if match:
        found = re.sub(r"\D", "", match.group())
        if found != digits and (found[1:] == digits or found[1:] == digits[1:]):
            return [text[:match.start()], text[match.start()], text[match.start() + 1:]]
    return [text, "", ""]


def line_around(span: str, amount: str, before: int = 24, after: int = 12) -> str:
    """The matched OCR line, cut to a few words around the amount."""
    start = span.index(amount)
    left, right = span[:start], span[start + len(amount):]
    if len(left) > before:
        left = "… " + left[-before:].split(" ", 1)[-1]
    if len(right) > after:
        right = right[:after].rsplit(" ", 1)[0] + " …"
    return left + amount + right


def format_gate(answer: str) -> str:
    return "supported" if numeric_value(answer) is not None else "insufficient_evidence"


def png(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.quantize(64).save(buffer, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def page_images(folder: Path, document: str, probe: str | None) -> dict:
    page = Image.open(folder / f"{document}.png").convert("RGB")
    if probe == "blur_radius_3":        # same steps as notebook 06
        page = page.filter(ImageFilter.GaussianBlur(radius=3))
    elif probe == "blank_page":
        page = Image.new("RGB", page.size, "white")
    left, top, right, bottom = AMOUNTS[document]
    middle, width = (left + right) // 2, 760
    x = min(max(0, middle - width // 2), page.width - width)
    y = (top + bottom) // 2 - 65
    return {
        "page": png(page.resize((1100, round(1100 * page.height / page.width)), Image.LANCZOS)),
        "close": png(page.crop((x, y, x + width, y + 130))),
        "mark": [round(100 * left / page.width, 2), round(100 * top / page.height, 2),
                 round(100 * (right - left) / page.width, 2), round(100 * (bottom - top) / page.height, 2)],
        "ratio": round(page.height / page.width, 4),
    }


def build_cases(folder: Path) -> list[dict]:
    rows = saved_rows()
    probes = {(row["document_id"], row["condition"]): row for row in read("degraded_image_predictions.csv")}
    cases = []
    for spec in CASES:
        row = rows[(spec["document"], spec["field"], spec["arm"])]
        reference, probe = row["reference"], spec.get("probe")
        case = dict(tab=spec["tab"], document=spec["document"], probe=probe, question=row["question"],
                    english=spec["english"], reference=reference, arm=spec["arm"],
                    images=page_images(folder, spec["document"], probe))
        if probe:
            saved = probes[(spec["document"], probe)]
            assert saved["reference"] == reference
            case.update(answers={"image": marked(saved["prediction"], reference)}, evidence=None,
                        correct=int(saved["amount_correct"]),
                        decisions={"format_gate": format_gate(saved["prediction"])})
        else:
            answers = {arm: rows[(spec["document"], spec["field"], arm)]["prediction"] for arm in ("image", "ocr")}
            evidence = []
            for psm, source in json.loads(row["sources_json"]).items():
                amount = turkish(source["amount"]) if source["status"] == "found" else None
                evidence.append({"mode": psm, "line": marked(line_around(source["span"], amount), reference)
                                 if amount else None})
            case.update(answers={arm: marked(text, reference) for arm, text in answers.items()},
                        evidence=evidence, correct=int(row["correct"]),
                        decisions={"proposed": row["decision"], "format_gate": format_gate(row["prediction"]),
                                   "consensus": row["consensus"], "single_layout": row["single_layout"]})
        cases.append(case)
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pages", type=Path, required=True, help="folder with the three page images")
    cases = build_cases(parser.parse_args().pages)
    data = json.dumps(cases, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8")
    assert html.count("__CASES__") == 1
    OUTPUT.write_text(html.replace("__CASES__", data), encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size / 1e6:.1f} MB, {len(cases)} cases)")


if __name__ == "__main__":
    main()
