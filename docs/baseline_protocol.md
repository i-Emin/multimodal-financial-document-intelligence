# Baseline comparison — phase 2

**Status:** 12-question validation smoke test executed on Colab GPU; corrected monetary scoring rerun completed; CSV and JSON saved under `results/baseline_smoke/`.

## Target
Compare text-only OCR evidence against full document image evidence, both conditioned on the *same question*. Use the **same checkpoint** for both arms; record Tesseract OCR as an additional dependency for the text-only arm.

## Dataset
TR-DocVQA-Synth official splits. Early development validation is selected across **invoice**, **offer**, and **contract** document types with document ID deduplication. Do not accidentally only inspect initial contract rows. The held-out test split is reserved for final evaluation and not accessed here.

## Model
Qwen/Qwen2.5-VL-3B-Instruct, 4-bit NF4 quantization for Colab T4. Frozen pretrained checkpoint; **inference baseline**, not training/fine-tuning.

## Metrics
The notebook now computes normalized exact match, Turkish monetary amount accuracy (±0.01 TL), textual similarity, elapsed inference time, and per-document-type amount accuracy. The corrected cell was rerun, and its outputs were saved.

## Observed first run (saved notebook outputs)

- Validation JSONL contained 23,504 QA pairs: 10,208 offer, 8,296 contract, 5,000 invoice. The smoke test selected two documents and two monetary questions per document in each type (12 questions total).
- CUDA was enabled; Qwen2.5-VL-3B-Instruct loaded with NF4 4-bit quantization. This is inference only.
- The first scoring cell reported exact match 0/12 for both arms, because currency symbols, suffixes, and sentence phrasing differ from ground truth. It reported mean similarity 0.737 (OCR) versus 0.824 (image), and mean inference time 1.51 s (OCR) versus 2.08 s (image). These are small-sample descriptive values.
- The corrected saved amount metric confirms **12/12 (100%)** for image + question and **9/12 (75%)** for OCR text + question. The three OCR errors are extra leading digits on contract amounts. Invoice and offer rows were 4/4 for both arms; contract rows were 4/4 image and 1/4 OCR.
- The corrected [prediction CSV](../results/baseline_smoke/validation_predictions.csv) and [run summary](../results/baseline_smoke/run_summary.json) are committed. Mean inference times in that summary are 1.59 s (OCR) and 2.18 s (image) per answer; OCR extraction and model loading are excluded.
- Setup showed package resolver warnings, although installation and inference completed. Final dependency versions and runtime configuration still need to be pinned for submission.

## Claim boundaries
Text-only OCR + question and image + question show influence of visual layout and OCR quality. This alone is **not** the novel contribution. Next: evidence verification with measured rejection/coverage trade-off.

## Run
Open `notebooks/01_colab_baseline_ocr_vs_image.ipynb` using the Colab GitHub import feature. Select T4 and run cells sequentially. The committed CSV and JSON reproduce this smoke-test summary. For a fresh run, open the notebook in Colab, select T4, run all cells, and download the result ZIP. Record exact package versions and runtime information for the final submission.
