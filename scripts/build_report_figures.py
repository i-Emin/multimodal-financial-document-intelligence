"""Draw every report figure from committed results.

Numbers come from results/report_analysis/analysis.json, written by
scripts/analyze_results.py. Document pictures come from the saved outputs of
notebooks/06_frozen_final_test.ipynb, so no download is needed.

Run: python scripts/build_report_figures.py
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch, Rectangle
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "practical_report"
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID, PALE = "#191919", "#5c6470", "#e3e6ea", "#f3f5f8"
OCR, IMAGE, RULE = "#f47230", "#257de0", "#00b894"
OUTCOMES = [  # key, label, fill
    ("approved_correct", "Approved, correct", "#00b894"),
    ("approved_wrong", "Approved, wrong", "#dc3c3d"),
    ("contradicted_correct", "Contradicted, but correct", "#f2a600"),
    ("abstained_correct", "Withheld, but correct", "#cdd3da"),
    ("withheld_wrong", "Withheld or contradicted, wrong", "#6f7a87"),
]
TYPES = ["invoice", "offer", "contract"]
FIELDS = [("vat_total", "Invoice: total VAT"), ("payable_amount", "Invoice: payable amount"),
          ("subtotal", "Offer: subtotal"), ("total_discount", "Offer: total discount"),
          ("contract_amount", "Contract: amount"), ("penalty_amount", "Contract: penalty")]
WIDTH = 6.9

plt.rcParams.update({
    "font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 8,
    "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.labelsize": 8, "axes.labelcolor": MUTED, "axes.edgecolor": "#b9c0c9",
    "axes.linewidth": 0.7, "axes.spines.top": False, "axes.spines.right": False,
    "axes.axisbelow": True, "text.color": INK, "xtick.color": MUTED, "ytick.color": INK,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.8, "xtick.major.size": 0,
    "ytick.major.size": 0, "grid.color": GRID, "grid.linewidth": 0.7,
    "legend.frameon": False, "legend.fontsize": 7.5, "svg.hashsalt": "yzm5110-practical",
    "figure.facecolor": "white", "savefig.facecolor": "white",
})


def load() -> dict:
    return json.loads((ROOT / "results/report_analysis/analysis.json").read_text("utf-8"))


def save(fig, name: str):
    path = OUT / f"{name}.svg"
    fig.savefig(path, bbox_inches="tight", pad_inches=0.04, dpi=220, metadata={"Date": None})
    text = "\n".join(line.rstrip() for line in path.read_text("utf-8").splitlines()) + "\n"
    path.write_bytes(text.encode("utf-8"))
    plt.close(fig)


def test_pages() -> dict[str, Image.Image]:
    """The three test pages displayed by the frozen notebook (reduced resolution)."""
    notebook = json.loads((ROOT / "notebooks/06_frozen_final_test.ipynb").read_text("utf-8"))
    pages = [out["data"]["image/png"] for cell in notebook["cells"]
             for out in cell.get("outputs", []) if "image/png" in out.get("data", {})]
    return {t: Image.open(io.BytesIO(base64.b64decode("".join(p)))).convert("RGB")
            for t, p in zip(TYPES, pages)}


# ---------- 1 documents ----------
def documents():
    pages = test_pages()
    boxes = {"invoice": [(328, 477, 260, 21), (328, 527, 260, 25)],
             "offer": [(330, 408, 268, 21), (330, 430, 268, 21)],
             "contract": [(0, 209, 599, 23), (0, 327, 599, 23)]}
    names = {"invoice": "Invoice (invoice_000017)", "offer": "Offer (offer_000019)",
             "contract": "Contract (contract_000002)"}
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.35))
    for ax, kind in zip(axes, TYPES):
        ax.imshow(pages[kind], interpolation="lanczos")
        for x, y, w, h in boxes[kind]:
            ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=OCR, lw=1.4))
        ax.set(xticks=[], yticks=[], title=names[kind])
        for side in ax.spines.values():
            side.set(visible=True, color="#c8cdd4")
    fig.tight_layout(w_pad=0.8)
    save(fig, "documents")


# ---------- 2 architecture ----------
def box(ax, x, y, w, h, title, body="", fill=PALE, edge="#aeb6c1"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.09",
                                fc=fill, ec=edge, lw=0.9))
    if body:
        ax.text(x + w / 2, y + h * 0.69, title, ha="center", va="center", fontsize=7.8, weight="bold")
        ax.text(x + w / 2, y + h * 0.31, body, ha="center", va="center", fontsize=6.7, color=MUTED,
                linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=7.8, weight="bold")


def arrow(ax, *points, color="#59636f"):
    for a, b in zip(points[:-2], points[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=1.1, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>", mutation_scale=8,
                                 shrinkA=0, shrinkB=0, lw=1.1, color=color))


def architecture():
    fig = plt.figure(figsize=(WIDTH, 3.6))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 13.8), ylim=(-0.6, 7.1))
    ax.axis("off")
    frozen, rules = "#e4effc", "#e2f6f1"
    for x, label in ((1.15, "INPUT"), (4.55, "READING"), (7.9, "ANSWER"), (11.95, "APPROVAL DECISION")):
        ax.text(x, 6.9, label, ha="center", fontsize=6.8, color=MUTED, weight="bold")
    box(ax, 0.1, 4.75, 2.1, 1.35, "Document image", "PNG, 2480 × 3508 px", "#ffffff")
    box(ax, 0.1, 2.55, 2.1, 1.1, "Question", "Turkish text", "#ffffff")
    box(ax, 6.55, 4.75, 2.7, 1.35, "Qwen2.5-VL-3B", "image + question\nweights frozen, NF4 4-bit", frozen, "#8db7ea")
    box(ax, 3.3, 2.45, 2.5, 1.3, "Tesseract 5.3.4", "PSM 3, 6 and 11\nTurkish model", frozen, "#8db7ea")
    box(ax, 6.55, 2.45, 2.7, 1.3, "Qwen2.5-VL-3B", "PSM 3 text + question\nsame weights", frozen, "#8db7ea")
    box(ax, 6.55, 0.35, 2.7, 1.3, "Field amount finder", "label from question,\nfirst amount per layout", rules, "#74cdb8")
    box(ax, 10.35, 5.05, 3.3, 1.0, "Format gate", "one valid Turkish amount?", rules, "#74cdb8")
    box(ax, 10.35, 2.7, 3.3, 1.15, "Consensus control", "do both answers give\nthe same amount?", rules, "#74cdb8")
    box(ax, 10.35, 0.35, 3.3, 1.35, "Multi-layout rule (proposed)", "PSM 11 + another layout agree?\nthen compare with the answer", "#c9efe6", "#2ba98c")
    arrow(ax, (2.2, 5.6), (6.55, 5.6))                           # image to VLM
    arrow(ax, (2.6, 5.6), (2.6, 3.35), (3.3, 3.35))              # image to OCR
    arrow(ax, (1.15, 3.65), (1.15, 4.3), (7.9, 4.3), (7.9, 4.75))  # question to image arm
    arrow(ax, (7.9, 4.3), (7.9, 3.75))                           # question to OCR arm
    arrow(ax, (1.15, 2.55), (1.15, 0.8), (6.55, 0.8))            # question to finder
    arrow(ax, (5.8, 3.1), (6.55, 3.1))                           # OCR text to LLM
    arrow(ax, (4.55, 2.45), (4.55, 1.25), (6.55, 1.25))          # layouts to finder
    arrow(ax, (9.25, 5.55), (10.35, 5.55))                       # answers share one bus
    ax.plot([9.25, 9.8], [3.1, 3.1], color="#59636f", lw=1.1)
    ax.plot([9.8, 9.8], [1.35, 5.55], color="#59636f", lw=1.1)
    arrow(ax, (9.8, 3.27), (10.35, 3.27))
    arrow(ax, (9.8, 1.35), (10.35, 1.35))
    arrow(ax, (9.25, 0.75), (10.35, 0.75))                       # OCR evidence to proposed rule
    ax.text(9.72, 4.3, "answers", fontsize=6.6, color=MUTED, rotation=90, ha="right", va="center")
    ax.text(9.8, 0.52, "evidence", fontsize=6.6, color=MUTED, ha="center", va="center")
    ax.legend(handles=[Patch(fc=frozen, ec="#8db7ea", label="Pretrained and frozen"),
                       Patch(fc=rules, ec="#74cdb8", label="Deterministic rule written for this project"),
                       ], loc="lower center", bbox_to_anchor=(0.5, -0.02), ncol=2)
    save(fig, "architecture")


# ---------- 3 protocol ----------
def protocol():
    stages = [("Smoke", "docs 1-2\n12 q", "Build baseline,\nfind OCR errors", "dev"),
              ("Fresh", "docs 3-4\n12 q", "First check of the\nmulti-layout rule", "dev"),
              ("Expanded", "docs 5-9\n30 q", "Ablation, probes,\nconsensus added", "dev"),
              ("Held-out test", "30 docs\n60 q", "One run, all\npolicies fixed", "test"),
              ("Explore A", "docs 10-14\n30 q", "Focused OCR\nprompt", "post"),
              ("Explore B", "docs 15-19\n30 q", "Guarded hybrid\nanswer", "post"),
              ("Explore C", "docs 20-24\n30 q", "Image\nenhancement", "post")]
    fills = {"dev": "#e4effc", "test": "#257de0", "post": "#eef0f3"}
    fig = plt.figure(figsize=(WIDTH, 1.75))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 14.1), ylim=(-0.1, 3.55))
    ax.axis("off")
    for i, (name, size, job, kind) in enumerate(stages):
        x = i * 2.03 + 0.05
        ax.add_patch(FancyBboxPatch((x, 0.55), 1.8, 2.2, boxstyle="round,pad=0,rounding_size=0.09",
                                    fc=fills[kind], ec="none"))
        main = "white" if kind == "test" else INK
        soft = "white" if kind == "test" else MUTED
        ax.text(x + 0.9, 2.42, name, ha="center", va="center", weight="bold", fontsize=7.8, color=main)
        ax.text(x + 0.9, 1.8, size, ha="center", va="center", fontsize=7.2, color=main)
        ax.text(x + 0.9, 1.0, job, ha="center", va="center", fontsize=6.6, color=soft)
        if i:
            arrow(ax, (x - 0.21, 1.65), (x - 0.02, 1.65))
    for x0, x1, label in ((0.05, 5.91, "Validation split: design"), (6.14, 7.94, "Test split"),
                          (8.17, 14.03, "Validation split: exploratory, after the test")):
        ax.plot([x0, x1], [3.0, 3.0], color="#aeb6c1", lw=0.9)
        ax.text((x0 + x1) / 2, 3.13, label, ha="center", fontsize=7.2, color=MUTED)
    ax.plot([6.02, 6.02], [0.3, 3.4], color=INK, lw=1.3, ls=(0, (4, 2)))
    ax.text(6.02, 0.05, "rules frozen", ha="center", fontsize=7, weight="bold")
    save(fig, "protocol")


# ---------- 4 accuracy ----------
def accuracy(a):
    acc, rule = a["accuracy"], a["post_hoc"]["rule_only_extractor_test"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 2.75), gridspec_kw={"width_ratios": [1, 1.12]})
    rows = [("Rule on PSM 3 text", rule["PSM 3"]["correct"], rule["PSM 3"]["accuracy_ci"], RULE),
            ("Rule on PSM 6 text", rule["PSM 6"]["correct"], rule["PSM 6"]["accuracy_ci"], RULE),
            ("Rule on PSM 11 text", rule["PSM 11"]["correct"], rule["PSM 11"]["accuracy_ci"], RULE),
            ("OCR text + question", acc["ocr"]["correct"], acc["ocr"]["document_bootstrap_ci"], OCR),
            ("Image + question", acc["image"]["correct"], acc["image"]["document_bootstrap_ci"], IMAGE)]
    for y, (name, k, ci, color) in enumerate(rows):
        left.barh(y, 100 * k / 60, height=0.56, color=color)
        left.plot([100 * ci[0], 100 * ci[1]], [y, y], color=INK, lw=1.1)
        for c in ci:
            left.plot([100 * c, 100 * c], [y - 0.12, y + 0.12], color=INK, lw=1.1)
        left.text(106, y, f"{k}/60", va="center", fontsize=7.8, weight="bold")
    left.set(yticks=range(5), yticklabels=[r[0] for r in rows], xlim=(0, 122), xticks=[0, 25, 50, 75, 100],
             xlabel="Strict amount accuracy (%), 95% CI", title="(a) All 60 test questions")
    left.grid(axis="x")
    left.axhline(2.5, color="#aeb6c1", lw=0.8)
    for y, (key, label) in enumerate(reversed(FIELDS)):
        o, i = acc["ocr"]["by_field"][key]["correct"], acc["image"]["by_field"][key]["correct"]
        right.plot([o, i], [y, y], color="#c3c9d1", lw=2.4, zorder=1, solid_capstyle="round")
        right.scatter([o], [y], s=52, color=OCR, zorder=3, ec="white", lw=1.2)
        right.scatter([i], [y], s=52, color=IMAGE, zorder=3, ec="white", lw=1.2)
        right.text(o - 0.45, y, str(o), ha="right", va="center", fontsize=7.6)
        right.text(i + 0.45, y, str(i), ha="left", va="center", fontsize=7.6)
    right.set(yticks=range(6), yticklabels=[f[1] for f in reversed(FIELDS)], xlim=(-0.6, 11.4), ylim=(-0.6, 5.6),
              xticks=range(0, 11, 2), xlabel="Correct answers out of 10", title="(b) By requested field")
    right.grid(axis="x")
    fig.legend(handles=[Patch(color=RULE, label="No language model"), Patch(color=OCR, label="OCR text + question"),
                        Patch(color=IMAGE, label="Image + question")],
               loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.03))
    fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=1.6)
    save(fig, "accuracy")


# ---------- 5 policies ----------
POLICY_ORDER = ["Always accept", "Format gate only", "Single-layout rule", "Multi-layout rule",
                "Prediction consensus"]


def policies(a):
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.6), sharey=True)
    for ax, arm, title in zip(axes, ("ocr", "image"),
                              ("(a) OCR-text answers: 35 correct, 25 wrong",
                               "(b) Image answers: 58 correct, 2 wrong")):
        for y, name in enumerate(reversed(POLICY_ORDER)):
            m = dict(a["policies_test"][arm][name])
            m["withheld_wrong"] = m["abstained_wrong"] + m["contradicted_wrong"]
            start = 0
            for key, _, color in OUTCOMES:
                v = m[key]
                if not v:
                    continue
                ax.barh(y, v, left=start, height=0.6, color=color, ec="white", lw=1.2,)
                if v >= 4:
                    dark = key in ("approved_correct", "contradicted_correct", "abstained_correct")
                    ax.text(start + v / 2, y, str(v), ha="center", va="center", fontsize=7.6, weight="bold",
                            color=INK if dark else "white")
                start += v
        ax.set(yticks=range(5), yticklabels=list(reversed(POLICY_ORDER)), xlim=(0, 60),
               xticks=range(0, 61, 10), xlabel="Test questions", title=title)
    axes[0].get_yticklabels()[1].set_fontweight("bold")
    fig.legend(handles=[Patch(fc=c, label=l) for _, l, c in OUTCOMES], loc="lower center", ncol=3, bbox_to_anchor=(0.55, -0.1))
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=1.4)
    save(fig, "policies")


# ---------- 6 risk-coverage ----------
def risk_coverage(a):
    short = {"Always accept": "Always accept", "Format gate only": "Format gate",
             "Single-layout rule": "Single-layout", "Multi-layout rule": "Multi-layout",
             "Prediction consensus": "Consensus"}
    offsets = {("ocr", "Always accept"): (-7, 7, "right"), ("ocr", "Format gate only"): (-8, 5, "right"),
               ("ocr", "Single-layout rule"): (8, 5, "left"), ("ocr", "Multi-layout rule"): (-7, 5, "right"),
               ("ocr", "Prediction consensus"): (7, 5, "left"), ("image", "Always accept"): (-1, 21, "center"),
               ("image", "Format gate only"): (-4, 14, "right"), ("image", "Single-layout rule"): (0, 45, "center"),
               ("image", "Multi-layout rule"): (-7, 5, "right"), ("image", "Prediction consensus"): (7, 5, "left")}
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.7), sharey=True)
    for ax, arm, color, title in zip(axes, ("ocr", "image"), (OCR, IMAGE),
                                     ("(a) OCR-text answers", "(b) Image answers")):
        for name in POLICY_ORDER:
            m = a["policies_test"][arm][name]
            x, y = 100 * m["coverage"], 100 * m["risk"]
            ax.plot([x, x], [100 * c for c in m["risk_ci"]], color=color, alpha=0.45, lw=1.4)
            ax.plot([100 * c for c in m["coverage_ci"]], [y, y], color=color, alpha=0.45, lw=1.4)
            proposed = name == "Multi-layout rule"
            ax.scatter([x], [y], s=62 if proposed else 46, marker="D" if proposed else "o", color=color,
                       ec="white", lw=1.2, zorder=4, clip_on=False)
            dx, dy, ha = offsets[arm, name]
            ax.annotate(short[name], (x, y), (dx, dy), textcoords="offset points", ha=ha, fontsize=7.4,
                        weight="bold" if proposed else "normal")
        ax.set(xlim=(18, 104), ylim=(-1.5, 58), xticks=range(20, 101, 20), yticks=range(0, 51, 10),
               xlabel="Coverage: answers approved (%)", title=title)
        ax.grid()
    axes[0].set_ylabel("Error among approved answers (%)")
    fig.tight_layout(w_pad=1.4)
    save(fig, "risk_coverage")


# ---------- 7 review cost ----------
def review_cost(a):
    ratios = np.linspace(1, 40, 200)
    styles = {"Always accept": ("#6f7a87", (0, (1, 1.2))), "Format gate only": ("#6a4ce2", "-"),
              "Single-layout rule": ("#ee7fac", (0, (4, 1.5))), "Multi-layout rule": ("#00b894", "-"),
              "Prediction consensus": ("#f2a600", (0, (6, 1.5, 1, 1.5)))}
    ends = {"ocr": {"Single-layout rule": (26, 4.95, "right"), "Multi-layout rule": (39, 1.7, "right"),
                    "Prediction consensus": (39, 0.75, "right"), "Format gate only": (21.6, 7.25, "left"),
                    "Always accept": (16, 7.25, "right")},
            "image": {"Single-layout rule": (39, 0.71, "right"), "Multi-layout rule": (39, 0.575, "right"),
                      "Prediction consensus": (39, 0.44, "right"), "Format gate only": (39, 0.055, "right"),
                      "Always accept": (12.3, 0.33, "left")}}
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.65))
    for ax, arm, top, title in zip(axes, ("ocr", "image"), (8, 0.85),
                                   ("(a) OCR-text answers", "(b) Image answers")):
        for name in POLICY_ORDER:
            m = a["post_hoc"]["review_cost_model"][arm][name]
            color, dash = styles[name]
            ax.plot(ratios, m["per_review"] + ratios * m["per_wrong_approval"], color=color, ls=dash, lw=2)
            x, y, ha = ends[arm][name]
            ax.text(x, y, name, fontsize=7.2, ha=ha,
                    weight="bold" if name == "Multi-layout rule" else "normal")
        ax.set(xlim=(1, 40), ylim=(0, top), title=title,
               xlabel="Cost of one wrong approval (in human reviews)")
        ax.grid()
    axes[0].set_ylabel("Expected cost per question\n(in human reviews)")
    fig.tight_layout(w_pad=1.6)
    save(fig, "review_cost")


# ---------- 8 lira sign ----------
def lira_sign(a):
    pages = test_pages()
    fig = plt.figure(figsize=(WIDTH, 2.75))
    grid = fig.add_gridspec(3, 2, width_ratios=[1.12, 1], hspace=0.28, wspace=0.34)
    examples = [("contract", (449, 213, 537, 231), "OCR arm answered:", "5889.097,49", "contract_000002, amount"),
                ("contract", (449, 331, 537, 349), "OCR arm answered:", "517.781,95", "contract_000002, penalty"),
                ("offer", (474, 410, 566, 428), "PSM 3 and 6 read:", "514.041.733,18", "offer_000019, subtotal")]
    for i, (kind, crop, who, read, where) in enumerate(examples):
        ax = fig.add_subplot(grid[i, 0])
        ax.axis("off")
        picture = pages[kind].crop(crop)
        picture = picture.resize((picture.width * 10, picture.height * 10), Image.Resampling.LANCZOS)
        ax.set(xlim=(0, 10), ylim=(0, 2.2))
        ax.imshow(picture, extent=(0, 5.1, 0.35, 1.72), aspect="auto", interpolation="lanczos")
        ax.add_patch(Rectangle((0, 0.35), 5.1, 1.37, fill=False, ec="#c8cdd4", lw=0.8))
        ax.text(0, 1.88, where, fontsize=6.9, color=MUTED)
        ax.text(5.45, 1.42, who, fontsize=7, color=MUTED, va="center")
        head = ax.text(5.45, 0.72, read[0], fontsize=12, weight="bold", color="#dc3c3d", va="center")
        ax.annotate(read[1:], xy=(1, 0.5), xycoords=head, xytext=(0.6, 0), textcoords="offset points",
                    va="center", fontsize=12, weight="bold")
        if i == 0:
            ax.set_title("(a) Printed amount and what was read", pad=9)
    ax = fig.add_subplot(grid[:, 1])
    parts = [("letter or symbol", "Letter or symbol", "#cdd3da"), ("dropped", "Dropped", "#8f99a6"),
             ("digit", "Digit (5, 4 or 1)", "#dc3c3d"), ("amount digits altered", "Other digits altered", "#f2a600")]
    for y, kind in enumerate(reversed(TYPES)):
        counts = a["post_hoc"]["lira_sign"]["by_type"][kind]
        total, start = sum(counts.values()), 0
        for key, _, color in parts:
            share = 100 * counts[key] / total
            if share:
                ax.barh(y, share, left=start, height=0.52, color=color, ec="white", lw=1.2)
                if share > 8:
                    ax.text(start + share / 2, y, str(counts[key]), ha="center", va="center", fontsize=7.8,
                            weight="bold", color="white" if key == "digit" else INK)
            start += share
        ax.text(101.5, y, f"n = {total}", va="center", fontsize=7.4, color=MUTED)
    ax.set(yticks=range(3), yticklabels=[t.capitalize() for t in reversed(TYPES)], xlim=(0, 118),
           xticks=[0, 25, 50, 75, 100], xlabel="Share of OCR evidence readings (%)",
           title="(b) What OCR wrote for the ₺ sign")
    ax.legend(handles=[Patch(fc=c, label=l) for _, l, c in parts], loc="upper center",
              bbox_to_anchor=(0.44, -0.2), ncol=2, columnspacing=1.2)
    save(fig, "lira_sign")


# ---------- 9 errors and layout correlation ----------
def errors_and_correlation(a):
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 2.5), gridspec_kw={"width_ratios": [1.15, 1]})
    kinds = [("spurious leading digit", "Spurious leading digit", "#dc3c3d"),
             ("first digit replaced", "First digit replaced", "#f2a600"),
             ("other wrong value", "Other wrong value", "#6f7a87"),
             ("separator format only", "Separator format only", "#cdd3da")]
    for y, kind in enumerate(reversed(TYPES)):
        start = 0
        for key, _, color in kinds:
            v = a["post_hoc"]["error_types_test"]["ocr"][kind].get(key, 0)
            if v:
                left.barh(y, v, left=start, height=0.52, color=color, ec="white", lw=1.2)
                left.text(start + v / 2, y, str(v), ha="center", va="center", fontsize=7.8, weight="bold",
                          color="white" if color in ("#dc3c3d", "#6f7a87") else INK)
                start += v
    left.set(yticks=range(3), yticklabels=[t.capitalize() for t in reversed(TYPES)], xlim=(0, 15),
             xticks=range(0, 16, 5), xlabel="Wrong OCR-arm answers (20 questions per type)",
             title="(a) Why 25 OCR-arm answers were wrong")
    left.legend(handles=[Patch(fc=c, label=l) for _, l, c in kinds], loc="upper center",
                bbox_to_anchor=(0.45, -0.24), ncol=2, columnspacing=1.2)
    c = a["post_hoc"]["layout_error_correlation_test"]
    rows = [("PSM 3 and 6", c["pairs"]["3-6"]["both_wrong"], c["pairs"]["3-6"]["expected_if_independent"]),
            ("PSM 3 and 11", c["pairs"]["3-11"]["both_wrong"], c["pairs"]["3-11"]["expected_if_independent"]),
            ("PSM 6 and 11", c["pairs"]["6-11"]["both_wrong"], c["pairs"]["6-11"]["expected_if_independent"]),
            ("All three", c["all_three_wrong"], c["all_three_expected_if_independent"])]
    for y, (_, seen, expected) in enumerate(reversed(rows)):
        right.barh(y + 0.19, seen, height=0.34, color="#257de0")
        right.barh(y - 0.19, expected, height=0.34, color="#cdd3da")
        right.text(seen + 0.25, y + 0.19, str(seen), va="center", fontsize=7.6, weight="bold")
        right.text(expected + 0.25, y - 0.19, f"{expected:.1f}", va="center", fontsize=7.6)
    right.set(yticks=range(4), yticklabels=[r[0] for r in reversed(rows)], xlim=(0, 15), xticks=range(0, 16, 5),
              xlabel=f"Questions where all listed layouts are wrong (n = {c['questions_with_all_layouts']})",
              title="(b) OCR layouts fail together")
    right.legend(handles=[Patch(fc="#257de0", label="Observed"), Patch(fc="#cdd3da", label="If independent")],
                 loc="upper center", bbox_to_anchor=(0.45, -0.24), ncol=2)
    fig.tight_layout(w_pad=1.6)
    save(fig, "errors_correlation")


# ---------- 10 evidence state ----------
def evidence_state(a):
    states = [("agreed, correct", "Agreed on the\nright amount"), ("agreed, wrong", "Agreed on a\nwrong amount"),
              ("layouts disagree", "Layouts\ndisagree"), ("not corroborated", "Too few\nlayouts found it"),
              ("label never matched", "Label never\nmatched")]
    data = np.array([[a["post_hoc"]["evidence_state_test"][f].get(s, 0) for s, _ in states] for f, _ in FIELDS])
    fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
    ramp = matplotlib.colors.LinearSegmentedColormap.from_list(
        "blue", ["#ffffff", "#cce3fd", "#6aabf1", "#257de0", "#0f4a96"])
    ax.imshow(data, cmap=ramp, vmin=0, vmax=10, aspect="auto")
    for y in range(data.shape[0]):
        for x in range(data.shape[1]):
            if data[y, x]:
                ax.text(x, y, data[y, x], ha="center", va="center", weight="bold", fontsize=8.5,
                        color="white" if data[y, x] >= 5 else INK)
    ax.set_xticks(range(5), [f"{label}\n({data[:, i].sum()} of 60)" for i, (_, label) in enumerate(states)],
                  color=INK, fontsize=7.4)
    ax.set_yticks(range(6), [f[1] for f in FIELDS])
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(-0.5, 5), minor=True)
    ax.set_yticks(np.arange(-0.5, 6), minor=True)
    ax.grid(which="minor", color="#d9dde3", lw=0.8)
    ax.tick_params(which="minor", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    save(fig, "evidence_state")


# ---------- 11 cohorts ----------
def cohorts(a):
    rows = a["cohorts"]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.85))
    for i, r in enumerate(reversed(rows)):
        if r["cohort"] == "Held-out test":
            ax.axhspan(i - 0.5, i + 0.5, color="#eef4fc", zorder=0)
        for key, color, dy in (("image", IMAGE, 0.17), ("ocr", OCR, -0.17)):
            if key not in r:
                continue
            ax.plot([100 * v for v in r[f"{key}_ci"]], [i + dy] * 2, color=color, lw=1.6, alpha=0.6)
            ax.scatter([100 * r[key] / r["n"]], [i + dy], s=44, color=color, ec="white", lw=1.1, zorder=3)
            ax.text(103, i + dy, f"{r[key]}/{r['n']}", va="center", fontsize=7.3)
    ax.set(yticks=range(len(rows)), yticklabels=[r["cohort"] for r in reversed(rows)], xlim=(0, 112),
           ylim=(-0.5, len(rows) - 0.5), xticks=range(0, 101, 20), xlabel="Strict amount accuracy (%), 95% Wilson interval")
    ax.grid(axis="x")
    ax.legend(handles=[Patch(color=IMAGE, label="Image + question"), Patch(color=OCR, label="OCR text + question")],
              loc="lower left", bbox_to_anchor=(0.0, 0.0))
    save(fig, "cohorts")


# ---------- 12 latency and quality ----------
def latency(a):
    lat = a["latency"]
    names = ["Image arm, format gate", "OCR arm, format gate", "Image arm + consensus",
             "Image arm + multi-layout rule"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 2.55), gridspec_kw={"width_ratios": [1.25, 1]})
    colors = [IMAGE, OCR, "#aab2bd"]
    for y, name in enumerate(reversed(names)):
        start = 0
        for value, color in zip(lat["seconds_per_question"][name], colors):
            if value:
                left.barh(y, value, left=start, height=0.52, color=color, ec="white", lw=1.2)
                start += value
        left.text(start + 0.08, y, f"{start:.1f} s", va="center", fontsize=7.8, weight="bold")
    left.set(yticks=range(4), yticklabels=list(reversed(names)), xlim=(0, 5.8), xlabel="Mean seconds per question",
             title="(a) Where the time goes")
    left.grid(axis="x")
    left.legend(handles=[Patch(color=c, label=l) for c, l in zip(colors, ("Qwen, image", "Qwen, OCR text", "Tesseract"))],
                loc="upper center", bbox_to_anchor=(0.3, -0.24), ncol=3, columnspacing=1.1, handlelength=1.3)
    test = a["policies_test"]
    points = [("Image, gate", names[0], test["image"]["Format gate only"], IMAGE, (8, -3, "left")),
              ("OCR, gate", names[1], test["ocr"]["Format gate only"], OCR, (-7, 6, "right")),
              ("Consensus", names[2], test["image"]["Prediction consensus"], "#6a4ce2", (-3, 9, "center")),
              ("Multi-layout", names[3], test["image"]["Multi-layout rule"], RULE, (0, -14, "center"))]
    for label, name, m, color, (dx, dy, ha) in points:
        x = sum(lat["seconds_per_question"][name])
        y = m["approved_correct"] - m["approved_wrong"]
        right.scatter([x], [y], s=60, color=color, ec="white", lw=1.2, zorder=3)
        right.annotate(label, (x, y), (dx, dy), textcoords="offset points", ha=ha, fontsize=7.4)
    right.set(xlim=(0, 5.8), ylim=(0, 64), yticks=range(0, 61, 20), xlabel="Mean seconds per question",
              ylabel="Correct minus wrong approvals", title="(b) Value against time")
    right.grid()
    fig.tight_layout(w_pad=1.6)
    save(fig, "latency")


# ---------- 13 exploratory ----------
def exploratory(a):
    rows = a["exploratory"]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.2))
    for y, r in enumerate(reversed(rows)):
        ax.barh(y, r["wins"], height=0.52, color=IMAGE)
        ax.barh(y, -r["losses"], height=0.52, color="#dc3c3d")
        if r["wins"]:
            ax.text(r["wins"] + 0.12, y, f"+{r['wins']}", va="center", fontsize=7.8, weight="bold")
        ax.text(-r["losses"] - 0.12, y, f"\N{MINUS SIGN}{r['losses']}" if r["losses"] else "0", va="center",
                ha="right", fontsize=7.8, weight="bold")
        ax.text(6.6, y, f"{r['before']} \N{RIGHTWARDS ARROW} {r['after']} of 30", va="center", fontsize=7.6)
        ax.text(9.3, y, f"p = {r['exact_p']:.2f}", va="center", fontsize=7.6, color=MUTED)
    ax.axvline(0, color=INK, lw=0.9)
    ax.set(yticks=range(len(rows)), yticklabels=[f"{r['cohort']}: {r['comparison']}" for r in reversed(rows)],
           xlim=(-5.5, 10.6), xticks=[-4, -2, 0, 2, 4], xticklabels=["4", "2", "0", "2", "4"])
    ax.set_xlabel("Questions broken (left) and fixed (right)", x=0.345)
    save(fig, "exploratory")


def build_all():
    a = load()
    documents(); architecture(); protocol()
    for draw in (accuracy, policies, risk_coverage, review_cost, lira_sign, errors_and_correlation,
                 evidence_state, cohorts, latency, exploratory):
        draw(a)
    return sorted(p.name for p in OUT.glob("*.svg"))


if __name__ == "__main__":
    print("\n".join(build_all()))
