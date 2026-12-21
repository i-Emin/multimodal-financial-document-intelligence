# Demonstration

## Saved-results replay (CPU, offline)

From the repository root:

```bash
python scripts/demo_saved_results.py
```

The script reads committed final-test CSVs and prints three cases: a correct supported invoice answer, the contract_000093 failure in which a wrong OCR answer was approved and a correct image answer contradicted, and a blank-page input that returned `Bulunamadı`. This is a **replay of saved predictions**, not live model inference. It needs only Python's standard library.

For a visual fallback, run `python scripts/build_demo_gif.py` after installing Pillow from `requirements.txt`. It writes `output/demo/demo_replay.gif` with the same three cases. The GIF is an annotated replay, not a recording of model execution.

The committed [13-second MP4 fallback](../output/demo/demo_replay.mp4) shows the same annotated replay and can be played during the presentation. To rebuild it, run `python -m pip install -r requirements-demo-video.txt`, then `python scripts/build_demo_gif.py` and `python scripts/build_demo_video.py`. This video is generated from saved predictions; it is not footage of a new model run. The live Colab path below is the route for showing fresh inference.

## Live Colab demonstration

Open [the frozen test notebook](../notebooks/06_frozen_final_test.ipynb) in Google Colab, select T4 GPU and run all cells. This downloads the selected synthetic dataset images and model checkpoint, runs both answer arms, the verifier and controls, and produces a results ZIP. Show one invoice with a correct supported answer, then contract_000093 with the shared OCR error. The already committed [prediction rows](../results/final_test/verification_v2_predictions.csv) allow the same examples to be shown if the Colab runtime is unavailable.

The demonstration should explicitly say that the multi-layout verifier failed its reliability hypothesis on the held-out sample. It should not present a saved replay as a fresh inference run.
