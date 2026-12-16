"""Evaluate prediction agreement as a simple abstention control."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.consensus import verify_consensus


def evaluate(input_csv: Path):
    grouped = defaultdict(dict)
    with input_csv.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = (row["document_id"], row["field"], row["question"])
            grouped[key][row["mode"]] = row
    decisions = []
    for key, arms in grouped.items():
        if set(arms) != {"ocr", "image"}:
            raise ValueError(f"Missing paired prediction for {key}")
        result = verify_consensus(arms["ocr"]["prediction"], arms["image"]["prediction"])
        for mode in ("ocr", "image"):
            row = arms[mode]
            decisions.append({
                "document_id": row["document_id"],
                "document_type": row["document_type"],
                "field": row["field"],
                "mode": mode,
                "correct": int(row["correct"]),
                "decision": result["decision"],
                "reason": result["reason"],
            })
    summary = {}
    for mode in ("ocr", "image"):
        selected = [row for row in decisions if row["mode"] == mode]
        accepted = [row for row in selected if row["decision"] == "supported"]
        summary[mode] = {
            "n": len(selected),
            "baseline_amount_accuracy": sum(row["correct"] for row in selected) / len(selected),
            "coverage": len(accepted) / len(selected),
            "accepted_accuracy": (sum(row["correct"] for row in accepted) / len(accepted)) if accepted else None,
            "supported": len(accepted),
            "abstained": len(selected) - len(accepted),
        }
    return decisions, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    decisions, summary = evaluate(args.input_csv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "consensus_decisions.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(decisions[0]))
        writer.writeheader()
        writer.writerows(decisions)
    (args.output_dir / "consensus_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
