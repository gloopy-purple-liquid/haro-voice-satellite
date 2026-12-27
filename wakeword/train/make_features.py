"""Augment generated clips and write microWakeWord spectrogram features.

Run from wakeword/work/data with the micro-wake-word venv:
    ../micro-wake-word/.venv/bin/python ../../train/make_features.py positive features/positive
    ../micro-wake-word/.venv/bin/python ../../train/make_features.py adversarial features/adversarial

Follows OHF-Voice/micro-wake-word notebooks/basic_training_notebook.ipynb
(cells 5-7). Input dir is searched recursively for *.wav.
"""

import os
import sys

from mmap_ninja.ragged import RaggedMmap

from microwakeword.audio.augmentation import Augmentation
from microwakeword.audio.clips import Clips
from microwakeword.audio.spectrograms import SpectrogramGeneration

in_dir, out_dir = sys.argv[1], sys.argv[2]

clips = Clips(
    input_directory=in_dir,
    file_pattern="**/*.wav",
    max_clip_duration_s=None,
    remove_silence=False,
    random_split_seed=10,
    split_count=0.1,
)
augmenter = Augmentation(
    augmentation_duration_s=3.2,
    augmentation_probabilities={
        "SevenBandParametricEQ": 0.1,
        "TanhDistortion": 0.1,
        "PitchShift": 0.1,
        "BandStopFilter": 0.1,
        "AddColorNoise": 0.1,
        "AddBackgroundNoise": 0.75,
        "Gain": 1.0,
        "RIR": 0.5,
    },
    impulse_paths=["mit_rirs"],
    background_paths=["fma_16k", "audioset_16k"],
    background_min_snr_db=-5,
    background_max_snr_db=10,
    min_jitter_s=0.195,
    max_jitter_s=0.205,
)

for split, split_name, repeat, slide in [
    ("training", "train", 2, 10),
    ("validation", "validation", 1, 10),
    ("testing", "test", 1, 1),
]:
    d = os.path.join(out_dir, split)
    os.makedirs(d, exist_ok=True)
    spectrograms = SpectrogramGeneration(
        clips=clips, augmenter=augmenter, slide_frames=slide, step_ms=10
    )
    RaggedMmap.from_generator(
        out_dir=os.path.join(d, "wakeword_mmap"),
        sample_generator=spectrograms.spectrogram_generator(
            split=split_name, repeat=repeat
        ),
        batch_size=100,
        verbose=True,
    )
