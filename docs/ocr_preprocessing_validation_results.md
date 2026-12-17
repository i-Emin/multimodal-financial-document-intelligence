# OCR image preprocessing: third exploratory validation

The [Colab notebook](../notebooks/09_ocr_preprocessing_validation.ipynb) compared the same hybrid OCR policy on original images and a fixed transform: grayscale, 1% autocontrast cutoff, and 2× Lanczos resize. It used 15 new validation documents (30 monetary questions), with no document overlap with the two earlier OCR improvement experiments. [Paired predictions](../results/ocr_preprocessing_validation/paired_predictions.csv) and the [run summary](../results/ocr_preprocessing_validation/summary.json) are saved.

This is exploratory work after the held-out test. The frozen final OCR result remains **35/60**. The same Qwen2.5-VL-3B-Instruct revision and answer policy were used in both image conditions; only the image fed to Tesseract changed. No reference answer or field label guided the transform.

| Document type | Original-image hybrid | Enhanced-image hybrid |
| --- | ---: | ---: |
| Invoice | 9/10 | 10/10 |
| Offer | 9/10 | 6/10 |
| Contract | 6/10 | 8/10 |
| **Total** | **24/30 (80.0%)** | **24/30 (80.0%)** |

Paired outcomes: 20 correct in both conditions, 4 fixed by enhancement, 4 broken by enhancement, and 2 wrong in both. The enhanced condition helped two contract amount/penalty questions for `contract_000160`, but broke two offer questions and a previously correct contract penalty answer. The results do not support a general accuracy gain. The exact paired sign/McNemar comparison has four discordances in each direction (two-sided p = 1).

Three-pass OCR wall time for 15 documents increased from **88.97 s** to **135.31 s** (about **1.52×**, or 5.93 s versus 9.02 s per document). This is OCR wall time measured in the same Colab run, not full pipeline latency. Baseline and focused model-answer accuracy each fell from 21/30 to 19/30 after enhancement, while the hybrid rule stayed at 24/30.

## Decision

Do **not** adopt this global transform as the default. Its cost rose without an overall accuracy gain. The four wins and four losses show that preprocessing affects document types differently, but selecting a transform by the correct answer on this sample would overfit. Any targeted preprocessing policy would require a new, separately selected validation sample and a stated selection rule before evaluation. Keep the final test and earlier exploratory results unchanged.
