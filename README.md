# Haro: a Home Assistant voice satellite inside a Gundam Haro kit

<img src="media/09-haro-finished-eyes-lit.jpg" width="320" align="right" alt="The finished Haro on its printed base, eyes lit">

A Bandai **Figure-rise Mechanics Haro (Lighting Model)** kit turned into a desk voice assistant for [Home Assistant](https://www.home-assistant.io/). Say **"hello Haro"**, its eyes light up while it listens, and it answers in a chirpy robot voice.

- Wake word runs **on the device** (microWakeWord, custom-trained "hello HAH-ro")
- Speech-to-text, the conversation agent, and the custom **Haro voice** run on your Home Assistant server
- The eye LEDs show the assistant's state: idle, listening, thinking, speaking, muted, error
- All the electronics live in a 3D-printed base. Haro just sits in a dish on top, the same way it sits on the kit's own stand

**Demo:** [media/haro-demo.mp4](media/haro-demo.mp4). "Hello Haro, turn off the Gundam lights."

## What's in here

| Folder | What |
|---|---|
| [`docs/BUILD.md`](docs/BUILD.md) | **Step-by-step build guide.** Start here. |
| [`docs/BUILD-LOG.md`](docs/BUILD-LOG.md) | What actually happened, including the mistakes |
| [`docs/bom.md`](docs/bom.md) | Parts list (about $100) |
| [`firmware/`](firmware/) | ESPHome config for the Seeed XIAO ESP32-S3, plus [wiring](firmware/WIRING.md) |
| [`enclosure/`](enclosure/) | Parametric OpenSCAD base and ready-to-print STLs |
| [`haro-tts/`](haro-tts/) | Home Assistant add-on: the Haro voice (Piper "amy" + a robot filter) over Wyoming |
| [`wakeword/`](wakeword/) | The trained "hello Haro" model and how it was trained |
| [`docs/2026-11-09-haro-voice-satellite-design.md`](docs/2026-11-09-haro-voice-satellite-design.md) | Original design doc |

## Hardware in one line

XIAO ESP32-S3 + INMP441 I2S mic + MAX98357A I2S amp + a 31 × 28 mm enclosed speaker + two pre-wired red 0603 LEDs behind Haro's eye lenses, powered by USB-C.

## Status

Working on a desk since December 2026. The physical button was dropped from the build (mute is a Home Assistant switch instead), and the wake-word sensitivity hasn't been re-tuned inside the final base yet. Using Claude as the conversation agent is planned but not done.

## Notes

This is a fan project. Haro and Gundam belong to Sotsu/Sunrise and Bandai. You need your own kit; nothing from the kit is reproduced here.

Code is under the MIT license (see `LICENSE`). The Piper "amy" voice is downloaded separately and keeps its own license.
