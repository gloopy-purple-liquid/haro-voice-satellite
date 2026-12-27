# Building Haro

This is the order that worked. Budget a weekend: about an hour of soldering, a couple of hours of printing, and some time in Home Assistant.

Parts are in [bom.md](bom.md). Wiring details are in [firmware/WIRING.md](../firmware/WIRING.md).

**Tools:** a soldering iron (around 340 °C for leaded solder), thin rosin-core solder, flush cutters, wire strippers, a multimeter with a continuity beep, a 3D printer, a hot glue gun, a 3 mm drill bit and a pin vise, and calipers if you want to re-measure anything.

---

## 1. Home Assistant side

1. **ESPHome:** install the ESPHome integration. You don't need the add-on if you build the firmware on your computer.
2. **Haro voice add-on:** follow [haro-tts/DOCS.md](../haro-tts/DOCS.md). Copy `haro-tts/` to `/addons/haro_tts/` (the Samba share add-on is the easiest way), and download `en_US-amy-medium.onnx` plus `.onnx.json` into its `voices/` folder first. Then install **Haro TTS** from *Local add-ons* and add it with the **Wyoming Protocol** integration on port 10210. That gives you `tts.haro_tts`.
3. **Speech-to-text:** any working STT. faster-whisper through Wyoming was used here.
4. **Assistant pipeline:** create a new assistant called **Haro**. Use the conversation agent (Home Assistant's built-in one is fine), your STT, and **TTS = Haro TTS, voice Haro**. Make a new one rather than changing your existing assistant, so your other voice devices keep their voice.

## 2. Flash the firmware (before soldering anything)

The bare XIAO can be flashed and put on Wi-Fi first. That proves the board and your setup work before any wiring.

1. **Snap the Wi-Fi antenna onto the XIAO.** It's the small flat antenna on a cable that comes in the box. Without it, the board finds *zero* networks.
2. `cp firmware/secrets.example.yaml firmware/secrets.yaml` and fill in your Wi-Fi details. Generate an API key with `openssl rand -base64 32`. Use 2.4 GHz Wi-Fi: the ESP32 can't use 5 GHz.
3. Plug the XIAO into your computer and run `esphome run firmware/haro.yaml`.
   - Gotcha: `esphome upload` re-sends the **last build**. If you change `secrets.yaml`, run `esphome compile` (or `run`) first, or the board keeps the old Wi-Fi settings.
4. Home Assistant discovers **Haro**. Add it, pasting the API key from `secrets.yaml` when asked. On the device page, set **Assistant** to the Haro pipeline.

After this, every update goes over Wi-Fi.

## 3. Solder: direct wires, no headers

Don't solder header pins on. They add about 8 mm under the boards, and the base has no room for that. Solder wires straight from board to board, about 10 cm long, so the boards can be arranged in the base later. Solid-core wire is easiest.

**The joint:** touch the iron to the pad *and* the wire together for a second, feed solder into the joint (not onto the iron), and lift off after 2–3 seconds. A good joint is a shiny little cone. A ball sitting on top is a cold joint: it looks connected but isn't.

**Tin first:** strip about 3 mm and coat the bare end with solder before pushing it through the hole. It makes every joint faster.

**Practice on a spare mic.** They come in packs of three.

| From | To |
|---|---|
| Mic VDD | XIAO 3V3 |
| Mic GND | XIAO GND |
| Mic SCK | XIAO D8 |
| Mic WS | XIAO D9 |
| Mic SD | XIAO D10 |
| Mic L/R | Mic GND (a short jumper on the mic board) |
| Amp Vin | XIAO VUSB (5 V) |
| Amp GND | XIAO GND (twist it with the mic GND wire, so both go into one hole) |
| Amp BCLK / LRC / DIN / SD | XIAO D1 / D2 / D3 / D5 |
| Amp GAIN | leave empty (9 dB) |
| Speaker red / black | Amp + / − (tin the stranded ends first) |
| Eye LED + (copper wire) | resistor (100–220 Ω) → XIAO D0. Each LED gets its own resistor; both resistor legs can share the D0 hole. |
| Eye LED − (silver wire) | ground. Splice both into one wire to the amp's GND hole. |

The pre-wired LEDs have **enameled** wire: strippers won't work. Hold the end in a blob of solder on the iron for a few seconds until it burns through and turns silver. Check polarity first in the multimeter's diode mode: the LED glows faintly when the red probe is on +.

On the XIAO's right-hand row, counting from the USB end: **VUSB, GND, 3V3, D10, D9, D8, D7**. VUSB, GND and 3V3 sit side by side, so check for solder bridges there before powering up.

**Before power:** in beep mode, check each wire end to end, then check that **nothing beeps against GND** that shouldn't. In this build, D8 was shorted to ground (11 Ω), and the mic got no clock.

## 4. Bring-up tests (over Wi-Fi)

Plug the XIAO into a USB charger and test in this order:

1. **Speaker:** in Home Assistant, call `tts.speak` with `tts.haro_tts` on `media_player.haro`. If it's quiet, set the media player volume to 100% (it starts at 50%).
2. **Mic:** the firmware has two diagnostic sensors, **Mic level** and **Mic peak**. A quiet room reads around −35 to −45 dBFS. **`-inf` means exactly zero samples**, so it's a wiring problem, not a quiet room. Check, in this order:
   - 3.3 V at the mic's VDD
   - About 1.6 V on SCK and WS while it runs. A clock reads as half the supply on a DC meter.
   - A short to ground on any of them
3. **Wake word:** say "hello Haro… what time is it?" The logs (`esphome logs firmware/haro.yaml`) show `Detected 'Hello Haro'` and what the speech-to-text heard.
4. **Eyes:** set different effects on `light.haro_eyes`, or just talk to it. Idle is steady, listening is a slow pulse, thinking is a quick shimmer, speaking is a flicker, error is blinking, muted is dim.

## 5. Haro itself

<img src="../media/04-haro-opened.jpg" width="260" align="right" alt="Haro opened, showing the inner compartment">

1. Open Haro and take out the Bandai LED unit: a battery box on a 4-wire harness. Keep it, so you can go back to stock.
2. Drill a **~3 mm hole at the bottom center of the lower shell**. The base's dish hides it. Start at 1 mm and step up by hand, and check inside first that nothing sits behind that spot.
3. Thread the two LEDs up through the hole into the eye sockets. If they're already soldered, unsolder the LED-to-resistor joint, thread, and resolder.
4. Glue the LEDs pointing straight at the lenses with **hot glue or clear epoxy. Never superglue:** its fumes fog clear plastic white.

## 6. Print the base

<img src="../media/base-render.png" width="320" align="right" alt="Render of the base: cone shell on a straight tray band">

Files are in `enclosure/stl/`. Regenerate them from `enclosure/base.scad` with OpenSCAD if you change anything.

| File | Orientation | Supports |
|---|---|---|
| `base_shell.stl`: cone with Haro's seat dish | wide foot down | tree supports (the ceiling spans the hollow inside) |
| `base_tray.stl`: 15 mm deep bottom with speaker grille | floor down, tabs up | none |

PLA, 0.2 mm layers, 3 walls, about 15% infill. `base_bottom.stl` is the original flat plate. It's only 2.5 mm deep, too shallow once real wiring is inside, so use the tray. `base_plunger.stl` is only needed if your button's actuator is too short to reach through the wall.

## 7. Assemble

1. **Cut the mounting ears off the speaker box** with flush cutters. The box itself is 31 × 28 mm, but the ears make it too long to lie flat. Don't cut into the sealed box.
2. Speaker face-down on the tray's grille, toward the front. XIAO at the back, with USB-C in the rear opening. Amp on the right. Mic taped to the ceiling with its sound hole over the small top hole.
3. Fold the wires flat rather than leaving loops.
4. Use hot glue as strain relief where wires leave the boards, **speaker wires first** (the stranded wire breaks). Keep glue off the mic hole, the antenna connector and the USB-C port.
5. The tray clips in. A few dots of hot glue make it permanent but still prise-able.
6. Put 3–4 stick-on rubber bumpers under the tray, so the downward-firing speaker isn't pressed against the desk.
7. Set Haro in the dish.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Ignores the wake word, eyes dim | It's **muted.** Turn off `switch.haro_mute`. |
| "No networks found" in the logs | Antenna not clicked on |
| Board keeps the old Wi-Fi after you edited secrets | You ran `upload` without `compile` |
| Mic level `-inf` | No power, no clock, or a short: see step 4.2 |
| Responds once, then never again | Old firmware bug: wake word didn't restart after a conversation. Fixed in `haro.yaml` (`on_end` restarts it). |
| Replies in the wrong voice | The device's **Assistant** setting isn't the Haro pipeline, or the pipeline's TTS isn't Haro TTS |
| Misses you / triggers by itself | Change `probability_cutoff` in `wakeword/hello_haro.json` (0.3 shipped): lower = more sensitive |
