# Build log

What actually happened, in order, including the dead ends. The [build guide](BUILD.md) is the cleaned-up version.

## 2026-11-09 to 11-10: design

The goal: a Haro kit that feels like Haro, not a smart speaker. The decisions:
- **Separate boards** (ESP32-S3 + I2S mic + I2S amp) rather than gutting a Home Assistant Voice Preview Edition.
- **All electronics in a printed base.** At about 80 mm tall, Haro has no room inside, so Haro sits on top.
- **The eyes** become the status light.
- **The voice** is a custom Haro voice, not a stock assistant voice.
- **The brain** is Home Assistant's built-in agent for v1, with Claude later.

## 2026-11-13 to 11-21: the voice

There's no usable Haro voice model and not enough clean show audio to train one. So the voice is Piper's `en_US-amy-medium`, run through an ffmpeg chain nicknamed "slow1": pitched up 1.6×, a light bit-crush, a comb flange and some warble. It also adds an occasional "Haro! Haro!" before a reply.

It's packaged as a Home Assistant add-on that speaks Wyoming. One snag: the add-on build sandbox couldn't download the voice, so the voice files get bundled into the build folder instead. About 0.7 s to synthesize a 7-second line.

## 2026-11-21: firmware, enclosure draft, parts

- **Firmware:** an ESPHome config based on the Voice PE's, cut down to stock components.
- **Base:** a first parametric OpenSCAD draft, built from listing dimensions.
- **Eyes:** two plain red LEDs on one PWM pin, since the kit's eye lenses are red anyway. Planned addressable RGB LEDs were dropped. Every state is told apart by brightness and pattern instead of color.
- **Parts:** about $100 of parts, ordered 11-23 and arrived 12-05.

## 2026-11-23: the wake word

The trained phrase is "hello HAH-ro", with the soft "ah" from the show, trained with microWakeWord on synthetic speech. The text-to-speech has to be spelled `hello hahro` to sound right: "haro" comes out as "harrow".

- **Round 1** failed (11/20 at the default threshold), because the synthetic speech was faster than real speech.
- **Round 2** added slower samples and a second training phase. It passed: 19/20 of the owner's recordings, and 0 false triggers in 33 minutes of desk background noise.

## 2026-12-24: measuring and first flash

- **The kit stand:** a small cone, 38.45 mm foot, 29.56 mm top, 12.01 mm tall, with a 3.13 mm dish and **no peg**. Haro just rests in it, so the base copies that dish.
- **Inside Haro:** the Bandai LED unit is a battery box with a slide switch and a 4-wire harness. It comes out cleanly, which leaves room for wires.
- **First flash:** over USB, on a bare XIAO. It found no Wi-Fi networks at all: **the antenna wasn't clipped on.** A second issue: `esphome upload` re-sent an old build with placeholder Wi-Fi settings. After `compile` + upload, it joined Wi-Fi and Home Assistant found it.

## 2026-12-25 to 12-26: soldering and the mic that heard nothing

- **No headers:** there was no breadboard, and headers wouldn't fit the base anyway. So everything got direct wires.
- **First power-up:** the speaker worked on the first try, just quiet (the volume defaulted to 50%).
- **The mic read exactly zero**, `-inf` dB, on both channels. That's the signature of no data at all, not a quiet room. Tracking it down took three rounds with a multimeter:
  1. The XIAO's 3V3 pin read 0 V, even though the board was clearly running. **A cold joint:** the solder sat on the wire, not bonded to the pad. Reheating fixed power, but the mic still read zero.
  2. WS read 1.6 V (a clock looks like half the supply on a DC meter), but **SCK read 0**. So the chip was clocking, and something was killing that one line.
  3. D8 measured **11 Ω to ground.** It was a short, fixed by finding and clearing it.

  Then the mic came alive at about −35 dBFS room level.
- **Wake word:** worked 5/5 at the desk. But a firmware bug meant Haro only ever answered **once** per boot: the wake word stops itself when it detects, and nothing restarted it after the conversation. Fixed by restarting it in `on_end`.
- **Voice:** replies came out in the default voice. A dedicated "Haro" assistant pipeline (Haro TTS, voice Haro) fixed it.
- **Eyes:** the pre-wired 0603 LEDs, each with its own resistor, both on D0. Their copper and silver wires are enameled, so they were tinned in a solder blob to burn the coating off. All the states worked.

## 2026-12-26: printing, and the base that wouldn't close

- **First print.** The **Haro seat was perfect.** The button plunger wasn't needed, because the button's long actuator reached through the wall by itself. The bottom plate sat in place but didn't latch, so the clips were made deeper for next time.
- **The speaker didn't fit:** it has **screw ears** beyond its 31 × 28 mm box, which the measurement missed. They were cut off.
- **It still wouldn't close:** the model had planned for parts, not for ten centimeters of wire per connection. The fix was a **15 mm deep tray** in place of the flat plate. The shell didn't need reprinting.
  - It's printed flat with no feet, so it needs stick-on bumpers.
  - Its first version had the clip ring overhanging thin air. Thickening the band wall fixed that.
- **The button was dropped.** Positioning it at the wall hole inside the deeper base was more trouble than it was worth, and mute lives in Home Assistant anyway.
- **"It stopped responding":** the speaker wire had broken and been resoldered. But the real cause was that the button had been bumped during assembly and **muted** Haro. The eyes go dim when muted, which is worth remembering.

**Haro works.** "Hello Haro, turn off the Gundam lights" does exactly that.

## Still to do

- Re-tune the wake-word threshold inside the final base. Several detections were only just over 0.3.
- Claude as the conversation agent, with a Haro persona.
