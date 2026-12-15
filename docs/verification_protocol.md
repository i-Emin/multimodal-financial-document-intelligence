# Evidence verification — phase 3

**Status:** six-document / 12-question validation smoke test executed on Colab CPU. The result does **not** show a reliable verification benefit.

## Question and design

Can a question-conditioned OCR evidence check identify unsupported monetary answers from the image-question model or OCR-text model? The verifier takes only the question, a model prediction, and OCR text from the document. It maps Turkish question wording to an expected visible label, extracts a nearby amount, and returns `supported`, `contradicted`, or `insufficient_evidence`. The dataset's `field` and `answer` are never inputs to the verifier; they are used only for evaluation.

The method is a focused prototype, **not yet an established novelty claim**. Closest literature and tools must be compared before the final report states a contribution.

## Reproducible development experiment

Run [the Colab notebook](../notebooks/02_evidence_verification.ipynb) on a CPU runtime. It uses the committed [12 baseline predictions](../results/baseline_smoke/validation_predictions.csv), downloads only the six corresponding validation images, runs Turkish Tesseract OCR, and evaluates both prediction modes.

The ablation always accepts the baseline answer. The verifier accepts only `supported` answers. Report baseline amount accuracy, coverage, accuracy among accepted answers, wrong-answer contradiction rate, correct-answer false contradiction rate, and insufficient-evidence count. A verifier can improve accepted accuracy merely by rejecting many answers, so coverage is essential.

The notebook also removes OCR text and synthetically replaces a detected amount with a conflicting value. It records whether the verifier abstains or flags a conflict. Perturbations are synthetic and do not establish real-world robustness.

## Observed Colab results

The committed [decision table](../results/verification_smoke/verification_decisions.csv), [perturbation table](../results/verification_smoke/perturbation_decisions.csv), and [summary](../results/verification_smoke/verification_summary.json) record the actual run. There are 12 predictions in each arm.

| Arm | Baseline amount accuracy | Supported / coverage | Accuracy among supported | Contradicted | Insufficient evidence |
| --- | ---: | ---: | ---: | ---: | ---: |
| OCR text + question | 9/12 (75%) | 4/12 (33%) | 3/4 (75%) | 0 | 8 |
| Image + question | 12/12 (100%) | 3/12 (25%) | 3/3 (100%) | 1 | 8 |

The verifier contradicted **none** of the three incorrect OCR answers. It supported the incorrect OCR prediction `512.728,75 TL` for a reference of `12.728,75 TL`, because OCR itself contained the same extra leading digit. It contradicted the correct image answer for that document. This is a correlated OCR error, not independent evidence. The other two wrong OCR answers were labeled insufficient evidence, not contradiction.

Eight of 12 examples per arm had insufficient evidence, mostly due to missing or ambiguous label extraction. The missing-OCR perturbation abstained on all 24 arm/example rows. The synthetic conflicting-amount perturbation applied to only 4 examples per arm; three became insufficient and one contradicted, so it does not demonstrate robust conflict detection.

**Decision:** the current verifier fails as the proposed contribution. Do not claim improvement from the small sample or from accepted accuracy alone. Preserve these failures as evidence for redesign.

## Limitations and next gates

- Six development documents are too few for a performance claim. Increase document-level validation sample after inspecting smoke-test behavior, then freeze design before touching the test split.
- OCR evidence may fail or be ambiguous. In this run it shared an important error with the OCR-answer arm and incorrectly contradicted a correct image answer. The verifier does not locate image regions or repair an incorrect answer.
- OCR evidence is derived from the same image; the two signals can share errors. A supported answer is not independent proof of correctness.
- Time for OCR extraction and verification should be measured separately from model inference in a larger run.
- This phase ran on Colab CPU. Record exact runtime and package versions for the final report.
- Next design gate: run [the OCR diagnostic notebook](../notebooks/03_ocr_failure_diagnostics.ipynb) to inspect raw OCR for the eight abstentions and shared leading-digit error across Tesseract page segmentation modes 3, 6 and 11. These are alternative OCR passes over the same image, **not independent ground truth**. Use the resulting text to choose an image-region or cross-source check, then evaluate on new validation documents. Do not tune and re-evaluate solely on these six documents.
