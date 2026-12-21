# Evidence-Grounded Monetary Question Answering on Synthetic Turkish Business Documents

**YZM5110 Multimodal Learning - Practical Project**

**Author:** İPEK

**Date:** 17 December 2026

**Repository:** https://github.com/i-Emin/multimodal-financial-document-intelligence

**Colab final-test run code commit:** 54dbde17673ee92b7ede840997a299ca04a50062

## Abstract

This project studies monetary question answering over synthetic Turkish invoices, offers, and contracts. A frozen Qwen2.5-VL-3B model answers from either a document image plus question or OCR text plus the same question. A transparent verifier then tries to approve, contradict, or abstain on the answer using question-conditioned amounts from three OCR page segmentation modes. The hypothesis was that multi-layout OCR corroboration would improve selective reliability beyond simpler controls. On a held-out, selected test sample of 30 documents and 60 monetary questions, image answers had 58/60 strict amount accuracy and OCR-text answers 35/60. The proposed verifier approved 27/60 image answers, all correct, but falsely contradicted five correct image answers. It approved 27/60 OCR answers, four of them wrong. A simple agreement control approved 35/60 in each arm, all correct on this sample. The stronger reliability hypothesis is therefore not supported. Correlated OCR errors and limited coverage are the main observed limitations.

## 1. Problem, intended use, and success criteria

A small-business user may have a Turkish commercial document image and ask for a payable amount, VAT total, subtotal, discount, contract amount, or penalty. A plausible answer with an extra digit could be costly. The intended prototype provides an answer and a separate approval decision. It is a research system, not a tool for financial or legal decisions.

The measurable outcomes are strict Turkish amount accuracy within 0.01 TL, approval coverage, error among approved answers, wrong-answer contradiction and abstention, false contradiction of correct answers, and inference/resource cost. A useful verifier must be evaluated against simple controls at comparable coverage. A negative result remains informative if the failure mode is identified.

## 2. Related work and scoped contribution

| Alternative | What it can do | Gap for this setting | Difference in this project |
| --- | --- | --- | --- |
| DocVQA [1] | Benchmarks image-plus-question answers | Does not test Turkish commercial amount approval | Measures both answer accuracy and approval error on selected Turkish documents |
| Donut [2] | Understands documents without OCR | Does not evaluate an OCR-based post-answer check | Measures where OCR errors propagate into the check |
| Qwen2.5-VL [3] | Parses documents with a pretrained visual model | A model alone does not verify a monetary answer | Uses one frozen checkpoint for image and OCR-text comparisons |
| Reliable VQA [4] | Studies abstention and risk versus coverage | Does not test question-conditioned OCR amounts here | Measures coverage, wrong approvals, and false contradictions |
| ReCoVERR [5] | Seeks more visual evidence before abstention | Different VQA setting and evidence-search method | Tests a small, explicit field-matching rule and its limits |
| Financial document RAG [6] | Links financial answers to retrieved evidence | Different retrieval setting | Tests image, question, and OCR evidence on one-page synthetic documents |

The specific experimental contribution is a transparent, question-conditioned multi-layout OCR corroboration rule and a controlled measurement of its failure under correlated Turkish monetary OCR errors. The project does not claim that OCR corroboration or selective prediction is globally new. The final test challenges the proposed benefit, so the contribution is primarily an empirical negative finding and reproducible failure analysis.

**Four-part novelty statement**

- **1. Unresolved problem:** A plausible monetary answer can contain a shared OCR digit error, and an OCR-based check may endorse it or challenge a correct image answer. The closest alternatives do not establish this error and approval trade-off for the selected Turkish document task.
- **2. Specific development:** We implemented a question-conditioned rule that extracts labeled amounts from three Tesseract layouts, returns supported/contradicted/insufficient evidence, and exposes the matched text. It is a transparent system component, not a new foundation model.
- **3. Why multimodal:** The page image can preserve digits and layout lost in OCR text, while the Turkish question identifies the requested field. Comparing image-question and OCR-text-question paths with the same frozen model tests their contributions.
- **4. Decisive experiment:** Freeze the rule on validation, then compare image and OCR raw answers, single- versus multi-layout checking, a simple prediction-consensus control, approval errors and coverage, degraded/missing/conflicting evidence, and resource cost on an untouched 60-question test.

## 3. Data, modalities, and access

TR-DocVQA-Synth [7] is a CC BY 4.0 synthetic Turkish document dataset. Its card reports 15,000 images and 235,000 question-answer pairs over invoices, offers, and contracts. We use direct JSONL annotations because the hosted viewer has a mixed-schema casting error. A limited audit read 24 QA rows and rendered three images. Later validation runs included all three document families. The released structured source records are not supplied to the answer model or verifier.

The image modality supplies page pixels and layout. The text modality supplies the Turkish question. In the OCR baseline, Tesseract converts image text into a textual context; the same question is then given to the same Qwen checkpoint. In the image arm, the model receives the image and question directly. The verifier uses the question, predicted answer, and OCR text. Dataset field labels and reference answers are used only for evaluation. No component was trained or fine-tuned; the pretrained model remained frozen.

The synthetic documents avoid real private financial records, but their generated templates and amounts may not represent real SME documents. Downloaded images and private documents are excluded from Git tracking. The dataset license and access path are documented in the repository.

## 4. System design

![Figure 1. The image and question feed the frozen visual answer path; Tesseract supplies the parallel OCR answer and evidence decision paths.](figures/practical_report/architecture.svg)

The pipeline is: document image and question -> frozen Qwen answer -> optional evidence check -> supported, contradicted, or insufficient evidence. The OCR-text arm instead feeds Turkish Tesseract text and the same question to Qwen. The monetary parser handles Turkish thousands separators and decimal commas and rejects ambiguous strings.

The proposed checker identifies an expected field label from the question. For each Tesseract page segmentation mode (PSM 3, 6, 11), it takes the first nearby labeled amount. It approves or contradicts only when PSM 11 and at least one of PSM 3 or 6 agree and no extracted candidates conflict; otherwise it abstains. This rule was fixed before the held-out test. A single-layout checker and a prediction-agreement abstention control are compared on identical model outputs. The latter approves when OCR-text and image predictions parse to the same amount.

## 5. Experimental protocol

Development used validation documents only. The first 12-question smoke test exposed incorrect OCR digits; a six-document diagnostic run showed that PSM 3 and 6 sometimes share the same leading-digit error. A later 15-document validation run measured ablations and degraded inputs. The final test notebook selected the first ten document IDs per family from the official test JSONL, then two monetary questions per document: 30 documents, 60 questions. The test split was opened once after the rule and controls were frozen.

The model was Qwen/Qwen2.5-VL-3B-Instruct with NF4 four-bit quantization, deterministic generation, and seed 42. The run recorded model revision 66285546d2b821cf421d4f5eb2576359d3770cd3 and repository commit 54dbde17673ee92b7ede840997a299ca04a50062. The test used PyTorch/Transformers on Colab GPU and Turkish Tesseract 5.3.4. Version details are in results/final_test/verification_v2_summary.json. Random repetition was not performed because inference was deterministic and the Colab budget was limited; this does not remove sampling uncertainty.

## 6. Held-out results

![Figure 2. Raw answer accuracy and approved-answer composition on the same 60 held-out questions. Green is correct approved; red is wrong approved.](figures/practical_report/final_test.svg)

| Method and arm | Raw correct | Approved | Correct among approved | False contradictions of correct answers |
| --- | --- | --- | --- | --- |
| Always accept, OCR | 35/60 | 60/60 | 35/60 | n/a |
| Always accept, image | 58/60 | 60/60 | 58/60 | n/a |
| Single-layout, OCR | 35/60 | 28/60 | 19/28 | 0/35 |
| Single-layout, image | 58/60 | 19/60 | 19/19 | 9/58 |
| Multi-layout, OCR | 35/60 | 27/60 | 23/27 | 1/35 |
| Multi-layout, image | 58/60 | 27/60 | 27/27 | 5/58 |
| Prediction consensus, OCR | 35/60 | 35/60 | 35/35 | 0 (abstention only) |
| Prediction consensus, image | 58/60 | 35/60 | 35/35 | 0 (abstention only) |

The multi-layout checker contradicted 6/25 wrong OCR answers and abstained on 15/25. It approved four wrong OCR answers. The consensus control achieved greater coverage and no observed approved error on this selected sample. Agreement can still share model errors and is not a general correctness certificate.

Two image outputs were scored wrong because their decimal punctuation was malformed, although the digit sequences resembled the reference. The strict parser and metric were not changed after viewing the test. This highlights that answer-format validity and semantic amount extraction should be reported separately in future work.

## 7. Resource and failure analysis

Mean model inference was 1.25 seconds per OCR-text answer and 2.09 seconds per image answer; total model inference wall time was 200.49 seconds. Three-pass OCR averaged 5.54 seconds per document. The checker itself averaged 0.00038 seconds per answer. Peak allocated PyTorch GPU memory was 2.81 GB, which excludes CPU RAM and other process memory. OCR is the major added runtime cost.

Contract_000093 and contract_000099 illustrate the central failure: multiple OCR layouts repeated the same extra-leading-digit error. The checker approved the wrong OCR answer and contradicted the correct image answer. Contract_000063 is another false contradiction of a correct answer. In three blurred-image probes, only one amount remained correct; the two failures changed the amount. On three blank-page probes, the model returned "Bulunamadı" for all; these were scored zero for amount accuracy but are appropriate no-evidence responses. Removing PSM 11 made all checker decisions insufficient evidence by design. Synthetic conflicting PSM 11 amounts led to abstention on eligible examples, but this does not establish robustness to natural corruption.

## 8. Post-test exploratory OCR studies

After inspecting the held-out test, three additional validation studies assessed possible OCR improvements on **separate** sets of 15 documents and 30 monetary questions each. These were exploratory and do not change the frozen 35/60 OCR test score. A question-focused OCR prompt improved its own paired sample from 20/30 to 23/30, with five wins and two losses. A guarded hybrid that directly formats a field amount only when PSM 11 and another layout agree scored 25/30 versus 23/30 for the original OCR prompt on a second sample, with two wins and no losses against that prompt. On a third sample, grayscale, autocontrast and 2x enlargement left hybrid accuracy unchanged at 24/30, while three-pass OCR time for 15 documents rose from 88.97 to 135.31 seconds. The samples differ, so their raw scores should not be read as a single improving trend. Correlated OCR errors persist; the global preprocessing transform was rejected. Full paired outputs and analyses are linked in the repository README.

![Figure 3. Paired OCR comparisons within three separate validation cohorts; bar heights across panels must not be compared as a progression.](figures/practical_report/exploratory_ocr.svg)

## 9. Limitations and conclusion

The final sample is small and deliberately restricted to monetary questions from synthetic templates. Its high image accuracy does not establish performance on arbitrary business documents. Multi-layout OCR outputs are correlated, so agreement is not independent evidence. The checker has limited coverage and can falsely contradict correct answers. The final result rejects the strong hypothesis that this implementation reliably verifies financial answers or outperforms a simple agreement control. The study instead documents a measurable failure mode and the importance of reporting approval coverage, false contradictions, and resource cost alongside accuracy.

## Reproduction and demonstration

Use the public repository above. The final test procedure is frozen in notebooks/06_frozen_final_test.ipynb and docs/final_test_protocol.md. Run it in Colab with a T4 GPU; the notebook downloads only selected images and writes a ZIP with predictions, controls, perturbations, resource measurements, and version metadata. Saved results are in results/final_test/. Run `python -m unittest discover -s tests` for parsing and verifier checks. The demo script in scripts/demo_saved_results.py displays a typical correct case and the contract_000093 failure from saved results without a GPU; it uses no external service.

## References

[1] Mathew et al., "DocVQA: A Dataset for VQA on Document Images," WACV 2021. https://openaccess.thecvf.com/content/WACV2021/papers/Mathew_DocVQA_A_Dataset_for_VQA_on_Document_Images_WACV_2021_paper.pdf

[2] Kim et al., "OCR-free Document Understanding Transformer," ECCV 2022. https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136880493.pdf

[3] Bai et al., "Qwen2.5-VL Technical Report," 2025. https://arxiv.org/abs/2502.13923

[4] Whitehead et al., "Reliable Visual Question Answering," ECCV 2022. https://arxiv.org/abs/2204.13631

[5] Srinivasan et al., "Selective Selective Prediction," ACL Findings 2024. https://arxiv.org/abs/2402.15610

[6] Cosentino et al., "An Auditable LLM-RAG Architecture for Financial Document Intelligence and Decision Support," Future Internet 2026. https://www.mdpi.com/1999-5903/18/6/284

[7] Ethosoft, "TR-DocVQA-Synth" dataset card. https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth


