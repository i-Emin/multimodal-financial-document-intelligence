# OCR failure analysis and frozen follow-up

The [diagnostic table](../results/ocr_diagnostics/diagnosis.csv) is from six **development** validation documents, 12 monetary questions, and Turkish Tesseract 5.3.4 with page segmentation modes (PSM) 3, 6, and 11. The test split was not accessed. Ground-truth amounts were used only for diagnosis.

## Findings

- PSM 3 and 6 often repeat the same leading-digit error in contract summaries. For `contract_000010`, they read the penalty amount as `512.728,75` while the reference is `12.728,75`. PSM 11 reads the summary amount as `12.728,75`.
- For `contract_000010` contract amount, the summary line in PSM 11 reads `424.291,56`, while a later narrative line reads `4424.291,56`. The first verifier treated multiple values as ambiguous. This explains why simply searching the whole OCR text cannot reliably resolve a field.
- For `contract_000001` penalty amount, PSM 3/6 read `575.195,01` in the summary; PSM 11 reads `75.195,01`. The earlier verifier shared the OCR-answer error and could falsely reject a correct image answer.
- Several offer and invoice amounts are split across lines in PSM 3/11. The earlier extractor looked only at the immediate next line and missed values after blank lines. Broad `KDV Tutarı` matching also picked up a table header rather than the more specific `Toplam KDV` summary.
- These are observations on the six selected documents, not population estimates. PSM variants are correlated outputs from one OCR engine and image.

## Frozen follow-up rule

[The revised verifier](../src/verification_v2.py) selects the first labeled amount in each OCR layout, allowing a blank line between label and amount. It requires agreement between PSM 11 and at least one of PSM 3/6, with no conflicting extracted candidate. If layouts disagree or evidence is missing, it abstains. It does not use the reference answer or dataset field label during verification.

On the **same development documents**, this rule supports seven correct answers and abstains on the other five in each arm. It abstains on all three wrong OCR answers and does not falsely contradict the correct image answers. This is an in-sample design check, **not independent evidence of improvement**. PSM 3/6 agreement alone would still be vulnerable to their shared errors.

The rule and sample selection are frozen for [the next-document validation notebook](../notebooks/04_fresh_validation_multilayout.ipynb). That notebook skips the first two documents per type, runs the same model on the next two per type, and measures baseline amount accuracy, verifier coverage, accuracy among supported answers, false contradictions and abstentions. It has now been run; see [fresh-document results](verification_v2_results.md). Do not tune the rule on that run and present the same six documents as a second independent test.

## Remaining limitations

- A strict corroboration rule can reject many correct answers. Coverage and quality must be reported together.
- PSM 11 can also misread numbers; no OCR output is independent ground truth.
- The verifier does not provide image-region evidence or correct a wrong answer.
- Larger document-level validation, resource measurements, and the untouched test split remain necessary before final claims.
