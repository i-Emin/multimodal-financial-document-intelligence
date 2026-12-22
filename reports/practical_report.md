# Evidence-Grounded Monetary Question Answering on Synthetic Turkish Business Documents

<div class="meta" markdown="1">

**İbrahim Emin İpek** · Yıldız Technical University · YZM5110 Multimodal Learning, Practical Project · 22 December 2026

**Repository:** <https://github.com/i-Emin/multimodal-financial-document-intelligence> · **Submitted version:** tag `practical-2026-v4`

**Code used for the held-out test:** commit `54dbde17673ee92b7ede840997a299ca04a50062`

</div>

<div class="abstract" markdown="1">

**Abstract.** A small business that asks a model "what is the contract amount?" needs the right figure, or a clear signal that nobody should rely on the answer. This project builds and tests such a system for Turkish invoices, offers and contracts. A frozen Qwen2.5-VL-3B model answers from the page image plus the question, or from OCR text plus the same question. A new rule then approves, contradicts or withholds each answer by checking whether several Tesseract page layouts agree on the requested amount. On a held-out sample of 30 synthetic documents and 60 monetary questions, image answers were correct 58 times and OCR-text answers 35 times (difference 38.3 points, 95% interval 26.7 to 51.7). The proposed rule did not deliver the reliability it was built for. It approved four wrong OCR answers and contradicted five correct image answers, while a simple agreement check between the two answers approved more and made no observed error. We traced all ten wrong decisions of the rule to one cause: OCR read the Turkish lira sign (₺) as an extra leading digit, and the layouts repeated the mistake together. The contribution is the tested rule, a comparison of five approval policies on identical answers, and this measured explanation of why OCR agreement is weak evidence for Turkish amounts.

</div>

## 1. Problem, intended use and success criteria

### 1.1 Who needs this, and for what

The intended user works in the office of a small Turkish business. They have a page image of an invoice, an offer or a contract, and they ask one question about money: total VAT, payable amount, subtotal, total discount, contract amount or penalty amount. At that moment they have the image and the question. They do not have a structured record, a second source or a list of correct answers.

A wrong amount is dangerous because it looks normal. ₺1.400.700,47 and ₺41.400.700,47 are both well-formed Turkish amounts. The system therefore returns two things: an answer, and a separate decision on whether the answer may be used without a person checking it. It is a research prototype and must not be used for payments, accounting or legal decisions.

### 1.2 What would count as success

A useful system answers correctly, approves as many correct answers as possible, and almost never approves a wrong one. Accuracy alone cannot show this, so every approval policy is reported with three linked numbers: coverage, error among approved answers, and the share of answers left for human review. No numerical pass mark was fixed before the test; the claims below were tested by comparison with simpler systems.

**Table 1.** Research questions, the evidence that decides them, and the result.

<!-- widths: 31,33,36 -->

| Question | Deciding comparison (60 test questions) | Result |
| --- | --- | --- |
| **RQ1.** Does the page image add information beyond its OCR text? | Same frozen model and question, image input against OCR-text input | **Yes.** 58 against 35 correct; 23 questions improved, none got worse |
| **RQ2.** Does asking several OCR layouts to agree help, compared with one layout? | Multi-layout rule against single-layout rule on identical answers | **Better on this sample, not conclusive.** 4 against 9 wrong OCR approvals (p = 0.13); 27 against 19 correct image approvals (p = 0.06) |
| **RQ3.** Does the proposed rule beat simple controls? | Multi-layout rule against prediction consensus and a format check | **No.** Consensus approves 35 answers per arm with no observed error. The format check alone approves all 58 correct image answers |
| **RQ4.** Why does the rule fail? | Every wrong decision traced to its OCR evidence (post hoc) | **One cause.** In 10 of 10 wrong decisions the evidence was the true amount with a digit in place of ₺ |

## 2. Closest alternatives and novelty

**Table 2.** What the closest work offers and what it leaves open here.

<!-- widths: 17,27,28,28 -->

| Work | What it can do | Where it falls short for this setting | What this project does |
| --- | --- | --- | --- |
| DocVQA [1] | Defines question answering on document images, with data and baselines | Scores answers only; no decision on whether an answer is safe to use | Scores the answer and the approval decision separately |
| Donut [2] | Reads documents without OCR, partly to avoid OCR error propagation | Does not test OCR as a check on a model's answer | Measures what happens when OCR errors enter the check |
| Qwen2.5-VL [3] | General vision-language model with document parsing | Gives an answer with no verification step | Uses one frozen checkpoint for both input types |
| Reliable VQA [4], selective classification [8] | Abstention, and the trade-off between risk and coverage | General images or classifiers; learned or confidence-based selection | Uses the same risk and coverage view for transparent amount rules |
| ReCoVERR [5] | Collects more visual evidence before abstaining | Different tasks; relies on an LLM-driven search | Tests a small explicit rule and explains each error |
| Auditable financial RAG [6] | Links financial answers to retrieved evidence and checks numbers | Retrieval setting; does not isolate OCR errors on page images | Isolates one page, one amount and its OCR evidence |

### Novelty statement

1. **What remains unresolved.** An OCR-based check can share the reading error it is meant to catch. The closest work does not measure how often this makes a check approve a wrong Turkish amount or reject a correct one.
2. **What was developed.** A question-conditioned rule that finds the requested amount in three Tesseract layouts, demands agreement, returns *supported*, *contradicted* or *insufficient evidence*, and shows the matched text. It is a transparent system component, not a new foundation model. Multi-layout OCR and abstention are not new in themselves.
3. **Why two modalities are needed.** The question selects the field; the image holds the digits and layout that OCR text can lose. Feeding the same frozen model either the image or its OCR text isolates what the pixels add.
4. **Which experiment tests it.** With the rule frozen on validation data, one run on untouched test documents compares it with a single-layout ablation, prediction consensus and unconditional acceptance, using identical model answers.

The experiments changed what can be claimed. The rule is not a better verifier. The supported contribution is the controlled comparison and the failure mechanism it exposed: agreement between OCR layouts is not independent evidence, and in these documents it breaks at the currency sign.

## 3. Modalities, data and ethics

TR-DocVQA-Synth [7] contains 15,000 synthetic Turkish business documents and 235,000 question-answer pairs, released under CC BY 4.0. Figure 1 shows one page of each type from the held-out sample.

![**Figure 1.** One test document of each type, as displayed by the test notebook. Orange boxes, added by hand for this report, mark the two amounts asked about on each page. Images: TR-DocVQA-Synth, CC BY 4.0.](figures/practical_report/documents.svg)

**Table 3.** Inputs and their roles.

<!-- widths: 15,27,31,27 -->

| Input | Source | Preparation and representation | Role |
| --- | --- | --- | --- |
| **Page image** (modality 1) | Dataset PNG, usually 2480 × 3508 px | RGB. The Qwen processor is set to at most 1,024 patches of 28 × 28 px, about 0.8 of the page's 8.7 megapixels. Tesseract reads the full-size page | Digits, labels and layout |
| **Question** (modality 2) | Dataset question in Turkish | Inserted unchanged in a fixed prompt (Appendix B) | Selects the field, for the model and for the rule |
| **OCR text** (derived) | Tesseract 5.3.4, Turkish model, on the same image | Page segmentation modes (PSM) 3, 6 and 11. The OCR arm receives the first 6,000 characters of the PSM 3 text | Text-only comparison, and evidence for the rule |

OCR text is a second view of the image, not a third modality. This matters for the whole study: its errors come from the same pixels.

**Training and deployment.** Nothing is trained, so there is no training input. Development used validation documents and their reference answers to design the rule. In use, the system needs only the page image and the question. Reference answers and dataset field names are never passed to the model or to a rule; they are used only for scoring.

**Access.** The notebooks read the annotation files and the selected images directly from the public dataset repository. The automatic dataset viewer fails because two table formats are mixed, so the JSONL files are used instead. No download is needed to rebuild this report.

**Data quality.** The pages are clean renders with repeated templates and no scanning noise. Template errors also remain: `contract_000002` in Figure 1 prints the unfilled field `{{penalty_days}}` in clause 7. High scores here do not predict performance on real scans.

**Ethics.** Synthetic documents avoid exposing real companies or people. The main risk is misplaced trust: a tool that says "supported" next to a wrong amount is worse than a tool that says nothing. The word *contradicted* must therefore mean "OCR disagrees, ask a person", never "the answer is wrong".

## 4. System design

![**Figure 2.** Data flow. The image and the question meet inside Qwen (image arm). In parallel, OCR text and the same question go to the same weights (OCR arm). Each policy on the right takes the answers and decides whether to approve. Only the proposed rule uses the OCR evidence from the field amount finder.](figures/practical_report/architecture.svg)

**Where modalities combine.** Image patches and question tokens interact inside the frozen Qwen model. The approval policies act later, on finished answers, so they are a form of late decision fusion. No component learns: all model weights are frozen and all rules are deterministic.

**The proposed multi-layout rule** works in four steps.

1. Map the question to a printed label, for example *Sözleşme bedeli* (contract amount).
2. In each layout, take the amount on the first matching label's line or on the next non-empty line. Several different amounts on that line count as no evidence.
3. If two layouts disagree, or PSM 11 has no amount, or no second layout supports it, return *insufficient evidence*.
4. Otherwise compare the agreed amount with the model's answer, which must itself be one valid amount: equal within 0.01 TL gives *supported*, anything else gives *contradicted*.

**Table 4.** The five approval policies compared on identical answers.

<!-- widths: 23,45,32 -->

| Policy | Approves an answer when | Purpose |
| --- | --- | --- |
| Always accept | Always | Raw model, no check |
| Format gate only | It contains exactly one valid Turkish amount | Isolates the parser that is built into all checks below (separated post hoc) |
| Single-layout rule | The only labelled amount in the PSM 3 text matches | Ablation: evidence without agreement |
| **Multi-layout rule** | PSM 11 and another layout agree and match | Proposed component |
| Prediction consensus | Image and OCR answers give the same amount | Simple control without evidence lookup |

**Table 5.** Main implementation decisions.

<!-- widths: 25,43,32 -->

| Decision | Reason | Consequence |
| --- | --- | --- |
| Qwen2.5-VL-3B, frozen, NF4 4-bit [9] | Fits a Colab T4 GPU; accepts image or text, so both arms share weights | 2.81 GB peak allocated GPU memory; results hold for this checkpoint only |
| Same prompt and decoding in both arms | Differences then come from the input, not from the wording | Neither arm has a tuned prompt |
| PSM 11 must take part in agreement | On development pages, PSM 3 and 6 shared errors that PSM 11 avoided | Without PSM 11 the rule always withholds |
| Strict amount parser | `1.558.579.95` is not a valid Turkish amount and should not pass silently | Two image answers with the right digits are scored wrong |
| Withhold on disagreement | A missing approval costs a review; a wrong one can cost money | Low coverage |

## 5. Experimental protocol

![**Figure 3.** Order of the experiments. Document numbers are positions within each document type; validation samples never overlap. The test documents were opened once, after the rules were frozen. Later studies used new validation documents and never changed the test result.](figures/practical_report/protocol.svg)

**Sampling.** The test uses the first ten test documents of each type and two monetary questions per document: 30 documents and 60 questions. Selection used the document order and field names, never the answers.

**Metrics.** An answer is *correct* if it parses to a single Turkish amount within 0.01 TL of the reference. For each policy, *coverage* is approved answers divided by all answers, *approved error* is wrong approvals divided by all approvals, and *review workload* is one minus coverage. A *false contradiction* is a correct answer that the rule marks as contradicted.

**Uncertainty.** Two questions share each page, so they are not independent. Intervals for accuracy, coverage and approved error resample whole documents within each type (10,000 bootstrap samples, seed 42). Where no error was observed, the interval is the exact binomial bound. Paired comparisons use the exact two-sided McNemar test on the questions where two systems differ. Figure 8 uses Wilson intervals because its samples are small. With 30 documents, all intervals are wide.

**Repetition.** Decoding is greedy, so repeating the same run would mostly repeat the same answers. The main uncertainty is which documents were sampled. The document bootstrap and the six other samples in Figure 8 address that better than new seeds would.

**Table 6.** Required evaluations and where to find them.

<!-- widths: 28,54,18 -->

| Required evaluation | What was run | Results |
| --- | --- | --- |
| Simple reference system | Label-and-pattern rule on OCR text without a language model; always accept; consensus | 6.1, 6.2 |
| Unimodal alternatives | OCR text with the same model; blank page plus question as a small question-only check | 6.1, 6.5 |
| Ablation of the contribution | Multi-layout against single-layout, and against the format gate alone | 6.2 |
| Missing, corrupted or conflicting input | Blur, blank page, missing PSM 11, conflicting OCR amount | 6.5 |
| Quality and resources | Time per stage, GPU memory, value gained per second | 6.6 |
| Failure analysis | Every wrong answer and every wrong decision classified | 7, Appendix A |

**Planned and post hoc analyses.** The model setup, the two rules, the consensus control and the metrics were fixed before the test. The format gate alone, the rule-only readers, the cost model, the error classes and the ₺ analysis were added afterwards, from saved rows. They explain the result. They were not used to change any rule or score.

## 6. Results

### 6.1 The image adds what OCR text loses

![**Figure 4.** Strict accuracy on the held-out test. (a) The two model arms and, below the line, three readers without a language model (post hoc); black lines are 95% document-bootstrap intervals. (b) The image arm is at least as good for all six fields. The largest gap is the contract amount.](figures/practical_report/accuracy.svg)

The image arm answered 58 of 60 questions correctly and the OCR arm 35 of 60. The paired view is stronger than the averages: both arms were right on 35 questions, only the image arm was right on 23, only the OCR arm on none, and both were wrong on 2. The difference is 38.3 points (95% interval 26.7 to 51.7; exact p < 0.001). At document level, the image arm was better on 17 documents and equal on 13.

The reference without a language model puts this in context. Taking the first labelled amount from PSM 11 text gives 39 correct answers, slightly more than the OCR arm's 35 (p = 0.57). A language model on top of OCR text therefore showed no benefit over a simple pattern rule. The gain comes from reading the pixels.

Both image errors are formatting errors: the model wrote `1.558.579.95` and `18.778.15`, with the right digits and a point instead of a decimal comma. If separators are ignored (post hoc), the image arm reads 60 of 60 and the OCR arm 39 of 60. The strict scores remain the primary result.

### 6.2 The proposed rule does not beat simple controls

![**Figure 5.** What each policy did with the 60 answers of each arm. A good policy has a long green bar and no red or yellow. Unlabelled slivers are 1 or 2 answers.](figures/practical_report/policies.svg)

**Table 7.** Approval policies on the held-out test. Brackets give 95% intervals.

<!-- widths: 9,23,11,20,11,15,11 -->

| Arm | Policy | Approved | Approved error (%) | Correct approvals | False contradictions | Review workload |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| OCR | Always accept | 60 | 41.7 [30.0, 53.3] | 35 | – | 0% |
| OCR | Format gate only | 56 | 37.5 [26.3, 49.1] | 35 | – | 7% |
| OCR | Single-layout rule | 28 | 32.1 [16.0, 48.3] | 19 | 0 | 53% |
| OCR | **Multi-layout rule** | 27 | 14.8 [0.0, 32.0] | 23 | 1 | 55% |
| OCR | Prediction consensus | 35 | 0.0 [0.0, 10.0] | 35 | – | 42% |
| Image | Always accept | 60 | 3.3 [0.0, 8.3] | 58 | – | 0% |
| Image | Format gate only | 58 | 0.0 [0.0, 6.2] | 58 | – | 3% |
| Image | Single-layout rule | 19 | 0.0 [0.0, 17.6] | 19 | 9 | 68% |
| Image | **Multi-layout rule** | 27 | 0.0 [0.0, 12.8] | 27 | 5 | 55% |
| Image | Prediction consensus | 35 | 0.0 [0.0, 10.0] | 35 | – | 42% |

**Against its ablation**, the multi-layout rule moved in the intended direction. It cut wrong OCR approvals from nine to four and raised correct image approvals from 19 to 27. With 7 and 14 differing questions, neither change is conclusive (p = 0.13 and p = 0.06).

**Against the controls**, it lost. Consensus approved eight more answers in each arm with no observed error. For image answers the format gate alone approved all 58 correct answers, so the evidence check removed 31 correct approvals and caught nothing.

**Consensus needs careful reading too.** It approved exactly the 35 questions that the OCR arm got right. Its coverage is therefore capped by the weaker arm, and its zero errors are compatible with a true error rate of up to 10%.

### 6.3 Which policy is worth using depends on the cost of an error

![**Figure 6.** Coverage against approved error, with 95% intervals. The best corner is bottom right. The proposed rule (diamond) is dominated by consensus in both arms.](figures/practical_report/risk_coverage.svg)

![**Figure 7.** Expected cost per question if one human review costs 1 and one wrong approval costs the value on the horizontal axis (post hoc). Lower is better. Vertical scales differ.](figures/practical_report/review_cost.svg)

Figure 7 turns the trade-off into a decision. For OCR answers, consensus costs least, or ties for least, at every ratio shown. For image answers the format gate does. The proposed rule is never the cheapest choice on this test.

This is partly because the test contained no well-formed wrong image answer. Such answers do occur. Across all 102 questions answered under the frozen rule (fresh, expanded and test samples), the image arm gave two, both in the fresh validation sample, and the multi-layout rule contradicted both. It paid for this with 46 more reviews than the format gate, or 23 reviews per error caught. Consensus withheld the same two at 20 reviews each. On this evidence, such a check pays off only when a wrong approval costs more than about 20 reviews.

### 6.4 Validation looked better than the test

![**Figure 8.** Raw accuracy in every sample of the project, with 95% Wilson intervals. The shaded row is the held-out test. The exploratory samples did not run the image arm.](figures/practical_report/cohorts.svg)

The gap between the arms is visible in the smoke, expanded and test samples. The exception is informative: in the fresh sample the image arm scored only 8 of 12, close to the OCR arm's 7. Two of its four errors were format errors and two were wrong values. An average near 97% should not be read as a guarantee for the next batch.

**Table 8.** How often the amount was right when PSM 11 and another layout agreed on it.

<!-- widths: 34,33,33 -->

| Sample | Agreed amounts | Agreed amounts that were right |
| --- | ---: | ---: |
| Fresh validation | 8 | 8 (100%) |
| Expanded validation | 21 | 20 (95%) |
| **Held-out test** | **34** | **29 (85%)** |
| Exploratory B | 19 | 19 (100%) |
| Exploratory C, original images | 20 | 20 (100%) |

Three of the five samples show perfect agreement. Any of them alone would have suggested that agreement proves correctness; the largest sample shows that it does not.

### 6.5 Missing, corrupted and conflicting input

**Table 9.** Behaviour when the evidence becomes unreliable. Image probes combine three expanded-validation and three test pages.

<!-- widths: 24,29,47 -->

| Condition | Observed result | Interpretation |
| --- | --- | --- |
| Blank page + question | 6 of 6 answered *Bulunamadı* ("not found") | The model did not invent an amount. This also acts as a small question-only check: without pixels, the question gave no answer |
| Blur, radius 3 px | 2 of 6 correct | All four wrong answers were valid amounts starting with a false 6, for example ₺3.636,91 read as `63.636,91` |
| PSM 11 output missing | 120 of 120 decisions withheld (test) | Safe by design, but the rule then has no value |
| Conflicting amount placed in PSM 11 | 90 of 90 eligible decisions withheld; 30 not applicable (test) | Confirms the conflict logic, not robustness to natural errors |

The blur result matters most. The false 6 appears at the position of the printed ₺, which suggests that the vision model makes the same kind of error as OCR once the page is degraded. All four wrong answers would pass the format gate, the best policy on clean images. The gate's perfect test result therefore does not carry over to poor scans.

### 6.6 Cost in time and memory

![**Figure 9.** (a) Mean time per question with two questions per page. The single OCR pass was not timed separately and is estimated as one third of the three-pass time. (b) Correct minus wrong approvals on the test against time; top left is best.](figures/practical_report/latency.svg)

**Table 10.** Resource measurements.

<!-- widths: 46,22,32 -->

| Measurement | Value | Source |
| --- | ---: | --- |
| Model time per answer, image / OCR text (mean) | 2.09 s / 1.25 s | Held-out test |
| Model time per answer, OCR text (median / 95th percentile) | 1.02 s / 1.60 s | 90 exploratory calls |
| Model time per answer, image (median / 95th percentile) | 2.01 s / 3.05 s | 12 smoke-test calls |
| Three OCR passes per document | 5.54 s | Held-out test |
| Same step in other Colab sessions | 5.93 s and 14.71 s | Exploratory C, expanded |
| Decision rule per answer | 0.0004 s | Held-out test |
| Peak allocated GPU memory | 2.81 GB | Held-out test |
| Total model inference, 120 answers | 200.5 s | Held-out test |

The rule itself is almost free; the OCR it needs is not. Adding the multi-layout check to the image arm raises mean time per question from 2.1 s to 4.9 s and reduces correct approvals from 58 to 27. OCR time varied by a factor of 2.7 between Colab sessions, so the seconds describe these sessions only. Per-answer times, token counts and CPU memory were not saved in the test run, so percentiles come from the other samples.

### 6.7 Exploratory attempts to repair the OCR arm

![**Figure 10.** Paired changes in three later validation samples. Blue questions were fixed and red ones broken; the text gives total correct before and after, and the exact McNemar p value. Samples A, B and C contain different documents and are not a progression.](figures/practical_report/exploratory.svg)

Three ideas were tried after the test, each on 15 new documents. A focused prompt that lists label-matched OCR lines fixed some questions and broke others. A guarded hybrid, which returns the agreed OCR amount directly, broke none and fixed two and three questions. Grayscale, contrast and 2× enlargement changed nothing overall and raised OCR time by 52%. No difference is statistically conclusive, and none of these runs replaces the 35 of 60 test result.

## 7. Failure analysis

### 7.1 One symbol explains the wrong decisions

![**Figure 11.** (a) Crops from two test pages and what was read. (b) What OCR wrote in the position of the printed ₺ in 234 evidence readings from the fresh, expanded and test samples. Red readings turn the currency sign into part of the number.](figures/practical_report/lira_sign.svg)

All reference amounts are printed with ₺ directly before the first digit. Tesseract usually turned the sign into a letter or symbol such as `v`, `b`, `t` or `»`, which is harmless because the parser ignores it. In 37 of 234 readings it wrote a digit instead: 5 in 32 cases, 4 in three and 1 in two. The amount was wrong in all 37 cases. They account for 37 of the 45 wrong evidence amounts.

The effect depends on the document type. It appeared in 30 of 98 contract readings, 7 of 47 offer readings and none of 89 invoice readings. The invoice template prints its totals in bold and right-aligned, which may explain the difference, but this was not tested.

The consequence for the rule is direct. All ten of its wrong decisions on the test, four wrong approvals and six false contradictions, used an evidence amount equal to the reference with one extra leading digit. They come from three contracts: `contract_000063`, `contract_000093` and `contract_000099`.

### 7.2 Agreement between layouts is not independent evidence

![**Figure 12.** (a) Causes of all 25 wrong OCR-arm answers on the test. (b) Joint errors of the OCR layouts on the 40 test questions where all three found an amount, against the number expected if they failed independently.](figures/practical_report/errors_correlation.svg)

Of the 25 wrong OCR-arm answers, 18 have a false leading digit, one has its first digit replaced, two are other values and four are only format errors. Contracts account for 14 errors, all of them false leading digits.

The rule assumed that a second layout would catch such errors. On the 40 test questions where all three layouts found an amount, PSM 11 was wrong six times, and PSM 3 and 6 were wrong on the same six questions. If the layouts failed independently, fewer than one such triple error would be expected. In five of the six cases the layouts also agreed on the same wrong amount. They change how the page is segmented, not how the ₺ glyph is recognised.

### 7.3 A Turkish casing defect makes one field impossible to verify

![**Figure 13.** Evidence available to the multi-layout rule for the 60 test questions. Only the first column can lead to a correct approval, which limits the rule to 29 of 60 before it looks at any answer.](figures/practical_report/evidence_state.svg)

The rule never found evidence for any total-discount question: 0 of 10 on the test and 0 of 17 across the three samples. The offers print *Toplam İskonto* with a dotted capital İ. Python's `casefold()` turns this letter into `i` plus a combining dot, so the printed label no longer equals the search term *toplam iskonto*. `scripts/analyze_results.py` confirms the mismatch on the label text.

This is a software defect found after the test, not a limit of OCR. It costs up to ten approvals per arm, but fixing it could not have prevented the wrong decisions in Section 7.1, which concern other fields. The frozen code and scores are left unchanged. The raw OCR text of the test run was not saved, so the corrected result cannot be computed without a new run.

### 7.4 Incident records

**Table 11.** Three representative failures.

<!-- widths: 15,29,28,28 -->

| Field | A. Wrong answer approved | B. Correct answer contradicted | C. Blurred page |
| --- | --- | --- | --- |
| Trigger | `contract_000093`, contract amount, OCR arm | Same question, image arm | `invoice_000033`, VAT total, blur radius 3 px |
| Observed failure | 41.400.700,47 approved; the page says 1.400.700,47 | Correct 1.400.700,47 marked *contradicted* | 63.636,91 returned; the page says 3.636,91 |
| Where it broke | Perception: ₺ read as 4 in all three layouts | Decision: wrong OCR evidence outranked a correct answer | Perception: ₺ read as 6 by the vision model |
| Severity | High: an amount about 30 times too large looks verified | Medium: needless review and loss of trust | High: the answer passes the format gate |
| Control to test next | Reject evidence whose amount touches an unread currency sign | Treat a contradiction as "ask a person" | Check image quality before approval |

### 7.5 What remains unsolved

No policy has been shown to be both useful and safe on degraded pages. The format gate cannot see a wrong but well-formed amount. Consensus depends on OCR text that fails on half of the contract penalties and nine of ten contract amounts. The multi-layout rule fails where OCR is consistently wrong. The rule also returns a text span, not a position on the page, so *evidence-grounded* here means grounded in OCR text and not in a verified image region.

## 8. Limitations and conclusions

**Limitations.** The test has 30 synthetic pages from repeated templates and covers only six monetary fields. Results depend on one model checkpoint, one OCR engine and one prompt. Blur and blank-page probes cover six pages each and one blur strength. A full question-only run, mismatched image-question pairs and edited amounts were not tested, so the evidence that the model uses the pixels rests on the OCR comparison and the blank pages. The cost model uses assumed cost ratios, and human review is treated as error-free.

**Conclusions supported by the evidence.**

1. For these documents, reading the page image is clearly better than reading its OCR text with the same model.
2. The proposed multi-layout rule improved on a single layout in this sample but lost to simpler controls. The hypothesis that it provides reliable verification is not supported.
3. Its failure has a specific, measured cause: ₺ read as a digit, repeated across layouts that share one OCR engine and one image.
4. Results that look perfect on small validation samples were not reproduced on the larger test. Coverage, approved error and intervals must be reported together.

**Next steps that follow from the failures.** First, repair the İ label matching and save raw OCR text with each run. Second, handle ₺ explicitly before amounts are compared. Third, run question-only, mismatched-image and edited-amount controls, and several blur strengths, on new validation documents. Each change needs a new, untouched sample; the present test set has been seen and can no longer serve as one.

## 9. Reproduction and demonstration

**Table 12.** Commands, from the repository root.

<!-- widths: 49,51 -->

| Command | What it does |
| --- | --- |
| `python -m pip install -r requirements-report.txt` | Installs the pinned packages for analysis and report |
| `python -m unittest discover -s tests` | Tests the parser, both rules, consensus and the reported numbers |
| `python scripts/analyze_results.py` | Recomputes all statistics and checks them against the frozen summary |
| `python scripts/build_report.py` | Runs the analysis, draws all figures and builds this PDF (needs Edge, Chrome or Chromium) |
| `python scripts/demo_saved_results.py` | Small runnable example: replays saved cases on a CPU, offline |

**Full evaluation.** Open `notebooks/06_frozen_final_test.ipynb` in Google Colab with a T4 GPU and run all cells. It downloads 30 images and the model, and writes one ZIP with all rows. Recorded versions are in `requirements-colab.txt`: PyTorch 2.14.1, Transformers 4.57.6, bitsandbytes 0.51.0 and Tesseract 5.3.4. The seed is 42 and the model revision is `66285546d2b821cf421d4f5eb2576359d3770cd3`.

**Limits of reproducibility.** The dataset, the checkpoint and the Colab image are external and can change. The notebook clones the current main branch, so an exact rerun must check out the test commit named on the first page. It also does not pin the model revision when loading. Four-bit GPU inference may differ slightly between library versions. All predictions behind this report are saved in the repository, so its tables and figures do not depend on these services.

**Demonstration.** The replay shows three cases that match the results above. For `invoice_000017`, both arms and all three layouts agree on ₺8.410,13 and the answer is approved (typical case, Section 6.2). For `contract_000093`, the wrong OCR answer is approved and the correct image answer is contradicted (Section 7.1). For a blank page, the model answers *Bulunamadı* (Section 6.5). A 13-second recording, `output/demo/demo_replay.mp4`, is the fallback. Both are replays of saved results, not live inference; the notebook is the live route.

**AI assistance.** AI coding assistants were used for code, analysis scripts, figures and report text. An early assistant task description is kept in `CODEX_TASK_01.md`, and the Git history records the development steps.

## References

<div class="refs" markdown="1">

[1] M. Mathew, D. Karatzas, C. V. Jawahar. "DocVQA: A Dataset for VQA on Document Images." WACV 2021. <https://arxiv.org/abs/2007.00398>

[2] G. Kim et al. "OCR-free Document Understanding Transformer." ECCV 2022. <https://arxiv.org/abs/2111.15664>

[3] S. Bai et al. "Qwen2.5-VL Technical Report." 2025. <https://arxiv.org/abs/2502.13923>

[4] S. Whitehead et al. "Reliable Visual Question Answering: Abstain Rather Than Answer Incorrectly." ECCV 2022. <https://arxiv.org/abs/2204.13631>

[5] T. Srinivasan et al. "Selective 'Selective Prediction': Reducing Unnecessary Abstention in Vision-Language Reasoning." Findings of ACL 2024. <https://arxiv.org/abs/2402.15610>

[6] C. Cosentino, S. Squillace, F. Marozzo. "An Auditable LLM-RAG Architecture for Financial Document Intelligence and Decision Support." Future Internet 18(6), 284, 2026. <https://www.mdpi.com/1999-5903/18/6/284>

[7] Ethosoft. "TR-DocVQA-Synth: A Large-Scale Synthetic Turkish Document Visual Question Answering Dataset." Dataset card, 2026. <https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth>

[8] Y. Geifman, R. El-Yaniv. "Selective Classification for Deep Neural Networks." 2017. <https://arxiv.org/abs/1705.08500>

[9] T. Dettmers, A. Pagnoni, A. Holtzman, L. Zettlemoyer. "QLoRA: Efficient Finetuning of Quantized LLMs." 2023. <https://arxiv.org/abs/2305.14314> (source of the NF4 format; no fine-tuning is done here)

</div>

## Appendix A. Every wrong answer on the held-out test

<!-- widths: 8,16,10,16,18,20,12 -->

<!-- include: results/report_analysis/test_errors.md -->

## Appendix B. Prompt and system card

**Prompt, identical in both arms.** The OCR arm places "OCR metni:" and the PSM 3 text before it.

> Belgedeki soruyu yalnızca verilen kanıta dayanarak yanıtla. Bulamıyorsan 'Bulunamadı' yaz. Kısa, doğrudan bir yanıt ver. Soru: {question}

**Table 13.** System card.

<!-- widths: 24,76 -->

| Item | Content |
| --- | --- |
| Intended use | Research on answer approval for monetary questions on clean, single-page Turkish business documents |
| Out of scope | Payments, bookkeeping, legal decisions, handwriting, multi-page files, other question types |
| Required input | One readable page image and one Turkish question |
| Known failure conditions | ₺ read as a digit (contracts most often), blurred pages, total-discount labels in the current rule |
| Main results | Image arm 58/60; OCR arm 35/60; proposed rule approves 27/60 image answers and contradicts 5 correct ones |
| Weakest group | Contracts: OCR arm 6/20, image arm 18/20 |
| Confidence | The system gives no calibrated probability; *supported* is not a guarantee |
| Privacy | Synthetic data only; no private documents in the repository |
| Fallback | Every withheld or contradicted answer goes to a person, who reads the page |
