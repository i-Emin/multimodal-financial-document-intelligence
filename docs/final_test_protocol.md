# Frozen final test protocol

**Prepared and executed 16 December 2026.** See [final results](final_test_results.md). The [test notebook](../notebooks/06_frozen_final_test.ipynb) is the single planned held-out evaluation. Keep the method and metrics fixed after the first run.

## Frozen choices

- Dataset: TR-DocVQA-Synth direct `annotations/test.jsonl`; select the first ten document IDs in each of invoice, offer and contract, then two monetary questions per document using the same field-key filter as the validation notebooks. This yields 30 documents and 60 questions if enough records exist. The selected questions are monetary-field questions, so the result does not measure general document QA.
- Modalities and model: OCR text + question and image + question using the same Qwen2.5-VL-3B-Instruct checkpoint with NF4 4-bit quantization, fixed seed 42, deterministic generation, and the same prompts.
- Primary answer metric: Turkish monetary amount match within 0.01 TL. Record raw predictions and parsing failures.
- Primary verifier: `src/verification_v2.py`. Approve only when PSM 11 and at least one of PSM 3/6 agree with no extracted conflict; otherwise abstain or mark a contradiction.
- Controls: always-accept raw baseline; `src/verification.py` single-layout rule; `src/consensus.py` agreement between OCR and image predictions.
- Outputs: per-arm raw amount accuracy; approval coverage; accuracy among approved answers; wrong-answer contradiction and abstention counts; false contradiction of correct answers; per-type cases; blurred and blank image examples; missing sparse-layout OCR and synthetic conflicting OCR; model, OCR and verifier time; allocated GPU memory. Store package versions, model revision, repository commit, and all prediction rows.

The notebook was executed once. Test predictions and statistics are committed under `results/final_test/`.

## Decision rule after the run

Report every metric and failure, including any case where the simple consensus control performs as well as or better than the multi-layout rule. Do not revise rules or select a different test subset based on the result. A single selected sample cannot establish deployment reliability; the report must state this limit. Finish the academic PDF and demo using the saved outputs and a pinned repository commit.
