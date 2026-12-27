"""Evaluate a streaming microWakeWord tflite on the owner's real recordings.

Usage (micro-wake-word venv):
    python eval.py MODEL.tflite OWNER_DIR BACKGROUND.wav [--window 5]

Mimics ESPHome micro_wake_word: each model step (30 ms) yields a probability,
detection = mean of the last `window` probabilities > cutoff, then a cooldown
(no re-trigger for 2 s). Reports, per cutoff, how many owner clips trigger at
least once and how many false accepts the background recording produces.
"""

import argparse
import glob

import numpy as np
from scipy.io import wavfile

from microwakeword.inference import Model

STEP_S = 0.03  # 10 ms features x stride 3
COOLDOWN = int(2.0 / STEP_S)


def load(path):
    sr, data = wavfile.read(path)
    assert sr == 16000, f"{path}: {sr} Hz, need 16000"
    if data.ndim > 1:
        data = data[:, 0]
    return data.astype(np.int16)


def detections(probs, cutoff, window):
    p = np.asarray(probs, dtype=np.float32)
    if len(p) < window:
        return 0
    avg = np.convolve(p, np.ones(window) / window, mode="valid")
    count, cool = 0, 0
    for a in avg:
        if cool > 0:
            cool -= 1
        elif a > cutoff:
            count += 1
            cool = COOLDOWN
    return count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("owner_dir")
    ap.add_argument("background")
    ap.add_argument("--window", type=int, default=5)
    ap.add_argument(
        "--pad",
        choices=["room", "zeros"],
        default="room",
        help="surround owner clips with real room tone (first minute of the "
        "background file, which is quiet) or digital silence",
    )
    args = ap.parse_args()

    model = Model(args.model)
    bg_audio = load(args.background)
    if args.pad == "room":
        # 2 s before, 1 s after, taken from the quiet first minute of the background
        pre, post = bg_audio[16000:48000], bg_audio[48000:64000]
    else:
        pre = post = np.zeros(16000, dtype=np.int16)
    owner = [
        model.predict_clip(np.concatenate([pre, load(f), post]), step_ms=10)
        for f in sorted(glob.glob(f"{args.owner_dir}/*.wav"))
    ]
    bg = model.predict_clip(bg_audio, step_ms=10)
    bg_min = len(bg_audio) / 16000 / 60

    print(f"owner clips: {len(owner)}   background: {bg_min:.1f} min   window: {args.window}")
    print("cutoff  owner_accepts  bg_false_accepts  FA_per_30min")
    for cutoff in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.93, 0.95, 0.97, 0.98, 0.99]:
        acc = sum(detections(p, cutoff, args.window) > 0 for p in owner)
        fa = detections(bg, cutoff, args.window)
        print(f"{cutoff:5.2f}   {acc:3d}/{len(owner)}        {fa:4d}            {fa * 30 / bg_min:6.2f}")
    print("max owner prob per clip:", " ".join(f"{max(p):.2f}" for p in owner))


if __name__ == "__main__":
    main()
