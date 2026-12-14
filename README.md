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

Results are **not yet available**. No training or evaluation is claimed in this README.

## Reproducibility
The final repository will include notebooks, package versions, fixed seeds, data-access instructions, test scripts, configuration, anonymized results, and an executable demo.

**Submission:** 23 December 2026. Report: `Ipek_YZM5110_Practical.pdf`.

Do not commit downloaded data, credentials, or user/company financial documents. Check dataset/model terms before use.

## Milestones
- [ ] Verify dataset and inspect 20–30 real records.
- [ ] Implement minimal working baseline.
- [ ] Validate output against ground truth.
- [ ] Add evidence-grounded verification and ablation.
- [ ] Report, demonstration and final reproducibility check.
