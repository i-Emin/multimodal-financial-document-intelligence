# Expanded validation: observed results

**Run:** 15 December 2026, validation split only, 15 documents (five each of invoice, offer and contract), 30 monetary questions, two model arms. The first four documents of each type used in earlier development runs were skipped. The test split remains unopened. This is a selected, small validation sample.

[Prediction-level decisions](../results/expanded_validation/verification_v2_predictions.csv), [single-layout ablation](../results/expanded_validation/single_layout_ablation.csv), [degraded-image predictions](../results/expanded_validation/degraded_image_predictions.csv), [missing-input decisions](../results/expanded_validation/missing_input_decisions.csv), [conflicting-OCR decisions](../results/expanded_validation/conflicting_ocr_decisions.csv), and the [run summary](../results/expanded_validation/verification_v2_summary.json) are committed.

## Baseline and verifier

| Arm | Raw amount accuracy | Multi-layout supported / coverage | Accuracy among supported | Wrong answers contradicted | Wrong answers abstained | Correct answers falsely contradicted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OCR text + question | 17/30 (56.7%) | 14/30 (46.7%) | 14/14 (100%) | 7/13 | 6/13 | 0/17 |
| Image + question | 30/30 (100%) | 20/30 (66.7%) | 20/20 (100%) | n/a | n/a | **1/30** |

The verifier filters answers; it does not change their values. Accepted accuracy of 100% is conditional on low coverage. The image model's 30/30 result is limited to the deliberately selected monetary questions and should not be generalized.

The false contradiction was a **correct** image answer of `72.696,22 TL` for `contract_000058` penalty amount. The multi-layout OCR evidence was `12.696,22`. This is a concrete remaining shared-evidence failure; the verifier must not be described as reliably protecting correct image answers.

## Ablation

Removing multi-layout corroboration and using the original single-layout checker gave:

| Arm | Supported / coverage | Accuracy among supported | Wrong answers contradicted | Correct answers falsely contradicted |
| --- | ---: | ---: | ---: | ---: |
| OCR text + question | 13/30 (43.3%) | 11/13 (84.6%) | 2/13 | 0/17 |
| Image + question | 12/30 (40.0%) | 12/12 (100%) | n/a | 3/30 |

The multi-layout rule had better selective behavior on these records: it did not support the two wrong OCR answers supported by the single-layout rule, and reduced false contradictions of correct image answers from three to one. This is an observed comparison on the same 15 documents, not a population estimate.

## Simple prediction-consensus control

A separate [consensus control](../src/consensus.py) approves an answer only when the OCR-text and image-question predictions contain the same parsed amount. It uses no reference answer or OCR evidence; disagreements and unparseable answers abstain. [Decision rows](../results/expanded_validation/consensus_decisions.csv) and [summary](../results/expanded_validation/consensus_summary.json) were computed from the exact same 30 paired predictions with the [evaluation script](../scripts/evaluate_consensus.py).

| Arm | Consensus supported / coverage | Accuracy among supported | Multi-layout supported / coverage |
| --- | ---: | ---: | ---: |
| OCR text + question | 17/30 (56.7%) | 17/17 (100%) | 14/30 (46.7%) |
| Image + question | 17/30 (56.7%) | 17/17 (100%) | 20/30 (66.7%) |

On this sample, the multi-layout verifier **does not beat the simple control in the OCR arm**. In the image arm it approves three additional correct answers, but falsely contradicts one correct answer; the consensus control only abstains and has no contradiction label. Agreement itself is not independent proof, because the two predictions can share document or model errors. The control was added after inspecting validation results, so this is a retrospective comparison and must be fixed before the held-out test.

## Degraded and conflicting input

- Blur radius 3: one of three image answers remained correct. The invoice and offer predictions gained extra leading digits.
- Blank page: zero of three amount answers were correct; the model returned `Bulunamadı` on all three. These three examples are illustrative, not a robustness rate.
- Removing PSM 11 OCR made all 60 arm/question decisions `insufficient_evidence`, as required by the rule.
- Synthetic conflicting PSM 11 amount: 24 examples per arm became `insufficient_evidence`; six per arm were not applicable because no amount could be replaced. This checks the rule's internal response to conflict, not natural corruption.

## Resource measurements

Mean model inference time per answer: 1.49 s OCR arm and 2.35 s image arm. Total measured model inference wall time was 115.34 s. Mean three-pass OCR time was 14.71 s per document, so OCR dominates the verification pipeline's added latency. Mean verifier decision time was 0.00036 s per answer. Peak **allocated PyTorch GPU memory** was 2.81 GB; this excludes model download, CPU RAM and other process memory. The run summary records package versions, Tesseract version, model revision and repository commit.

## Decision and remaining work

The multi-layout rule shows a useful **coverage versus error-filtering trade-off** on this validation sample, but retains a false contradiction and abstains on many correct answers. The original intended claim that it reliably verifies financial answers is **not supported**. Keep the 15-document sample out of further rule tuning if its result is to remain an independent validation result.

Before final submission: complete the closest-work comparison and keep the now-implemented consensus control fixed; expand document-level evaluation beyond selected monetary questions; measure end-to-end latency and CPU RAM; run realistic missing/blur/conflict cases; then open the untouched test split once the method is fixed. The academic report should state both successes and failures.
