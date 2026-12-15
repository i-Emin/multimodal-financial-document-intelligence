# Evidence verification — phase 3

**Status:** implementation and Colab notebook prepared; no real-document verification run has been performed yet.

## Question and design

Can a question-conditioned OCR evidence check identify unsupported monetary answers from the image-question model or OCR-text model? The verifier takes only the question, a model prediction, and OCR text from the document. It maps Turkish question wording to an expected visible label, extracts a nearby amount, and returns `supported`, `contradicted`, or `insufficient_evidence`. The dataset's `field` and `answer` are never inputs to the verifier; they are used only for evaluation.

The method is a focused prototype, **not yet an established novelty claim**. Closest literature and tools must be compared before the final report states a contribution.

## Reproducible development experiment

Run [the Colab notebook](../notebooks/02_evidence_verification.ipynb) on a CPU runtime. It uses the committed [12 baseline predictions](../results/baseline_smoke/validation_predictions.csv), downloads only the six corresponding validation images, runs Turkish Tesseract OCR, and evaluates both prediction modes.

The ablation always accepts the baseline answer. The verifier accepts only `supported` answers. Report baseline amount accuracy, coverage, accuracy among accepted answers, wrong-answer contradiction rate, correct-answer false contradiction rate, and insufficient-evidence count. A verifier can improve accepted accuracy merely by rejecting many answers, so coverage is essential.

The notebook also removes OCR text and synthetically replaces a detected amount with a conflicting value. It records whether the verifier abstains or flags a conflict. Perturbations are synthetic and do not establish real-world robustness.

## Limitations and next gates

- Six development documents are too few for a performance claim. Increase document-level validation sample after inspecting smoke-test behavior, then freeze design before touching the test split.
- OCR evidence may fail or be ambiguous. The verifier does not locate image regions and does not repair an incorrect answer.
- OCR evidence is derived from the same image; the two signals can share errors. A supported answer is not independent proof of correctness.
- Time for OCR extraction and verification should be measured separately from model inference in a larger run.
- Record exact runtime and package versions. No Colab/GPU execution of this phase is claimed here.
