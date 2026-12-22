# Follow-up validation protocol

**Prepared 22 December 2026, before the run. No result exists yet.** Notebook: [10_followup_validation.ipynb](../notebooks/10_followup_validation.ipynb).

This study was planned after the held-out test had been analysed. It is a validation study, not a second held-out test, and the reported test numbers do not change. The questions come from gaps that an AI assistant listed while reviewing the report; the assistant also wrote the code.

## Fixed choices

- **Documents:** validation documents 25 to 39 of each type in ID order (45 documents, 90 monetary questions). The notebook stops if a document appears in any committed result file.
- **Model:** the checkpoint revision, quantization, prompt and deterministic decoding of the held-out test.
- **Verifier:** [`verification_v3.py`](../src/verification_v3.py). It keeps the version 2 decision logic and adds two repairs: matching `İ` in labels, and refusing an amount whose first digit may be a misread lira sign. `verification.py` and `verification_v2.py` are unchanged.
- **Conditions:** clean page, question only, page of another document of the same type, and Gaussian blur with radius 1, 2, 3 and 4 pixels.
- **Policies:** always accept, format gate, single layout, version 2, each repair alone, version 3, and prediction consensus.

The sign check was written with the saved OCR lines of the fresh, expanded and test samples in view. Replaying it on those lines is therefore a regression check in `tests/test_followup.py`, not evidence that it works.

## Questions and measures

| Question | Measure |
| --- | --- |
| Does the label repair recover total-discount evidence? | Correct and wrong evidence amounts for that field, version 2 against version 3 |
| Does the sign check prevent wrong decisions? | Wrong approvals and false contradictions, and the correct approvals lost |
| Is version 3 better than the simple controls? | The same counts against the format gate and prediction consensus |
| Does the model need the page? | Correct answers with the question only |
| Does the model read the page it is shown? | With another document's page: answers that match the shown page, and answers that match the original page |
| What does blur change? | Accuracy of both arms and wrong approvals of every policy at each radius |

All conditions are reported, including unfavourable ones. The rules are not changed after the run and then judged on the same documents again.

## Limits

The pages and the blur are synthetic. Two questions share each document, so intervals must be computed over documents. Amounts printed without a currency sign would be withheld by the sign check.
