# Fresh-document multi-layout verification result

**Status:** Colab GPU run completed on 15 December 2026. This is a small validation experiment, not a held-out test result.

## Protocol

The frozen multi-layout rule was applied to the next two validation documents per type, excluding the six development documents used for the first verifier. The run covers six documents and 12 monetary questions, with both OCR-text and image-question predictions (24 arm/question decisions). The model is Qwen2.5-VL-3B-Instruct, NF4 4-bit, seed 42. Exact runtime versions and model revision are in the [run summary](../results/verification_v2_fresh/verification_v2_summary.json). [Predictions and decisions](../results/verification_v2_fresh/verification_v2_predictions.csv) and [missing-input decisions](../results/verification_v2_fresh/missing_input_decisions.csv) are committed.

| Arm | Baseline amount accuracy | Supported / coverage | Accuracy among supported | Wrong answers contradicted | Wrong answers abstained | Correct answers falsely contradicted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OCR text + question | 7/12 (58%) | 6/12 (50%) | 6/6 (100%) | 2/5 | 3/5 | 0 |
| Image + question | 8/12 (67%) | 5/12 (42%) | 5/5 (100%) | 2/4 | 2/4 | 0 |

The verifier **filters** answers; it does not correct them. The accepted accuracy is high partly because it accepts only 42–50% of answers. The difference from the earlier 12-question development baseline is not an improvement comparison because the documents differ.

The two contradicted OCR errors include an offer subtotal and a contract amount. The image arm also had incorrect offer subtotal and contract amount predictions that the verifier contradicted. It abstained on several discount and penalty questions. The input test removed the sparse-layout OCR pass (PSM 11); all 24 decisions became insufficient evidence, as required by the rule.

## Interpretation

This is evidence that the frozen rule can identify some incorrect monetary answers on **new validation documents** without falsely contradicting a correct answer in this small run. It is not enough to claim reliable error detection. With only six documents, the false contradiction rate is poorly estimated, and strict corroboration leaves most answers unverified. PSM variants remain correlated because they use the same OCR engine and image.

The initial verifier failed on the development documents; see [failure analysis](ocr_failure_analysis.md). The revised rule was frozen before this fresh-document run. The held-out test split remains unused.

## Next experiment

Expand the validation set at document level before finalizing the method. Report coverage versus selective accuracy, per-type failure cases, total OCR and model latency, and memory. Add blur/crop/missing-image and conflicting-text tests that reflect the intended use. Compare against a simple abstention rule and conduct an ablation of the multi-layout corroboration requirement. Only after those choices are fixed should the held-out test split be opened.
