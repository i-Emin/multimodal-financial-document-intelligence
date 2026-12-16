# Held-out final test result

**Run date:** 16 December 2026. The frozen [protocol](final_test_protocol.md) was run once on the test split: 30 documents (10 each of invoice, offer, contract), two selected monetary questions per document, 60 questions and 120 arm/question predictions. The model checkpoint and code revision are in the [run summary](../results/final_test/verification_v2_summary.json). The test split must not be used to retune the rule.

[Prediction-level results](../results/final_test/verification_v2_predictions.csv), [single-layout ablation](../results/final_test/single_layout_ablation.csv), [prediction consensus](../results/final_test/prediction_consensus.csv), [degraded images](../results/final_test/degraded_image_predictions.csv), [missing input](../results/final_test/missing_input_decisions.csv), and [synthetic OCR conflict](../results/final_test/conflicting_ocr_decisions.csv) are saved.

## Primary results

| Arm | Raw amount accuracy | Multi-layout approved / coverage | Correct among approved | Wrong answers contradicted | Wrong answers abstained | Correct answers falsely contradicted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OCR text + question | 35/60 (58.3%) | 27/60 (45.0%) | 23/27 (85.2%) | 6/25 | 15/25 | 1/35 |
| Image + question | 58/60 (96.7%) | 27/60 (45.0%) | 27/27 (100%) | 0/2 | 2/2 | **5/58** |

The two image predictions scored incorrect are malformed decimal strings (`1.558.579.95` and `18.778.15`) whose digits resemble the reference amounts. Under the frozen strict Turkish amount parser they are unparseable; the metric has not been changed after test inspection.

The multi-layout rule **failed its stronger reliability claim**. It approved four incorrect OCR answers. For `contract_000093` and `contract_000099`, several OCR layouts shared the same extra-leading-digit error; corroboration reproduced the error instead of detecting it. It also falsely contradicted five correct image answers, all on contract fields. One correct OCR answer was falsely contradicted. The rule therefore does not reliably verify a monetary answer.

## Controls and ablation

| Method | OCR approved / correct among approved | Image approved / correct among approved | Correct image answers falsely contradicted |
| --- | ---: | ---: | ---: |
| Always accept | 60 / 35 | 60 / 58 | n/a |
| Single-layout OCR | 28 / 19 | 19 / 19 | 9 |
| Multi-layout OCR | 27 / 23 | 27 / 27 | 5 |
| Prediction consensus | **35 / 35** | **35 / 35** | 0 (abstention only) |

The simple prediction-consensus control outperformed the proposed multi-layout rule on selective accuracy and coverage in the OCR arm. In the image arm it approved eight more correct answers (35 versus 27) and never issued a contradiction. It does not claim that agreeing predictions are independently verified; shared model errors remain possible. The multi-layout rule improved over the single-layout ablation, but this is insufficient to establish it as the best available approach.

## Input degradation and resource cost

- Blur radius 3: 1/3 selected image questions remained correct. The offer and contract predictions changed to wrong amounts.
- Blank image: 0/3 amount answers; the model returned `Bulunamadı` in all three cases. This is appropriate abstention behavior for a blank page, though amount accuracy alone scores it zero.
- Missing PSM 11 OCR: all 120 decisions became `insufficient_evidence` by construction.
- Synthetic conflicting PSM 11 amount: 45 rows per arm became `insufficient_evidence`; 15 per arm were not applicable because there was no detected amount to alter. This is a rule check, not a natural corruption rate.
- Mean model inference time: 1.25 s per OCR-text answer and 2.09 s per image answer. Model inference wall time: 200.49 s. Mean three-pass OCR time: 5.54 s per document. Mean verifier decision time: 0.00038 s per answer. Peak allocated PyTorch GPU memory: 2.81 GB; this excludes CPU RAM and other process memory.

## Interpretation

The result supports a **negative finding**: a transparent multi-layout OCR check can reduce some single-layout errors, yet correlated OCR mistakes and limited coverage prevent reliable verification. The strong image model performed well on these selected synthetic monetary questions, but the test is not representative of arbitrary financial documents, general questions, or deployment data. The dataset's structured source records and synthetic templates may differ substantially from real SME documents.

The final academic report should present the method, its failed hypothesis, control comparison, observed trade-off, and these limitations. Do not replace the final test with a revised method after seeing the outcomes.
