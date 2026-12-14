# Codex Task 01 — Dataset Audit First

## Context
Project: **Evidence-Grounded Multimodal Financial Document Intelligence for SMEs**
Course: YZM5110 Multimodal Learning (Practical Project)
Deadline: 23 December 2026
Repository: i-Emin/multimodal-financial-document-intelligence

This is an **independent academic pilot**. Do not include any prior product branding in code, notebooks, documentation, or UI.

## Goal of this task
Create a reproducible **Google Colab dataset audit** for:
https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth

Do not begin model training in this task.

## Requirements
1. Inspect repository files and official dataset repository structure, direct files, schema, license, and data splits.
2. Make `notebooks/00_dataset_audit.ipynb` work on Colab using a limited sample (20–30 records). Avoid downloading the full dataset where possible; if unavoidable, explain the resource constraint.
3. Inspect real annotations and image paths, and render 3 example documents with question/answer pairs. Never fabricate schema or example results.
4. Audit document IDs and train/validation/test splits, labels, duplicate IDs, question types, evidence fields (if any), numeric fields, and what information could support finance-specific verification.
5. Produce `docs/dataset_audit.md` with confirmed observations, limitations, source URLs and a feasibility decision.
6. Pin dependencies in `requirements.txt`, set seeds when randomness exists, and add safe `.gitignore` entries to exclude downloaded data and private documents.
7. Clearly report what was tested locally versus what must be run in Colab; do not state that a GPU run occurred unless it did.

## Project requirements for later phases
- Two modalities: document image + natural-language text.
- Simple reference baseline and appropriate unimodal comparisons.
- Novelty claim grounded in closely related systems.
- Proposed evidence-grounded financial verification module, ablation and corrupted/missing/conflicting input tests.
- Quality/resource measurements and failure analysis.
- Public runnable repo, academic PDF report and demo.

Do not treat an API wrapper, UI-only implementation, or pre-trained model alone as sufficient novelty.

## Definition of done
Return the links to notebook and audit report plus exact Colab run instructions. Report any data-access or schema blocker explicitly. Ask for GPU output only after the notebook is in a runnable state.
