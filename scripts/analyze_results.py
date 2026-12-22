"""Recompute every number used in the report from the committed prediction rows.

No model, GPU, OCR engine or network is needed. The frozen test outputs are only
read, never changed. Analyses that were designed after the test was opened are
stored under the key "post_hoc" or named so in the report.

Run: python scripts/analyze_results.py
"""
from __future__ import annotations

import json
import math
import re
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.consensus import verify_consensus  # noqa: E402
from src.metrics import numeric_value  # noqa: E402
from src.verification import _fold  # noqa: E402

RESULTS = ROOT / "results"
OUT = RESULTS / "report_analysis"
SEED = 42
RESAMPLES = 10_000
TYPES = ("invoice", "offer", "contract")
PSMS = ("3", "6", "11")
FROZEN_RULE_COHORTS = {
    "fresh": "verification_v2_fresh",
    "expanded": "expanded_validation",
    "test": "final_test",
}


# ---------- statistics ----------
def wilson(k: int, n: int, z: float = 1.959964) -> list[float]:
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [max(0.0, centre - half), min(1.0, centre + half)]


def exact_sign_p(wins: int, losses: int) -> float:
    """Two-sided exact McNemar / sign test on discordant pairs."""
    n = wins + losses
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def zero_error_upper(n: int, alpha: float = 0.05) -> float:
    """Exact two-sided upper bound on an error rate after 0 errors in n trials."""
    return 1 - (alpha / 2) ** (1 / n)


def bootstrap_counts(frame: pd.DataFrame, columns: list[str], statistic) -> list[float]:
    """95% percentile interval; resamples whole documents within document type."""
    rng = np.random.default_rng(SEED)
    sums = frame.groupby(["document_type", "document_id"])[columns].sum()
    blocks = [g.to_numpy(float) for _, g in sums.groupby(level=0)]
    totals = np.zeros((RESAMPLES, len(columns)))
    for block in blocks:
        picks = rng.integers(0, len(block), (RESAMPLES, len(block)))
        totals += block[picks].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        values = statistic(totals)
    values = values[np.isfinite(values)]
    return [float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))]


# ---------- loading ----------
def digits(text: str) -> str:
    tokens = re.findall(r"\d[\d.,]*", str(text or ""))
    return re.sub(r"\D", "", max(tokens, key=len)) if tokens else ""


def load_cohort(name: str) -> pd.DataFrame:
    """One row per question with both arms and the three OCR evidence values."""
    raw = pd.read_csv(RESULTS / FROZEN_RULE_COHORTS[name] / "verification_v2_predictions.csv")
    keys = ["document_id", "document_type", "field"]
    arms = []
    for mode in ("ocr", "image"):
        part = raw[raw["mode"] == mode].copy()
        part = part.rename(columns={c: f"{mode}_{c}" for c in
                                    ("prediction", "correct", "decision", "reason")})
        arms.append(part)
    wide = arms[0][keys + ["question", "reference", "sources_json", "evidence_amount",
                           "ocr_prediction", "ocr_correct", "ocr_decision", "ocr_reason"]].merge(
        arms[1][keys + ["image_prediction", "image_correct", "image_decision", "image_reason"]],
        on=keys, validate="one_to_one")
    sources = wide.pop("sources_json").map(json.loads)
    for psm in PSMS:
        wide[f"psm{psm}_status"] = [s[psm]["status"] for s in sources]
        wide[f"psm{psm}_amount"] = [s[psm]["amount"] for s in sources]
        wide[f"psm{psm}_span"] = [s[psm]["span"] for s in sources]
        wide[f"psm{psm}_correct"] = [
            int(a is not None and Decimal(a) == numeric_value(r))
            for a, r in zip(wide[f"psm{psm}_amount"], wide["reference"])]
    for mode in ("ocr", "image"):
        wide[f"{mode}_parses"] = wide[f"{mode}_prediction"].map(
            lambda p: int(numeric_value(p) is not None))
        wide[f"{mode}_digits_match"] = [  # correct, or wrong only in its separators
            int(c or digits(p) == digits(r)) for p, r, c in
            zip(wide[f"{mode}_prediction"], wide["reference"], wide[f"{mode}_correct"])]
    wide["consensus"] = [verify_consensus(o, i)["decision"] for o, i in
                         zip(wide["ocr_prediction"], wide["image_prediction"])]
    single = RESULTS / FROZEN_RULE_COHORTS[name] / "single_layout_ablation.csv"
    if single.exists():
        rows = pd.read_csv(single)
        for mode in ("ocr", "image"):
            part = rows[rows["mode"] == mode].reset_index(drop=True)
            assert list(part["document_id"]) == list(wide["document_id"])
            assert list(part["correct"]) == list(wide[f"{mode}_correct"])
            wide[f"{mode}_single"] = part["decision"].to_numpy()
    wide.insert(0, "cohort", name)
    return wide


# ---------- classification ----------
def error_type(reference: str, prediction: str, correct: int) -> str:
    if correct:
        return "correct"
    ref, pred = digits(reference), digits(prediction)
    if ref == pred:
        return "separator format only"
    if len(pred) == len(ref) + 1 and sum(a != b for a, b in zip(pred[1:], ref)) <= 1:
        return "spurious leading digit"
    if len(pred) == len(ref) and pred[0] != ref[0] and pred[1:] == ref[1:]:
        return "first digit replaced"
    return "other wrong value"


def lira_reading(reference: str, span: str) -> str:
    """What OCR wrote in the position of the printed lira sign."""
    amount = reference.replace("₺", "")
    at = span.find(amount)
    if at < 0:
        return "amount digits altered"
    before = span[:at]
    if not before or before[-1].isspace():
        return "dropped"
    return "digit" if before[-1].isdigit() else "letter or symbol"


def evidence_state(row) -> str:
    found = {p: row[f"psm{p}_amount"] for p in PSMS if row[f"psm{p}_status"] == "found"}
    if row["field"] == "total_discount" and not found:
        return "label never matched"
    if len(set(found.values())) > 1:
        return "layouts disagree"
    if "11" not in found or len(found) < 2:
        return "not corroborated"
    return "agreed, correct" if row["psm11_correct"] else "agreed, wrong"


def policy_decisions(frame: pd.DataFrame, arm: str) -> dict[str, pd.Series]:
    gate = frame[f"{arm}_parses"].map({1: "supported", 0: "insufficient_evidence"})
    result = {
        "Always accept": pd.Series("supported", index=frame.index),
        "Format gate only": gate,
        "Multi-layout rule": frame[f"{arm}_decision"],
        "Prediction consensus": frame["consensus"],
    }
    if f"{arm}_single" in frame:
        result["Single-layout rule"] = frame[f"{arm}_single"]
    return result


def policy_metrics(frame: pd.DataFrame, arm: str, decision: pd.Series) -> dict:
    correct = frame[f"{arm}_correct"].astype(bool)
    approved = decision.eq("supported")
    contradicted = decision.eq("contradicted")
    work = frame[["document_type", "document_id"]].copy()
    work["n"] = 1
    work["approved"] = approved.astype(int)
    work["wrong_approved"] = (approved & ~correct).astype(int)
    n, k = len(frame), int(approved.sum())
    wrong = int((approved & ~correct).sum())
    return {
        "n": n, "approved": k,
        "approved_correct": k - wrong, "approved_wrong": wrong,
        "contradicted_correct": int((contradicted & correct).sum()),
        "contradicted_wrong": int((contradicted & ~correct).sum()),
        "abstained_correct": int((~approved & ~contradicted & correct).sum()),
        "abstained_wrong": int((~approved & ~contradicted & ~correct).sum()),
        "coverage": k / n,
        "coverage_ci": bootstrap_counts(work, ["approved", "n"], lambda t: t[:, 0] / t[:, 1]),
        "risk": wrong / k if k else None,
        "risk_ci": ([0.0, zero_error_upper(k)] if wrong == 0 else
                    bootstrap_counts(work, ["wrong_approved", "approved"],
                                     lambda t: t[:, 0] / t[:, 1])) if k else None,
        "risk_ci_method": "exact zero-error bound" if wrong == 0 else "document bootstrap",
        "review_workload": (n - k) / n,
    }


# ---------- report sections ----------
def accuracy_section(test: pd.DataFrame) -> dict:
    result = {}
    for arm in ("ocr", "image"):
        k = int(test[f"{arm}_correct"].sum())
        work = test.assign(n=1)
        result[arm] = {
            "correct": k, "n": len(test), "accuracy": k / len(test),
            "document_bootstrap_ci": bootstrap_counts(
                work, [f"{arm}_correct", "n"], lambda t: t[:, 0] / t[:, 1]),
            "digit_sequence_correct_post_hoc": int(test[f"{arm}_digits_match"].sum()),
            "by_type": {t: {"correct": int(g[f"{arm}_correct"].sum()), "n": len(g),
                            "wilson": wilson(int(g[f"{arm}_correct"].sum()), len(g))}
                        for t, g in test.groupby("document_type")},
            "by_field": {f: {"correct": int(g[f"{arm}_correct"].sum()), "n": len(g)}
                         for f, g in test.groupby("field")},
        }
    both = (test["ocr_correct"] == 1) & (test["image_correct"] == 1)
    image_only = (test["ocr_correct"] == 0) & (test["image_correct"] == 1)
    ocr_only = (test["ocr_correct"] == 1) & (test["image_correct"] == 0)
    diff = test.assign(d=test["image_correct"] - test["ocr_correct"], n=1)
    per_doc = diff.groupby("document_id")["d"].sum()
    result["paired"] = {
        "both_correct": int(both.sum()), "image_only": int(image_only.sum()),
        "ocr_only": int(ocr_only.sum()),
        "both_wrong": int((~both & ~image_only & ~ocr_only).sum()),
        "difference": float(diff["d"].mean()),
        "difference_ci": bootstrap_counts(diff, ["d", "n"], lambda t: t[:, 0] / t[:, 1]),
        "question_level_exact_p": exact_sign_p(int(image_only.sum()), int(ocr_only.sum())),
        "documents_image_better": int((per_doc > 0).sum()),
        "documents_ocr_better": int((per_doc < 0).sum()),
        "documents_tied": int((per_doc == 0).sum()),
        "document_level_exact_p": exact_sign_p(int((per_doc > 0).sum()), int((per_doc < 0).sum())),
        "by_field": {f: {"both_correct": int((both & (test["field"] == f)).sum()),
                         "image_only": int((image_only & (test["field"] == f)).sum()),
                         "both_wrong": int((~both & ~image_only & (test["field"] == f)).sum())}
                     for f in test["field"].unique()},
    }
    return result


def extractor_section(frame: pd.DataFrame) -> dict:
    """A reference with no language model: label match plus regular expression."""
    result = {}
    for psm in PSMS:
        found = int(frame[f"psm{psm}_status"].eq("found").sum())
        right = int(frame[f"psm{psm}_correct"].sum())
        work = frame.assign(n=1)
        result[f"PSM {psm}"] = {
            "found": found, "correct": right, "n": len(frame),
            "accuracy_ci": bootstrap_counts(work, [f"psm{psm}_correct", "n"],
                                            lambda t: t[:, 0] / t[:, 1]),
            "by_type": {t: int(g[f"psm{psm}_correct"].sum())
                        for t, g in frame.groupby("document_type")}}
    states = frame.apply(evidence_state, axis=1)
    result["agreed"] = {"n": int(states.str.startswith("agreed").sum()),
                        "correct": int(states.eq("agreed, correct").sum())}
    return result


def correlation_section(frame: pd.DataFrame) -> dict:
    """Do the three layouts fail together more often than independent readers would?"""
    full = frame[(frame[[f"psm{p}_status" for p in PSMS]] == "found").all(axis=1)]
    wrong = {p: 1 - full[f"psm{p}_correct"].to_numpy() for p in PSMS}
    n = len(full)
    rates = {p: float(w.mean()) for p, w in wrong.items()}
    pairs = {}
    for a, b in (("3", "6"), ("3", "11"), ("6", "11")):
        both = int((wrong[a] & wrong[b]).sum())
        pairs[f"{a}-{b}"] = {
            "both_wrong": both, "a_wrong": int(wrong[a].sum()), "b_wrong": int(wrong[b].sum()),
            "expected_if_independent": n * rates[a] * rates[b],
            "phi": float(np.corrcoef(wrong[a], wrong[b])[0, 1])}
    return {"questions_with_all_layouts": n,
            "wrong": {p: int(w.sum()) for p, w in wrong.items()},
            "all_three_wrong": int((wrong["3"] & wrong["6"] & wrong["11"]).sum()),
            "all_three_expected_if_independent": n * rates["3"] * rates["6"] * rates["11"],
            "pairs": pairs}


def agreed_evidence_section(frames: dict[str, pd.DataFrame]) -> list[dict]:
    """How often is an amount right when PSM 11 and another layout agree on it?"""
    rows = []
    for name, frame in frames.items():
        states = frame["evidence_state"]
        rows.append({"cohort": name, "agreed": int(states.str.startswith("agreed").sum()),
                     "correct": int(states.eq("agreed, correct").sum())})
    b = pd.read_csv(RESULTS / "ocr_hybrid_validation/paired_predictions.csv")
    c = pd.read_csv(RESULTS / "ocr_preprocessing_validation/paired_predictions.csv")
    for name, path, correct in (("exploratory B", b["hybrid_path"], b["hybrid_correct"]),
                                ("exploratory C", c["original_hybrid_path"],
                                 c["original_hybrid_correct"])):
        agreed = path.eq("agreed_ocr_candidate")
        rows.append({"cohort": name, "agreed": int(agreed.sum()),
                     "correct": int(correct[agreed].sum())})
    return rows


def pooled_image_section(by_cohort: dict) -> dict:
    """Image arm over the three cohorts that ran the same frozen rule (descriptive)."""
    pooled = {}
    for policy in ("Always accept", "Format gate only", "Multi-layout rule", "Prediction consensus"):
        cells = [by_cohort[c]["image"][policy] for c in FROZEN_RULE_COHORTS]
        pooled[policy] = {k: sum(m[k] for m in cells) for k in
                          ("n", "approved", "approved_wrong", "contradicted_correct",
                           "contradicted_wrong")}
    gate = pooled["Format gate only"]
    for policy in ("Multi-layout rule", "Prediction consensus"):
        m = pooled[policy]
        caught = gate["approved_wrong"] - m["approved_wrong"]
        extra = gate["approved"] - m["approved"]
        m["extra_reviews_versus_gate"] = extra
        m["wrong_approvals_avoided_versus_gate"] = caught
        m["break_even_cost_ratio"] = extra / caught if caught else None
    return pooled


def lira_section(frames: dict[str, pd.DataFrame]) -> dict:
    rows = []
    for name, frame in frames.items():
        for _, row in frame.iterrows():
            for psm in PSMS:
                if row[f"psm{psm}_status"] != "found":
                    continue
                span, amount = row[f"psm{psm}_span"], row["reference"].replace("₺", "")
                reading = lira_reading(row["reference"], span)
                at = span.find(amount)
                rows.append({"cohort": name, "document_type": row["document_type"],
                             "field": row["field"], "document_id": row["document_id"], "psm": psm,
                             "reading": reading,
                             "character": span[at - 1] if at > 0 else "",
                             "amount_correct": row[f"psm{psm}_correct"]})
    readings = pd.DataFrame(rows)
    readings.to_csv(OUT / "lira_sign_readings.csv", index=False, encoding="utf-8")
    table = (readings.groupby(["document_type", "reading"]).size().unstack(fill_value=0))
    digit = readings[readings["reading"] == "digit"]
    return {"readings": len(readings),
            "by_type": {t: {k: int(v) for k, v in table.loc[t].items()} for t in table.index},
            "digit_characters": {k: int(v) for k, v in digit["character"].value_counts().items()},
            "wrong_amounts": int((readings["amount_correct"] == 0).sum()),
            "wrong_amounts_with_digit_reading": int(
                ((readings["amount_correct"] == 0) & (readings["reading"] == "digit")).sum()),
            "correct_when_digit": int(digit["amount_correct"].sum())}


def verifier_failure_section(test: pd.DataFrame) -> dict:
    """Every wrong verifier decision, traced to its evidence amount."""
    rows = []
    for _, row in test.iterrows():
        for arm in ("ocr", "image"):
            decision, correct = row[f"{arm}_decision"], row[f"{arm}_correct"]
            if (decision == "supported" and not correct) or (decision == "contradicted" and correct):
                evidence = digits(f"{Decimal(str(row['psm11_amount'])):.2f}".replace(".", ","))
                reference = digits(row["reference"])
                rows.append({"document_id": row["document_id"], "field": row["field"], "arm": arm,
                             "reference": row["reference"],
                             "prediction": row[f"{arm}_prediction"],
                             "evidence_psm11": row["psm11_span"],
                             "error": "approved wrong answer" if decision == "supported"
                             else "contradicted correct answer",
                             "evidence_is_reference_plus_leading_digit":
                                 int(evidence[1:] == reference and len(evidence) == len(reference) + 1)})
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "verifier_wrong_decisions.csv", index=False, encoding="utf-8")
    return {"wrong_decisions": len(table),
            "caused_by_spurious_leading_digit": int(
                table["evidence_is_reference_plus_leading_digit"].sum()),
            "by_error": {k: int(v) for k, v in table["error"].value_counts().items()},
            "documents": sorted(table["document_id"].unique())}


def label_defect_section(frames: dict[str, pd.DataFrame]) -> dict:
    printed, expected = "Toplam İskonto", "toplam iskonto"
    asked = sum(int((f["field"] == "total_discount").sum()) for f in frames.values())
    found = sum(int((f.loc[f["field"] == "total_discount",
                          [f"psm{p}_status" for p in PSMS]] == "found").any(axis=1).sum())
                for f in frames.values())
    return {"printed_label": printed, "folded_label": ascii(_fold(printed)),
            "expected_label": expected,
            "printed_label_matches": expected in _fold(printed),
            "discount_questions": asked, "discount_questions_with_evidence": found}


def paired_policy_section(test: pd.DataFrame) -> list[dict]:
    """Discordant questions between two policies or readers on the same test questions."""
    ok = {arm: test[f"{arm}_correct"].eq(1) for arm in ("ocr", "image")}
    yes = lambda column: test[column].eq("supported")
    specs = [
        ("Correct image approvals", "single-layout", yes("image_single") & ok["image"],
         "multi-layout", yes("image_decision") & ok["image"]),
        ("Wrong OCR approvals", "single-layout", yes("ocr_single") & ~ok["ocr"],
         "multi-layout", yes("ocr_decision") & ~ok["ocr"]),
        ("Correct image approvals", "multi-layout", yes("image_decision") & ok["image"],
         "consensus", yes("consensus") & ok["image"]),
        ("Correct image approvals", "multi-layout", yes("image_decision") & ok["image"],
         "format gate", test["image_parses"].eq(1) & ok["image"]),
        ("Correct answers", "OCR text + question", ok["ocr"],
         "rule on PSM 11", test["psm11_correct"].eq(1)),
        ("Correct answers", "OCR text + question", ok["ocr"], "image + question", ok["image"])]
    return [{"quantity": q, "first": a, "second": b, "first_total": int(x.sum()),
             "second_total": int(y.sum()), "only_first": int((x & ~y).sum()),
             "only_second": int((~x & y).sum()),
             "exact_p": exact_sign_p(int((x & ~y).sum()), int((~x & y).sum()))}
            for q, a, x, b, y in specs]


def write_error_table(test: pd.DataFrame):
    """Appendix table with every wrong test answer, for the report."""
    names = {"vat_total": "VAT total", "payable_amount": "payable", "subtotal": "subtotal",
             "total_discount": "discount", "contract_amount": "amount", "penalty_amount": "penalty"}
    words = {"supported": "approved", "contradicted": "contradicted",
             "insufficient_evidence": "withheld"}
    lines = ["| Arm | Document | Field | Printed | Answered | Error type | Multi-layout rule |",
             "| --- | --- | --- | ---: | ---: | --- | --- |"]
    for arm, label in (("image", "Image"), ("ocr", "OCR")):
        for _, row in test[test[f"{arm}_correct"] == 0].iterrows():
            answer = re.findall(r"\d[\d.,]*", row[f"{arm}_prediction"])[-1].rstrip(".,")
            lines.append(f"| {label} | {row['document_id']} | {names[row['field']]} | "
                         f"{row['reference'][1:]} | {answer} | {row[f'{arm}_error_type']} | "
                         f"{words[row[f'{arm}_decision']]} |")
    (OUT / "test_errors.md").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def cost_section(policies: dict) -> dict:
    """Expected cost per question: one review costs 1, one wrong approval costs C."""
    ratios = [1, 2, 5, 10, 20, 50, 100]
    return {arm: {name: {"per_review": (m["n"] - m["approved"]) / m["n"],
                         "per_wrong_approval": m["approved_wrong"] / m["n"],
                         "at_ratio": {str(c): ((m["n"] - m["approved"]) + c * m["approved_wrong"]) / m["n"]
                                      for c in ratios}}
                  for name, m in group.items()} for arm, group in policies.items()}


def latency_section() -> dict:
    s = json.loads((RESULTS / "final_test" / "verification_v2_summary.json").read_text("utf-8"))
    per_answer = {"ocr": s["summary"]["ocr"]["mean_model_latency_s"],
                  "image": s["summary"]["image"]["mean_model_latency_s"]}
    ocr_three = s["mean_three_pass_ocr_s_per_document"]
    one_pass = ocr_three / 3  # not timed separately in the test run
    questions = 2
    pipelines = {
        "Image arm, format gate": [per_answer["image"], 0.0, 0.0],
        "OCR arm, format gate": [0.0, per_answer["ocr"], one_pass / questions],
        "Image arm + consensus": [per_answer["image"], per_answer["ocr"], one_pass / questions],
        "Image arm + multi-layout rule": [per_answer["image"], 0.0, ocr_three / questions],
    }
    smoke = pd.read_csv(RESULTS / "baseline_smoke" / "validation_predictions.csv")
    exploratory = pd.concat([
        pd.read_csv(RESULTS / "ocr_improvement_validation/paired_predictions.csv")["baseline_latency_s"],
        pd.read_csv(RESULTS / "ocr_hybrid_validation/paired_predictions.csv")["baseline_latency_s"],
        pd.read_csv(RESULTS / "ocr_preprocessing_validation/paired_predictions.csv")["original_baseline_latency_s"]])
    three_pass = {"final test": ocr_three}
    e = json.loads((RESULTS / "expanded_validation/verification_v2_summary.json").read_text("utf-8"))
    p = json.loads((RESULTS / "ocr_preprocessing_validation/summary.json").read_text("utf-8"))
    three_pass["expanded validation"] = e["mean_three_pass_ocr_s_per_document"]
    three_pass["preprocessing, original"] = p["ocr_seconds"]["original"] / p["documents"]
    three_pass["preprocessing, enhanced"] = p["ocr_seconds"]["enhanced"] / p["documents"]
    return {"components": ["Qwen, image input", "Qwen, OCR text input", "Tesseract"],
            "seconds_per_question": pipelines, "questions_per_document": questions,
            "single_pass_is_estimated_as_one_third": True,
            "mean_model_latency_s": per_answer,
            "three_pass_ocr_s_per_document": three_pass,
            "verifier_s_per_answer": s["mean_verifier_s_per_answer"],
            "peak_gpu_memory_gb": s["peak_gpu_memory_gb"],
            "model_inference_wall_s": s["model_inference_wall_s"],
            "ocr_text_model_call_exploratory": {
                "n": len(exploratory), "p50": float(exploratory.quantile(.5)),
                "p95": float(exploratory.quantile(.95)), "max": float(exploratory.max())},
            "image_model_call_smoke": {
                "n": len(smoke), "p50": float(smoke["image_latency_s"].quantile(.5)),
                "p95": float(smoke["image_latency_s"].quantile(.95))}}


def cohort_section(frames: dict[str, pd.DataFrame]) -> list[dict]:
    smoke = pd.read_csv(RESULTS / "baseline_smoke" / "validation_predictions.csv")
    a = pd.read_csv(RESULTS / "ocr_improvement_validation/paired_predictions.csv")
    b = pd.read_csv(RESULTS / "ocr_hybrid_validation/paired_predictions.csv")
    c = pd.read_csv(RESULTS / "ocr_preprocessing_validation/paired_predictions.csv")
    rows = [("Smoke (val, docs 1-2)", smoke["ocr_amount_match"], smoke["image_amount_match"]),
            ("Fresh (val, docs 3-4)", frames["fresh"]["ocr_correct"], frames["fresh"]["image_correct"]),
            ("Expanded (val, docs 5-9)", frames["expanded"]["ocr_correct"],
             frames["expanded"]["image_correct"]),
            ("Held-out test", frames["test"]["ocr_correct"], frames["test"]["image_correct"]),
            ("Exploratory A (val, docs 10-14)", a["baseline_correct"], None),
            ("Exploratory B (val, docs 15-19)", b["baseline_correct"], None),
            ("Exploratory C (val, docs 20-24)", c["original_baseline_correct"], None)]
    result = []
    for label, ocr, image in rows:
        entry = {"cohort": label, "n": len(ocr), "ocr": int(ocr.sum()),
                 "ocr_ci": wilson(int(ocr.sum()), len(ocr))}
        if image is not None:
            entry.update(image=int(image.sum()), image_ci=wilson(int(image.sum()), len(image)))
        result.append(entry)
    return result


def exploratory_section() -> list[dict]:
    a = pd.read_csv(RESULTS / "ocr_improvement_validation/paired_predictions.csv")
    b = pd.read_csv(RESULTS / "ocr_hybrid_validation/paired_predictions.csv")
    c = pd.read_csv(RESULTS / "ocr_preprocessing_validation/paired_predictions.csv")
    specs = [("A", "Focused prompt vs original prompt", a, "baseline_correct", "focused_correct"),
             ("B", "Focused prompt vs original prompt", b, "baseline_correct", "focused_correct"),
             ("B", "Guarded hybrid vs original prompt", b, "baseline_correct", "hybrid_correct"),
             ("C", "Guarded hybrid vs original prompt", c, "original_baseline_correct",
              "original_hybrid_correct"),
             ("C", "Enhanced vs original image, hybrid", c, "original_hybrid_correct",
              "enhanced_hybrid_correct")]
    rows = []
    for cohort, label, frame, before, after in specs:
        wins = int(((frame[before] == 0) & (frame[after] == 1)).sum())
        losses = int(((frame[before] == 1) & (frame[after] == 0)).sum())
        rows.append({"cohort": cohort, "comparison": label, "n": len(frame),
                     "before": int(frame[before].sum()), "after": int(frame[after].sum()),
                     "wins": wins, "losses": losses, "exact_p": exact_sign_p(wins, losses)})
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frames = {name: load_cohort(name) for name in FROZEN_RULE_COHORTS}
    test = frames["test"]
    for frame in frames.values():
        for arm in ("ocr", "image"):
            frame[f"{arm}_error_type"] = [error_type(r, p, c) for r, p, c in zip(
                frame["reference"], frame[f"{arm}_prediction"], frame[f"{arm}_correct"])]
        frame["evidence_state"] = frame.apply(evidence_state, axis=1)
    test.to_csv(OUT / "test_question_level.csv", index=False, encoding="utf-8")

    write_error_table(test)

    policies = {arm: {name: policy_metrics(test, arm, d)
                      for name, d in policy_decisions(test, arm).items()}
                for arm in ("ocr", "image")}
    by_cohort = {name: {arm: {p: policy_metrics(f, arm, d)
                              for p, d in policy_decisions(f, arm).items()}
                        for arm in ("ocr", "image")} for name, f in frames.items()}
    probes = pd.concat([pd.read_csv(RESULTS / FROZEN_RULE_COHORTS[n] /
                                    "degraded_image_predictions.csv").assign(cohort=n)
                        for n in ("expanded", "test")])
    probes = probes.drop(columns="latency_s")

    analysis = {
        "note": "Generated by scripts/analyze_results.py from committed prediction rows.",
        "seed": SEED, "bootstrap_resamples": RESAMPLES,
        "bootstrap_unit": "document, stratified by document type",
        "accuracy": accuracy_section(test),
        "policies_test": policies,
        "policies_by_cohort": by_cohort,
        "post_hoc": {
            "rule_only_extractor_test": extractor_section(test),
            "rule_only_extractor_expanded": extractor_section(frames["expanded"]),
            "layout_error_correlation_test": correlation_section(test),
            "error_types_test": {arm: {t: {k: int(v) for k, v in
                                           g[f"{arm}_error_type"].value_counts().items()}
                                       for t, g in test.groupby("document_type")}
                                 for arm in ("ocr", "image")},
            "evidence_state_test": {f: {k: int(v) for k, v in
                                        g["evidence_state"].value_counts().items()}
                                    for f, g in test.groupby("field")},
            "agreed_evidence_precision": agreed_evidence_section(frames),
            "image_arm_pooled": pooled_image_section(by_cohort),
            "lira_sign": lira_section(frames),
            "verifier_wrong_decisions": verifier_failure_section(test),
            "discount_label_defect": label_defect_section(frames),
            "paired_comparisons": paired_policy_section(test),
            "review_cost_model": cost_section(policies),
            "consensus_equals_ocr_correct": bool(
                (test["consensus"].eq("supported") == test["ocr_correct"].eq(1)).all()),
        },
        "image_probes": probes.to_dict("records"),
        "latency": latency_section(),
        "cohorts": cohort_section(frames),
        "exploratory": exploratory_section(),
    }
    path = OUT / "analysis.json"
    path.write_bytes((json.dumps(analysis, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    # The recomputation must agree with the summary written by the frozen test run.
    frozen = json.loads((RESULTS / "final_test/verification_v2_summary.json").read_text("utf-8"))
    for arm in ("ocr", "image"):
        for key, name in (("summary", "Multi-layout rule"),
                          ("single_layout_ablation", "Single-layout rule"),
                          ("prediction_consensus", "Prediction consensus")):
            mine, saved = policies[arm][name], frozen[key][arm]
            assert math.isclose(mine["coverage"], saved["coverage"]), (arm, name)
            assert math.isclose(1 - mine["risk"], saved["accepted_accuracy"]), (arm, name)
            assert mine["contradicted_correct"] == saved["correct_answer_false_contradiction"]
            assert mine["contradicted_wrong"] == saved["wrong_answer_contradicted"]
    print(f"Wrote {path.relative_to(ROOT)}; recomputed values match the frozen summary.")


if __name__ == "__main__":
    main()
