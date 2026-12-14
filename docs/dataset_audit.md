# Dataset audit: TR-DocVQA-Synth

Audit date: 14 December 2026. Scope: official repository inspection and a runnable Colab sample audit. The notebook has **not** been executed in Colab or on a GPU.

## Confirmed from the official dataset repository

- License: CC BY 4.0; synthetic Turkish business documents.
- The card reports 15,000 documents and 235,000 QA pairs: train 12,000 / 188,026, validation 1,500 / 23,504, test 1,500 / 23,470. These are publisher counts, not independently recounted here.
- Direct files include `annotations/{train,val,test,all}.jsonl`, `documents/{train_documents,val_documents,test_documents,documents}.jsonl`, `images/{contract,invoice,offer}/`, source records, manifests, and reports.
- QA fields documented and visible in the hosted preview: `question_id`, `document_id`, `document_type`, `image_path`, `question`, `answer`, `field`, `split`. The document metadata has additional source paths and `num_questions`; it is a different schema.
- The hosted preview shows real contract rows, e.g. `contract_000003_q009` asks “Sözleşme bedeli kaç TL’dir?” with answer “₺1.091.897,32”, field `contract_amount`, and image path `images/contract/contract_000003.png`. This verifies a finance-related amount field and the path convention, but does not verify image accessibility.
- The dataset viewer reports a `CastError` caused by mixing QA and document metadata schemas. Use direct JSONL files, not `load_dataset` auto-discovery.

## Audit to run in Colab

`notebooks/00_dataset_audit.ipynb` streams 8 QA records from each split (24 total), reports schemas, labels and field/question-type frequencies, missing values, repeated question IDs, repeated document IDs **within and across the sample splits**, numeric-looking answers, evidence-like keys, and three actual images with their QA pairs. It checks sampled image URLs. It also fetches a small number of document metadata records to compare schemas. Sample results must not be extrapolated to the full dataset.

Full split integrity and duplicate IDs require streaming all 235,000 annotation lines, plus document-level split and image checks. That is a later optional audit, not a result claimed here. The dataset is about 5.15 GB, including about 4.98 GB of images; downloading all images is unnecessary for this sample. Direct annotation JSONL totals about 59.5 MB for `all`, with train 47.6 MB and val/test about 5.9 MB each.

## Feasibility decision

**Feasible for a small document image + text pilot**, conditional on the Colab notebook confirming direct file access and image rendering. Invoice and offer totals, VAT, quantities, unit prices, dates and IDs can support deterministic consistency checks against source records. The current QA `field` identifies a source field, but no page region or bounding-box evidence is confirmed; visual evidence grounding would need new annotations or derived OCR locations. Synthetic source records may make leakage easy, so document-level split integrity and template overlap need full checks before reporting model performance. No model training or GPU run was performed.

## Sources

- [Dataset card](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth)
- [Repository tree](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main)
- [Annotation files](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/annotations)
- [Document metadata files](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/documents)
- [Image tree](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/images)
- [Source records](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/source_records)
