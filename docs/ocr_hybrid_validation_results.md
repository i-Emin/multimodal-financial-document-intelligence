# OCR hybrid: second exploratory validation

The [Colab notebook](../notebooks/08_ocr_hybrid_validation.ipynb) ran on 15 **different** validation documents (30 selected monetary questions) after the previous OCR input experiment. No document ID overlaps the [first exploratory validation](ocr_improvement_validation_results.md). The [paired predictions](../results/ocr_hybrid_validation/paired_predictions.csv) and [summary](../results/ocr_hybrid_validation/summary.json) are committed. This work follows inspection of the held-out test, so the final OCR test result remains **35/60**.

The hybrid returns a normalized OCR candidate when PSM 11 and at least one other Tesseract layout agree and no extracted candidate conflicts. Otherwise it uses the earlier model answer: the focused prompt for one nonconflicting candidate, or the baseline prompt when there is no candidate or candidates disagree. Neither the dataset answer nor its field label is an input to this rule. OCR layout agreement is correlated evidence, not an independent correctness check.

| Document type | Original OCR prompt | Focused OCR prompt | Hybrid |
| --- | ---: | ---: | ---: |
| Invoice | 10/10 | 10/10 | 10/10 |
| Offer | 8/10 | 9/10 | 8/10 |
| Contract | 5/10 | 5/10 | 7/10 |
| **Total** | **23/30 (76.7%)** | **24/30 (80.0%)** | **25/30 (83.3%)** |

Against the original prompt, 23 questions were correct in both arms, 2 were corrected by the hybrid, 5 remained wrong, and **none regressed**. On the 19 direct agreed-candidate answers, all 19 matched the reference in this sample. The baseline fallback path answered 5/10 correctly; the single-candidate focused path answered 1/1 correctly. The hybrid versus focused prompt had two wins and one loss. These small, selected samples do not establish a population accuracy advantage or reliability of OCR agreement. The exact two-sided paired sign/McNemar p value for hybrid versus original is 0.50 (two discordant questions).

## Error review

- `contract_000089` and `contract_000121` contract amounts were corrected by direct agreed OCR extraction.
- `offer_000170` subtotal was **correct under the focused prompt but wrong under the hybrid**, because extracted candidates conflicted and the rule fell back to the original prompt. This is a loss against the focused arm.
- `offer_000151`, `contract_000100` (both fields), and `contract_000122` contract amount still fail. These examples show added leading digits, disagreeing OCR layouts, or field confusion. The rule cannot safely infer which layout is right from agreement alone.
- The 19/19 candidate result should not be called a 100% reliable verifier: prior held-out examples demonstrated shared leading-digit errors across layouts.

The next credible step is to test an OCR preprocessing or localization change on another untouched validation slice, with document-level error reporting and the original final test kept fixed. Further tuning on these 30 answers would make the apparent gain increasingly optimistic.
