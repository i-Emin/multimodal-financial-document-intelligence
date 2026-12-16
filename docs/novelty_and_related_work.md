# Closest work and contribution statement

**Draft date:** 16 December 2026. This is a scoped academic contribution statement, not a claim of first use or state-of-the-art performance. The held-out test has now been run once; see [final results](final_test_results.md).

## Intended use and problem

A Turkish SME user has an invoice, offer or contract image and asks for a monetary field. The current prototype returns a value from an image-question model or an OCR-text-question baseline. A wrong amount can differ by an extra leading digit while still looking plausible. Success means answering correctly **or explicitly withholding approval when the available evidence is insufficient or conflicting**, with measured answer coverage, error among approved answers, false contradiction of correct answers, and resource cost.

## Closest alternatives

| Work | What it contributes | Relationship to this project | Gap in this setting |
| --- | --- | --- | --- |
| [DocVQA (Mathew et al., WACV 2021)](https://openaccess.thecvf.com/content/WACV2021/papers/Mathew_DocVQA_A_Dataset_for_VQA_on_Document_Images_WACV_2021_paper.pdf) | Document-image question answering dataset and baselines | Establishes the document image + question task | Does not supply a Turkish commercial amount approval rule for this dataset |
| [Donut (Kim et al., ECCV 2022)](https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136880493.pdf) | OCR-free document understanding model motivated partly by OCR error propagation | Explains why an OCR-based checker can share errors with an OCR baseline | A model architecture, not a measured post-answer corroboration rule for these monetary fields |
| [Qwen2.5-VL technical report (Bai et al., 2025)](https://arxiv.org/abs/2502.13923) | General vision-language model with document parsing and structured extraction capabilities | Supplies the frozen image-question baseline in this pilot | A pretrained model alone is not the project's contribution |
| [Reliable VQA (Whitehead et al., ECCV 2022)](https://arxiv.org/abs/2204.13631) | Abstention and explicit risk–coverage evaluation for VQA | Establishes that selective answering is prior work and that coverage must accompany error rate | Does not test question-conditioned OCR field amounts on these Turkish business documents |
| [ReCoVERR (Srinivasan et al., ACL Findings 2024)](https://arxiv.org/abs/2402.15610) | Searches for extra visual evidence to reduce unnecessary abstention | Closest conceptual precedent for additional evidence after an uncertain VLM answer | Uses different VQA tasks and an LLM-driven evidence search; our small rule is simpler and less capable |
| [Auditable financial document RAG (Cosentino et al., Future Internet 2026)](https://www.mdpi.com/1999-5903/18/6/284) | Evidence-linked, auditable financial document analysis with numerical validation | Shows that financial evidence checking itself is prior work | Different retrieval/RAG setting; does not establish this image/QA/OCR trade-off on the selected Turkish dataset |

The [TR-DocVQA-Synth dataset card](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth) describes synthetic Turkish invoices, offers and contracts. Synthetic data and selected monetary questions limit deployment claims.

## Four-part contribution statement

1. **Unresolved local problem:** In this Turkish image-document setting, OCR and an OCR-conditioned answerer can share a leading-digit error. A checker that trusts one OCR pass may endorse a wrong amount or reject a correct image answer. The observed development failure is documented in [OCR failure analysis](ocr_failure_analysis.md).
2. **Specific development:** A question-conditioned monetary field checker extracts a labeled amount from three Tesseract page segmentation layouts and approves an answer only when the sparse layout agrees with another layout without conflict. Otherwise it abstains. This is a small, transparent **system rule**, not a new foundation model or a claim that multi-layout OCR is globally new. See [implementation](../src/verification_v2.py).
3. **Why two modalities matter:** The image-question model can answer when OCR text contains digit errors, while OCR provides explicit textual evidence that can sometimes contradict a model answer. The modalities can also share errors; their contribution must be measured, not presumed. The OCR-text arm is a controlled comparison.
4. **Decisive experiment:** Compare image-question and OCR-text-question raw amount accuracy; single-layout versus multi-layout approval on fixed model predictions; approval coverage, error among approved answers, wrong-answer contradiction, false contradiction, degraded/missing/conflicting input behavior, and end-to-end resource cost. Use document-disjoint validation for design and then an untouched test split once all choices are fixed.

## Current evidence and claim boundary

The [expanded validation run](expanded_validation_results.md) used 15 documents and 30 selected monetary questions. The multi-layout rule approved 14/30 OCR answers and 20/30 image answers, all correct **in this sample**, but falsely contradicted one correct image answer. It also required about 14.7 seconds of three-pass OCR per document. These results support a study of the **selective reliability and cost trade-off**; they do not establish reliable financial verification, a general performance gain, or novelty of abstention itself.

The final test rejects a strong reliability or improvement claim for the multi-layout rule. It approved four wrong OCR answers and falsely contradicted five correct image answers. Simple prediction consensus had higher approval coverage with no observed approved error on this selected sample. The contribution to report is the controlled comparison and negative analysis of correlated OCR evidence, not a superior verification algorithm.

## Required control and finalization

A simple [prediction-consensus control](../src/consensus.py) is now implemented and retrospectively evaluated on the same 30 validation questions. It approved 17/30 answers in each arm, all correct in this sample. The multi-layout rule approved fewer OCR answers (14/30), and three more image answers (20/30) while falsely contradicting one correct image answer. This weakens any claim of a general reliability gain. Freeze both controls and the final decision policy before opening the held-out test. Report per-document-type counts and failures, not only aggregate percentages. Record repository commit, model revision, dependencies, seeds, package versions, runtime, and the distinction between model latency and OCR latency. The final report should not describe the component as an independent evidence oracle.
