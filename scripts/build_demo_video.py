"""Convert the annotated saved-results replay into a 13-second MP4 fallback."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageSequence

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "output" / "demo" / "demo_replay.gif"
OUTPUT = ROOT / "output" / "demo" / "demo_replay.mp4"
FPS = 10


def main():
    if not SOURCE.exists():
        raise FileNotFoundError("Run python scripts/build_demo_gif.py first")
    with Image.open(SOURCE) as image:
        writer = cv2.VideoWriter(
            str(OUTPUT), cv2.VideoWriter_fourcc(*"mp4v"), FPS, image.size
        )
        if not writer.isOpened():
            raise RuntimeError("OpenCV could not open the MP4 writer")
        try:
            for frame in ImageSequence.Iterator(image):
                milliseconds = frame.info.get("duration", 1000)
                repeats = max(1, round(milliseconds * FPS / 1000))
                rgb = np.asarray(frame.convert("RGB"))
                bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                for _ in range(repeats):
                    writer.write(bgr)
        finally:
            writer.release()
    print(OUTPUT)


if __name__ == "__main__":
    main()
