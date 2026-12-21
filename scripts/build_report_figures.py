"""Recreate report figures from committed result summaries."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "practical_report"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "svg.hashsalt": "yzm5110-practical",
                     "axes.spines.top": False, "axes.spines.right": False})


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save_svg(fig, name):
    path = OUT / name
    fig.savefig(path, bbox_inches="tight", metadata={"Date": None})
    content = path.read_text(encoding="utf-8")
    normalized = "\n".join(line.rstrip() for line in content.splitlines()) + "\n"
    path.write_bytes(normalized.encode("utf-8"))


def architecture():
    fig, ax = plt.subplots(figsize=(11, 3.0))
    fig.patch.set_facecolor("white")
    ax.set(xlim=(0, 11), ylim=(0, 3))
    ax.axis("off")
    boxes = [
        (0.2, 1.15, 1.35, 0.7, "Document\nimage", "#dcecf7"),
        (2.15, 2.0, 2.25, 0.68, "Qwen image + question", "#d8eadf"),
        (2.15, 0.38, 2.25, 0.68, "Tesseract PSM 3/6/11", "#fce8d2"),
        (5.2, 0.38, 2.25, 0.68, "Qwen OCR + question", "#d8eadf"),
        (5.2, 2.0, 2.25, 0.68, "Image answer", "#d8eadf"),
        (8.3, 1.15, 2.35, 0.7, "Evidence decision\nor abstention", "#eadff4"),
    ]
    for x, y, w, h, label, color in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                    linewidth=1, edgecolor="#537084", facecolor=color))
        ax.text(x + w/2, y + h/2, label, ha="center", va="center", fontsize=9)
    arrows = [((1.55, 1.6), (2.15, 2.3)), ((1.55, 1.35), (2.15, 0.72)),
              ((4.4, 0.72), (5.2, 0.72)), ((4.4, 2.34), (5.2, 2.34)),
              ((7.45, 2.34), (8.3, 1.65)), ((7.45, 0.72), (8.3, 1.35))]
    for start, end in arrows:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                     linewidth=1.3, color="#415c6f"))
    ax.text(0.2, 0.12, "Question text enters both Qwen paths and the evidence rule. Model weights remain frozen.",
            color="#435866", fontsize=8)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "architecture.png", dpi=200, bbox_inches="tight")
    save_svg(fig, "architecture.svg")
    plt.close(fig)


def final_test():
    data = read("results/final_test/verification_v2_summary.json")
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), gridspec_kw={"width_ratios": [0.8, 1.7]})
    fig.patch.set_facecolor("white")
    arms = ["OCR text", "Image"]
    raw = [round(data["summary"][k]["baseline_amount_accuracy"] * 60) for k in ("ocr", "image")]
    bars = axes[0].bar(arms, raw, color=["#dc8f52", "#4386a7"], width=0.55)
    axes[0].set_ylim(0, 66)
    axes[0].set_ylabel("Correct amount answers / 60")
    axes[0].set_title("Raw answers")
    for bar, count in zip(bars, raw):
        axes[0].text(bar.get_x() + bar.get_width()/2, count + 1, f"{count}/60",
                     ha="center", fontweight="bold")
    methods = [("Single OCR", "single_layout_ablation"),
               ("Multi OCR", "summary"), ("Consensus", "prediction_consensus")]
    labels = []
    good, bad = [], []
    for arm in ("ocr", "image"):
        for label, key in methods:
            v = data[key][arm]
            approved = round(v["coverage"] * v["n"])
            correct = round(v["accepted_accuracy"] * approved)
            labels.append(f"{arm.upper()}\n{label}")
            good.append(correct)
            bad.append(approved - correct)
    x = list(range(len(labels)))
    axes[1].bar(x, good, color="#4a9671", label="Correct approved")
    axes[1].bar(x, bad, bottom=good, color="#cf6965", label="Wrong approved")
    axes[1].set_xticks(x, labels, fontsize=7.8)
    axes[1].set_ylim(0, 44)
    axes[1].set_ylabel("Approved answers / 60")
    axes[1].set_title("Selective approval on held-out test")
    axes[1].legend(frameon=False, loc="upper left", fontsize=8)
    for i, (g, b) in enumerate(zip(good, bad)):
        axes[1].text(i, g+b+0.7, str(g+b), ha="center", fontsize=8)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(OUT / "final_test.png", dpi=200, bbox_inches="tight")
    save_svg(fig, "final_test.svg")
    plt.close(fig)


def exploratory():
    a = read("results/ocr_improvement_validation/summary.json")
    b = read("results/ocr_hybrid_validation/summary.json")
    c = read("results/ocr_preprocessing_validation/summary.json")
    cohorts = [
        ("Focused input\nvalidation A", [("Original", a["baseline_correct"]),
                                          ("Focused", a["focused_correct"])]),
        ("Hybrid rule\nvalidation B", [("Original", b["correct"]["baseline"]),
                                       ("Focused", b["correct"]["focused"]),
                                       ("Hybrid", b["correct"]["hybrid"])]),
        ("Preprocessing\nvalidation C", [("Original image", c["correct"]["original_hybrid_correct"]),
                                         ("Enhanced image", c["correct"]["enhanced_hybrid_correct"])]),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.25), sharey=True)
    fig.patch.set_facecolor("white")
    colors = ["#697e8b", "#e0a262", "#4a9671"]
    for ax, (title, values) in zip(axes, cohorts):
        bars = ax.bar(range(len(values)), [v for _, v in values],
                      color=colors[:len(values)], width=0.6)
        ax.set_xticks(range(len(values)), [name for name, _ in values], fontsize=8)
        ax.set_ylim(0, 32)
        ax.set_title(title, fontsize=10)
        for bar, (_, value) in zip(bars, values):
            ax.text(bar.get_x()+bar.get_width()/2, value+0.5, f"{value}/30",
                    ha="center", fontsize=8, fontweight="bold")
    axes[0].set_ylabel("Correct amount answers / 30")
    fig.text(0.5, 0.0, "A, B and C use different validation documents. Do not compare bar heights across panels.",
             ha="center", fontsize=8, color="#4b5c67")
    fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=1.5)
    fig.savefig(OUT / "exploratory_ocr.png", dpi=200, bbox_inches="tight")
    save_svg(fig, "exploratory_ocr.svg")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    final_test()
    exploratory()
    print(f"Created three figures in {OUT}")

