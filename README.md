# Evidence-Grounded Multimodal Financial Document Intelligence for SMEs

**YZM5110 – Multimodal Learning | Practical Project | Independent academic pilot**

## Research goal
Develop and evaluate an evidence-grounded financial document understanding prototype. The system will answer financial questions about Turkish commercial document images and distinguish extracted evidence from independently computed results.

**Research question:** Does combining document images with natural-language questions improve financial information retrieval, and can a verification layer reduce unsupported or inconsistent numeric answers?

## Dataset
Candidate: [TR-DocVQA-Synth](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth). **First milestone: verify direct file access, image/annotation correspondence, labels, split boundaries, and licensing.** Do not assume the dataset supports all proposed tasks without inspecting actual records.

## Modalities
- Document image (visual / layout evidence)
- Natural-language question or purchasing rule (text)

Note: The project must demonstrate that each modality contributes beyond a single-modality baseline.

## Planned evaluations
1. OCR-text-only reference baseline.
2. Image + question multimodal baseline.
3. Proposed evidence-grounded verification method.
4. Ablation of the verification method.
5. Missing / blurred / conflicting input tests.
6. Accuracy, numeric consistency, latency and failure analysis.

A 12-question validation smoke test has been run on Colab GPU. See [baseline protocol and observed results](docs/baseline_protocol.md). These results are preliminary; no training or held-out test evaluation is claimed.

## Final report and demonstration

- [Report source](reports/practical_report.md); build the PDF and its three figures with `python -m pip install -r requirements-report.txt` and `python scripts/build_report.py`. Output: `output/pdf/İPEK_YZM5110_Practical.pdf`.
- [Figure generator](scripts/build_report_figures.py) reads the saved result summaries and creates the architecture, held-out test, and exploratory OCR charts.
- [Demo instructions](docs/demo_instructions.md); replay saved results with `python scripts/demo_saved_results.py` or build an annotated GIF with `python scripts/build_demo_gif.py`.
- [Held-out test analysis](docs/final_test_results.md): the multi-layout verifier did not outperform simple prediction consensus and made false contradiction decisions.
- Post-test exploratory OCR studies: [focused input](docs/ocr_improvement_validation_results.md), [guarded hybrid](docs/ocr_hybrid_validation_results.md), and [image preprocessing](docs/ocr_preprocessing_validation_results.md). These use separate validation samples and do not replace the frozen 35/60 OCR test result.

## Reproducibility
The final repository will include notebooks, package versions, fixed seeds, data-access instructions, test scripts, configuration, anonymized results, and an executable demo.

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
- [ ] Review final submission metadata, confirm the author surname and upload the PDF and demo fallback.
- [ ] Report, demonstration and final reproducibility check.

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
