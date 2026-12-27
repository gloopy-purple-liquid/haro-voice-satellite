# Wake word: "hello Haro"

On-device microWakeWord v2 model for the ESP32-S3. Firmware loads it via
`wake_word_model: ../wakeword/hello_haro.json` in `firmware/haro.yaml`.

| File | What |
|---|---|
| `hello_haro.tflite` | quantized streaming model (sha256 `0347f02f…c3c4`, 62 KB) |
| `hello_haro.json` | v2 manifest: cutoff **0.3**, sliding window **5**, step 10 ms |
| `train/` | feature script, training config, eval script (committed) |
| `eval/` | owner recordings (gitignored) |
| `work/` | repos, venvs, datasets, features, checkpoints (gitignored, ~57 GB) |

## Pronunciation

The owner says "hello HAH-ro" (soft "ah", /ˈhɑːɹoʊ/), at a relaxed pace (~1.0 s).
Piper/espeak spelling that matches by ear: **`hello hahro`**.
`haro` → "harrow" /ˈhæɹoʊ/; `hah-roh` → audible gap between syllables; `hayro` → wrong vowel.

## Results (round 2, the shipped model)

Eval = `train/eval.py`: ESPHome-style mean of last 5 probabilities > cutoff, 2 s refractory.
Owner clips are embedded in room tone from the desk recording.

| cutoff | owner clips accepted | false accepts, 32.7 min desk background |
|---|---|---|
| 0.10 | 20/20 | 4 |
| 0.20 | 19/20 | 0 |
| **0.30** | **19/20** | **0** |
| 0.40 | 19/20 | 0 |
| 0.50 | 17/20 | 0 |
| 0.90 | 14/20 | 0 |

Target was ≥ 18/20 and ≤ 1 false accept per 30 min: **pass** at 0.2–0.4. The one
miss at 0.3 is clip 05, which is clipped at 0 dBFS in the source recording.

Library test set (dinner-party ambient, harsher than the desk): 0 FA/h at 0.90,
~2 FA/h at 0.67. If real-world false triggers show up, raise the cutoff in the
manifest; if Haro misses you through its own mic, lower it. Re-tune in Task 8.

Round 1 (8k positives at 0.8–1.25× speed, 10k steps) failed: 11/20 at 0.5,
17/20 only at 0.1 with 0.92 FA/30 min. Cause: synthetic speech averaged 0.78 s
vs the owner's 0.99 s. Round 2 added 10k slower positives (1.15–1.6×) and slower
near-miss negatives, plus a second training phase at a lower learning rate.

## Reproduce

Versions: OHF-Voice/micro-wake-word `4665173`, rhasspy/piper-sample-generator
`2971426`, generator `en_US-libritts_r-medium.pt` (v2.0.0 release), Python 3.12,
TensorFlow 2.21.0, datasets 3.6.0 (pinned <4: 4.x needs torchcodec),
audiomentations 0.43.1, tensorboard (train.py needs it), torch 2.15.0,
piper-tts 1.3.0. Apple M1 Pro; generation runs on MPS, training on CPU
(20k steps ≈ 16 min).

```sh
cd wakeword/work
git clone https://github.com/OHF-Voice/micro-wake-word.git
git clone https://github.com/rhasspy/piper-sample-generator.git
(cd micro-wake-word && uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -e . "datasets<4" soundfile librosa tensorboard)
(cd piper-sample-generator && uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -e .)
curl -L -o piper-sample-generator/models/en_US-libritts_r-medium.pt \
  https://github.com/rhasspy/piper-sample-generator/releases/download/v2.0.0/en_US-libritts_r-medium.pt
```

Data (into `work/data/`). If your DNS blocks `us.aws.cdn.hf.co`, pass
`--resolve us.aws.cdn.hf.co:443:<ip from dig @1.1.1.1>` to curl, with `-C -` to resume.

- `negative_datasets/`: `{dinner_party,dinner_party_eval,no_speech,speech}.zip` from
  `huggingface.co/datasets/kahrendt/microwakeword` (unzipped)
- `mit_rirs/`: the 270 `16khz/*.wav` files of `davidscripka/MIT_environmental_impulse_responses`
- `audioset_16k/`: `agkphysics/AudioSet` `data/bal_train/09.parquet`, 500 clips → 16 kHz mono wav
- `fma_16k/`: `mchl914/fma_xsmall` `fma_xs.zip`, 210 mp3 → 16 kHz mono wav

Samples (from `work/piper-sample-generator`, `G="--model models/en_US-libritts_r-medium.pt --batch-size 50 --max-speakers 800"`):

```sh
python -m piper_sample_generator "hello hahro" $G --max-samples 8000 \
  --length-scales 0.8 0.9 1.0 1.1 1.25 --noise-scales 0.5 0.667 0.8 \
  --noise-scale-ws 0.6 0.8 1.0 --output-dir ../data/positive
python -m piper_sample_generator "hello hahro" $G --max-samples 10000 \
  --length-scales 1.15 1.3 1.45 1.6 --noise-scales 0.5 0.667 0.8 \
  --noise-scale-ws 0.6 0.8 1.0 --output-dir ../data/positive_slow
# near-miss negatives, 250 each at --length-scales 0.85 1.0 1.15 into ../data/adversarial/<n>:
#   hello, hello there, hello harrow, hello hero, hello harry, hello carol, hello sarah,
#   hello tomorrow, hello arrow, hello harold, hello hal, hello how are you, hey hahro,
#   hahro, yellow, hello hello, oh hello, hello mario, hello marrow, hollow arrow,
#   hello barrow, hello hiro, hello hydro, hello hey ro
# plus 200 each at --length-scales 1.3 1.5 into ../data/adversarial/slow_<n>:
#   hello, hello there, hello harrow, hello hero, hello harry, hello tomorrow, hello arrow,
#   hello harold, hey hahro, hahro, hello mario, hello marrow, hello barrow, hello hiro
```

Features, training, eval (from `work/data`, `P=../micro-wake-word/.venv/bin/python`):

```sh
$P ../../train/make_features.py positive features/positive
$P ../../train/make_features.py positive_slow features/positive_slow
$P ../../train/make_features.py adversarial features/adversarial
$P -m microwakeword.model_train_eval --training_config=../../train/training_parameters.yaml \
  --train 1 --restore_checkpoint 1 --test_tf_nonstreaming 0 --test_tflite_nonstreaming 0 \
  --test_tflite_nonstreaming_quantized 0 --test_tflite_streaming 0 \
  --test_tflite_streaming_quantized 1 --use_weights best_weights \
  mixednet --pointwise_filters "64,64,64,64" --repeat_in_block "1, 1, 1, 1" \
  --mixconv_kernel_sizes '[5], [7,11], [9,15], [23]' --residual_connection "0,0,0,0" \
  --first_conv_filters 32 --first_conv_kernel_size 5 --stride 3
$P ../../train/eval.py trained_models/hello_haro/tflite_stream_state_internal_quant/stream_state_internal_quant.tflite \
  ../../eval/owner ../../eval/background/desk_bg.wav --window 5
```

Training is stochastic, so a rerun gives a similar but not identical model; re-run eval
and re-pick the cutoff.

## Owner recordings (gitignored)

- `eval/owner/hello_haro_01..20.wav`: 16 kHz, split from two recordings of the owner saying the wake word
- `eval/background/desk_bg.wav`: 32:45 of desk background, recorded at the desk
