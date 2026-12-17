# Exploratory OCR input improvement validation

**Run:** 17 December 2026. The [notebook](../notebooks/07_ocr_input_improvement_validation.ipynb) used 15 new validation documents (five per document type, two monetary questions each) after the earlier nine validation documents per type. The [paired predictions](../results/ocr_improvement_validation/paired_predictions.csv) and [run summary](../results/ocr_improvement_validation/summary.json) are saved. This run happened **after** inspection of the held-out final test, so it is exploratory and does not replace the frozen OCR result of **35/60**.

The same frozen Qwen2.5-VL-3B-Instruct revision, decoding settings, original PSM 3 OCR text, and strict amount parser were used for both arms. The candidate arm prepended question-matched OCR lines from PSM 3/6/11 and an instruction to abstain on conflicting evidence. These are correlated Tesseract views of one image, not independent sources. The model was not trained.

| Document type | Original OCR input | Focused OCR input |
| --- | ---: | ---: |
| Invoice | 9/10 | 10/10 |
| Offer | 8/10 | 7/10 |
| Contract | 3/10 | 6/10 |
| **Total** | **20/30 (66.7%)** | **23/30 (76.7%)** |

Paired outcomes: 18 both correct, 5 baseline wrong/focused correct, 2 baseline correct/focused wrong, and 5 both wrong. The observed difference is **+3/30 (10 percentage points)** on this small selected sample; it does not establish a general improvement. An exact two-sided sign/McNemar test on the seven discordant questions gives p = 0.453. Two questions per document are correlated, so question-level significance would overstate precision.

## What changed

- The focused input fixed two extra-leading-digit contract amount errors (`contract_000072`, `contract_000086`) where an OCR layout preserved the correct summary amount.
- It fixed an offer subtotal and one invoice VAT formatting error. One penalty answer changed from `42 413,61` to parseable `42.413,61`.
- It **introduced two wrong answers** on `offer_000124`: the subtotal shifted to another field, and the discount question received the subtotal even though the evidence block had no labeled candidate.
- Correlated OCR errors remained: `contract_000069` and `contract_000073` still contained an extra leading 5. The focused prompt also failed on `contract_000086` penalty and `contract_000069` penalty.

The result supports further work on OCR input selection, but **not** a claim that the new pipeline is reliably better. Keep the original final test unchanged. A future independent sample, selected before another prompt change, is required to confirm an improvement. Avoid using the reference answer to select OCR candidates or to repair malformed predictions.
