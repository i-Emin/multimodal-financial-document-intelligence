# Dataset audit: TR-DocVQA-Synth

Audit date: 14 December 2026. Scope: official repository inspection and the Colab run saved in the notebook. The notebook ran on Colab; no GPU use or model training is evidenced.

## Confirmed from the official dataset repository

- License: CC BY 4.0; synthetic Turkish business documents.
- The card reports 15,000 documents and 235,000 QA pairs: train 12,000 / 188,026, validation 1,500 / 23,504, test 1,500 / 23,470. These are publisher counts, not independently recounted here.
- Direct files include `annotations/{train,val,test,all}.jsonl`, `documents/{train_documents,val_documents,test_documents,documents}.jsonl`, `images/{contract,invoice,offer}/`, source records, manifests, and reports.
- QA fields documented and visible in the hosted preview: `question_id`, `document_id`, `document_type`, `image_path`, `question`, `answer`, `field`, `split`. The document metadata has additional source paths and `num_questions`; it is a different schema.
- The hosted preview shows real contract rows, e.g. `contract_000003_q009` asks “Sözleşme bedeli kaç TL’dir?” with answer “₺1.091.897,32”, field `contract_amount`, and image path `images/contract/contract_000003.png`. This verifies a finance-related amount field and the path convention. Image accessibility was subsequently confirmed for three sampled contract documents in Colab.
- The dataset viewer reports a `CastError` caused by mixing QA and document metadata schemas. Use direct JSONL files, not `load_dataset` auto-discovery.

## Observed Colab results (saved notebook outputs, 14 December 2026)

- Direct JSONL access succeeded: 8 QA rows each from train, val and test, plus three document metadata rows per split. The QA keys matched across the three sampled splits; metadata has additional source-path and `num_questions` keys.
- All 24 sampled QA records were contracts, representing three documents (`contract_000003`, `contract_000001`, `contract_000002`). This first-row sample does **not** assess invoices or offers. It contains the first eight field types for each document: contract number/date/type, two party names, two VKNs and subject.
- No sampled QA field was blank, no question ID repeated, and no document ID crossed splits. Each document ID appeared eight times because it has eight sampled questions. These are sample-only findings, not full-corpus integrity results.
- No evidence, bounding-box, page or span key appeared in the sampled QA schema. Twelve answers contained digits (contract numbers, dates and VKNs); the sampled questions did not reach contract monetary fields.
- Three direct image URLs loaded and displayed with QA pairs. Their sizes were 2480×3508, 2480×3590 and 2480×3508 pixels, all RGB.
- The first Colab run reported a dependency conflict with `requests==2.32.3`. After the pin was updated to `2.34.2`, the saved second run completed the install cell (execution 5) with no output, followed by successful audit and image cells (executions 6–8).

## Notebook method

`notebooks/00_dataset_audit.ipynb` streams 8 QA records from each split (24 total), reports schemas, labels and field/question-type frequencies, missing values, repeated question IDs, repeated document IDs **within and across the sample splits**, numeric-looking answers, evidence-like keys, and three actual images with their QA pairs. It checks sampled image URLs. It also fetches a small number of document metadata records to compare schemas. Sample results must not be extrapolated to the full dataset.

Full split integrity and duplicate IDs require streaming all 235,000 annotation lines, plus document-level split and image checks. That is a later optional audit, not a result claimed here. The dataset is about 5.15 GB, including about 4.98 GB of images; downloading all images is unnecessary for this sample. Direct annotation JSONL totals about 59.5 MB for `all`, with train 47.6 MB and val/test about 5.9 MB each.

## Feasibility decision

**Feasible for a small document image + text pilot**: Colab confirmed direct file access and image rendering for three contracts. Invoice and offer totals, VAT, quantities, unit prices, dates and IDs can support deterministic consistency checks against source records. The current QA `field` identifies a source field, but no page region or bounding-box evidence is confirmed; visual evidence grounding would need new annotations or derived OCR locations. Synthetic source records may make leakage easy, so document-level split integrity and template overlap need full checks before reporting model performance. No model training or GPU run was performed.

## Sources

- [Dataset card](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth)
- [Repository tree](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main)
- [Annotation files](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/annotations)
- [Document metadata files](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/documents)
- [Image tree](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/images)
- [Source records](https://huggingface.co/datasets/Ethosoft/TR-DocVQA-Synth/tree/main/source_records)
