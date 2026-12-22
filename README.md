# Evidence-Grounded Multimodal Financial Document Intelligence for SMEs

**YZM5110 – Multimodal Learning | Practical Project | Independent academic pilot**

## Research goal
Develop and evaluate an evidence-grounded financial document understanding prototype. The system will answer financial questions about Turkish commercial document images and distinguish extracted evidence from independently computed results.

**Research question:** Does combining document images with natural-language questions improve financial information retrieval, and can a verification layer reduce unsupported or inconsistent numeric answers?

## Dataset
[TR-DocVQA-Synth](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth) supplies synthetic Turkish invoice, offer and contract images with question-answer annotations. Direct file access, sample image/annotation correspondence, labels, split boundaries and licensing were audited in [the dataset audit](docs/dataset_audit.md). Results do not establish performance on real business documents.

## Modalities
- Document image (visual / layout evidence)
- Natural-language question or purchasing rule (text)

Note: The project must demonstrate that each modality contributes beyond a single-modality baseline.

## Evaluations
1. OCR-text-only reference baseline.
2. Image + question multimodal baseline.
3. Proposed evidence-grounded verification method.
4. Ablation of the verification method.
5. Missing / blurred / conflicting input tests.
6. Accuracy, numeric consistency, latency and failure analysis.

The frozen held-out test used 30 documents and 60 selected monetary questions. The image arm answered 58/60 and the OCR arm 35/60 correctly. The proposed verifier did not outperform a simpler consensus control. [Final test results](docs/final_test_results.md) and all prediction rows are committed. Later OCR experiments are exploratory validation studies, separate from the frozen test.

## Final report and demonstration

- [Report source](reports/practical_report.md); build the PDF with `python -m pip install -r requirements-report.txt` and `python scripts/build_report.py`. The build needs an installed Edge, Chrome or Chromium (set `REPORT_BROWSER` if it is not found). Output: `output/pdf/İPEK_YZM5110_Practical.pdf`.
- [Analysis script](scripts/analyze_results.py) recomputes every reported number from the committed prediction rows, checks it against the frozen test summary, and writes [`results/report_analysis/`](results/report_analysis/analysis.json). No GPU or network is needed.
- [Figure generator](scripts/build_report_figures.py) draws the 13 report figures from that analysis.
- Main post hoc findings: all ten wrong decisions of the multi-layout rule on the test come from OCR reading the ₺ sign as a digit, and a dotted-capital-İ casing defect in the label matching left all total-discount questions without evidence. The frozen rule and scores are unchanged.
- [Demo instructions](docs/demo_instructions.md); replay saved results with `python scripts/demo_saved_results.py` or build an annotated GIF with `python scripts/build_demo_gif.py`.
- [Demo page](output/demo/demo_interface.html) shows five saved cases step by step: model answer, OCR evidence and decision. GitHub shows only its source, so download the file and open it in a browser; it needs no network or GPU. It replays saved results and is not live model inference. Rebuild it with `python scripts/build_demo_interface.py --pages <folder>`; the script header names the three dataset images it needs.
- [Demo video](output/demo/demo_replay.mp4) is a 13-second annotated replay of saved results, with a typical case, a verifier failure, and a missing-input case. It is a fallback for presenting the evaluation, not live model inference. Rebuild it with `python scripts/build_demo_video.py` after installing `requirements-demo-video.txt`.
- [Held-out test analysis](docs/final_test_results.md): the multi-layout verifier did not outperform simple prediction consensus and made false contradiction decisions.
- Post-test exploratory OCR studies: [focused input](docs/ocr_improvement_validation_results.md), [guarded hybrid](docs/ocr_hybrid_validation_results.md), and [image preprocessing](docs/ocr_preprocessing_validation_results.md). These use separate validation samples and do not replace the frozen 35/60 OCR test result.

## Reproducibility
The repository includes executed Colab notebooks, version and seed metadata, data-access instructions, test scripts, saved predictions, and an offline demo. Run `python -m unittest discover -s tests` for the unit tests. Build the report with `python scripts/build_report.py`; run the saved-results demo with `python scripts/demo_saved_results.py`. Full model inference requires a Colab GPU, network access to the public dataset and checkpoint, and the versions in [`requirements-colab.txt`](requirements-colab.txt). The notebook clones the main branch; to repeat the held-out test exactly, check out commit `54dbde17673ee92b7ede840997a299ca04a50062`. The submitted source is pinned by tag `practical-2026-v4`; the demo page and the follow-up run were added to `main` after that tag.

**Submission:** 23 December 2026. Report: `İPEK_YZM5110_Practical.pdf`.

Do not commit downloaded data, credentials, or user/company financial documents. Check dataset/model terms before use.

## Milestones
- [x] Verify direct dataset access and inspect 24 sampled QA records and three contract document images (limited audit; see docs/dataset_audit.md).
- [x] Execute a 12-question validation smoke test on Colab GPU across invoice, offer and contract documents.
- [x] Rerun amount scoring and save prediction CSV and summary JSON in `results/baseline_smoke/`.
- [x] Run the evidence verification smoke test and save decisions; the first verifier did not improve reliability.
- [x] Diagnose OCR failures and freeze a more conservative multi-layout verifier on six development documents.
- [x] Run the frozen verifier on six new validation documents and save predictions and decisions.
- [x] Run expanded validation, ablation, degraded-input and resource measurements; see `docs/expanded_validation_results.md`.
- [x] Draft a bounded novelty statement and closest-work comparison.
- [x] Implement a simple prediction-consensus control and freeze the final test protocol.
- [x] Execute the frozen held-out test once and save all outputs.
- [x] Draft the academic PDF report and saved-results demo, including the negative result.
- [x] Build and visually inspect the report, generate the demo fallback, and run final local reproducibility checks.
- [ ] Upload the PDF and demo fallback to the course submission system.

## Notebook status
- [Dataset audit notebook](notebooks/00_dataset_audit.ipynb): direct validation of dataset access, recorded Colab outputs.
- [Baseline comparison notebook](notebooks/01_colab_baseline_ocr_vs_image.ipynb): executed on Colab GPU for a small validation comparison using the same quantized Qwen2.5-VL-3B checkpoint. Corrected numeric scoring was rerun; validation smoke-test artifacts are committed.
- [Baseline protocol](docs/baseline_protocol.md), [answer metrics](src/metrics.py), and [unit tests](tests/test_metrics.py).
- [Evidence verification notebook](notebooks/02_evidence_verification.ipynb), [protocol](docs/verification_protocol.md), and [verifier tests](tests/test_verification.py): run on Colab CPU; observed decisions in `results/verification_smoke/`. First verifier failed to catch the OCR errors.
- [OCR failure diagnostic notebook](notebooks/03_ocr_failure_diagnostics.ipynb): run on CPU; summary in [failure analysis](docs/ocr_failure_analysis.md).
- [Fresh-document validation notebook](notebooks/04_fresh_validation_multilayout.ipynb): executed on GPU; see [fresh-document results](docs/verification_v2_results.md) and `results/verification_v2_fresh/`.
- [Expanded validation notebook](notebooks/05_expanded_validation_robustness.ipynb) and [protocol](docs/expanded_validation_protocol.md): executed on Colab GPU; see [observed results](docs/expanded_validation_results.md).
- [Related work and novelty statement](docs/novelty_and_related_work.md): drafted with explicit limitations and the experiment needed to test the claim.
- [Frozen final test notebook](notebooks/06_frozen_final_test.ipynb) and [protocol](docs/final_test_protocol.md): executed once; see [final test results](docs/final_test_results.md). The [consensus control](src/consensus.py) outperformed the multi-layout rule in this selected test sample.

- [OCR improvement notebooks](notebooks/07_ocr_input_improvement_validation.ipynb), [hybrid validation](notebooks/08_ocr_hybrid_validation.ipynb), and [preprocessing validation](notebooks/09_ocr_preprocessing_validation.ipynb): executed on separate post-test validation slices; results linked above.
- [Follow-up validation notebook](notebooks/10_followup_validation.ipynb) and [protocol](docs/followup_protocol.md): executed on Colab GPU on 22 December 2026, after the report was finished. It tests a [repaired verifier](src/verification_v3.py), missing-modality controls and four blur levels on 45 new validation documents (90 questions). The report does not include this run, and the held-out test stays unchanged. The results are in the notebook outputs; the prediction rows are not committed.
  - Clean pages: the image arm answered 79/90 and the OCR arm 56/90 correctly.
  - Without a page, or with the page of another document, the model answered 0/90 correctly.
  - From 1 px to 4 px blur, the image arm fell from 80/90 to 9/90 and the OCR arm from 51/90 to 0/90.
  - On clean pages, over both arms, the repaired verifier made 2 wrong decisions instead of 6 and approved 98 correct answers instead of 93. The consensus control was still better, with 0 wrong decisions and 104 correct approvals.
