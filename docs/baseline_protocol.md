# Baseline comparison — phase 2

**Status:** 12-question validation smoke test executed on Colab GPU; corrected monetary scoring cell awaits rerun.

## Target
Compare text-only OCR evidence against full document image evidence, both conditioned on the *same question*. Use the **same checkpoint** for both arms; record Tesseract OCR as an additional dependency for the text-only arm.

## Dataset
TR-DocVQA-Synth official splits. Early development validation is selected across **invoice**, **offer**, and **contract** document types with document ID deduplication. Do not accidentally only inspect initial contract rows. The held-out test split is reserved for final evaluation and not accessed here.

## Model
Qwen/Qwen2.5-VL-3B-Instruct, 4-bit NF4 quantization for Colab T4. Frozen pretrained checkpoint; **inference baseline**, not training/fine-tuning.

## Metrics
The notebook now computes normalized exact match, Turkish monetary amount accuracy (±0.01 TL), textual similarity, elapsed inference time, and per-document-type amount accuracy. The corrected cell has not yet been rerun.

## Observed first run (saved notebook outputs)

- Validation JSONL contained 23,504 QA pairs: 10,208 offer, 8,296 contract, 5,000 invoice. The smoke test selected two documents and two monetary questions per document in each type (12 questions total).
- CUDA was enabled; Qwen2.5-VL-3B-Instruct loaded with NF4 4-bit quantization. This is inference only.
- The first scoring cell reported exact match 0/12 for both arms, because currency symbols, suffixes, and sentence phrasing differ from ground truth. It reported mean similarity 0.737 (OCR) versus 0.824 (image), and mean inference time 1.51 s (OCR) versus 2.08 s (image). These are small-sample descriptive values.
- The printed prediction pairs indicate 12/12 numerically correct in the image arm and 9/12 in the OCR arm. This is a manual reading of the notebook output, **not yet a saved metric run**. The OCR errors are extra leading digits on three contract amounts. The corrected scoring cell must confirm these counts.
- The model inference notebook saved CSV/JSON under `/content/baseline_results`, but those files are not in the repository. Save the corrected artifacts after rerunning; do not treat the notebook display as a substitute for full prediction records.
- Setup showed package resolver warnings, although installation and inference completed. Final dependency versions and runtime configuration still need to be pinned for submission.

## Claim boundaries
Text-only OCR + question and image + question show influence of visual layout and OCR quality. This alone is **not** the novel contribution. Next: evidence verification with measured rejection/coverage trade-off.

## Run
Open `notebooks/01_colab_baseline_ocr_vs_image.ipynb` using the Colab GitHub import feature. Select T4 and run cells sequentially. Run the corrected scoring cell after inference, then download and commit `validation_predictions.csv` and `run_summary.json`. If the original Colab runtime has closed, run the notebook from the top. Record package versions and runtime information for the final submission.
