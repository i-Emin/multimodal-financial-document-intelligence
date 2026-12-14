# Baseline comparison — phase 2

**Status:** notebook drafted; **no Colab GPU run yet**.

## Target
Compare text-only OCR evidence against full document image evidence, both conditioned on the *same question*. Use the **same checkpoint** for both arms; record Tesseract OCR as an additional dependency for the text-only arm.

## Dataset
TR-DocVQA-Synth official splits. Early development validation is selected across **invoice**, **offer**, and **contract** document types with document ID deduplication. Do not accidentally only inspect initial contract rows. The held-out test split is reserved for final evaluation and not accessed here.

## Model
Qwen/Qwen2.5-VL-3B-Instruct, 4-bit NF4 quantization for Colab T4. Frozen pretrained checkpoint; **inference baseline**, not training/fine-tuning.

## Metrics
Normalized exact match, normalized textual similarity, elapsed inference time, per-document-type analysis. Later add amount-specific metrics and 3-way ablations. No scores should appear until the notebook actually runs.

## Claim boundaries
Text-only OCR + question and image + question show influence of visual layout and OCR quality. This alone is **not** the novel contribution. Next: evidence verification with measured rejection/coverage trade-off.

## Run
Open `notebooks/01_colab_baseline_ocr_vs_image.ipynb` using the Colab GitHub import feature. Select T4 and run cells sequentially. Save measured CSV/JSON before closing your runtime.
