# Expanded validation and robustness protocol

**Status:** Colab GPU run completed. See [observed results](expanded_validation_results.md) and committed files under `results/expanded_validation/`.

Run [notebook 05](../notebooks/05_expanded_validation_robustness.ipynb) on a T4 GPU. It uses the validation split only, starting at document offset 4 for each of invoice, offer, and contract. The first four documents of each type were used in the initial and fresh-document development runs and are excluded. Five further documents per type, two monetary questions per document, yield 15 documents and 30 questions. Both OCR-text and image-question arms use the same Qwen2.5-VL-3B-Instruct checkpoint and prompts.

The notebook compares the frozen multi-layout verifier against a single-layout verifier on the **same model predictions**. It reports baseline amount accuracy, supported-answer coverage, accuracy among supported answers, wrong-answer contradictions and abstentions, and false contradictions of correct answers. This is the component ablation. It also runs one blurred and one blank-page image question per document type, removes the sparse-layout OCR input, and synthetically alters a detected OCR amount. The degraded-image checks contain only three questions per condition and are illustrative.

Resource measures include per-answer model latency, total inference wall time, peak allocated GPU memory, three-pass OCR time per document, and verifier time per answer. The output ZIP contains prediction-level CSVs and a JSON summary with package versions, model revision and repository commit.

**Interpretation:** The verifier filters or abstains; it does not correct incorrect answers. Selective accuracy must always be paired with coverage. PSM variants share an OCR engine and may share mistakes. The validation sample is still small and selected for monetary fields. Keep the test split unopened until method choices and reporting are fixed. Do not claim a final population accuracy from this run.
