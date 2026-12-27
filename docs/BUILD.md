# Building Haro

This is the order that ended up working for me. It took about a weekend: an hour or so of soldering, a few hours of printing and some fiddling in Home Assistant. Parts are in [bom.md](bom.md) and the full pin table is in [WIRING.md](../firmware/WIRING.md).

You’ll want a soldering iron, thin rosin core solder, flush cutters, wire strippers, a multimeter with a continuity beep (I needed it a lot), a 3D printer, a hot glue gun and a 3mm drill bit (a pin vise is best for the shell).

## 1. Home Assistant

Install the ESPHome integration first. You don’t need the ESPHome add-on if you build the firmware on your own computer.

Haro’s voice is a local add-on. Copy the `haro-tts/` folder to `/addons/haro_tts/` on your Home Assistant box (the Samba share add-on is the easy way), and put `en_US-amy-medium.onnx` & `.onnx.json` from the Piper voices repo into its `voices/` folder. Then install Haro TTS from Local add-ons, start it and add it with the Wyoming Protocol integration on port 10210. The details are in [haro-tts/DOCS.md](../haro-tts/DOCS.md).

You also need speech to text. I use faster-whisper over Wyoming.

Last, make a new assistant called Haro. Use whatever conversation agent you like (the built-in one is fine), your speech to text and Haro TTS with the voice set to Haro. Make a new one instead of changing your existing assistant so your other speakers keep their normal voice.

## 2. Flash the board before soldering anything

You can flash the bare XIAO and get it on Wi-Fi before any wiring, which is a good way to make sure the board and your setup work.

Clip the little antenna onto the XIAO first. Without it, the board finds no networks at all (this took me a minute to figure out).

Copy `firmware/secrets.example.yaml` to `firmware/secrets.yaml` and fill in your Wi-Fi. It needs to be 2.4GHz, because the ESP32 can’t do 5GHz. Make an API key with `openssl rand -base64 32`. Then plug the XIAO in and run:

```
esphome run firmware/haro.yaml
```

If you change `secrets.yaml` later, run `esphome compile` before `esphome upload`. Upload on its own just re-sends the last build, so the board keeps the old settings.

Home Assistant should find Haro on its own. Add it (it’ll ask for the API key from your secrets file), then on the device page set Assistant to the Haro pipeline. After this every update goes over Wi-Fi.

## 3. Soldering

I skipped header pins and wired the boards straight to each other. Headers add about 8mm under each board and there isn’t room in the base for that. Cut the wires about 10cm long so you can arrange the boards later (solid core wire is easiest). If you have spare mics, practice on one first. They come in 3 packs and some arrive dead anyway.

For each joint: strip about 3mm and tin the end (coat it in solder), push it through the hole, then hold the iron on the pad and the wire together for a second and feed solder into the joint. You want a shiny little cone. A ball sitting on top is a cold joint, which looks connected but isn’t. I had one of those on the 3V3 pin and it cost me an evening.

| From | To |
|---|---|
| Mic VDD | XIAO 3V3 |
| Mic GND | XIAO GND |
| Mic SCK | XIAO D8 |
| Mic WS | XIAO D9 |
| Mic SD | XIAO D10 |
| Mic L/R | Mic GND (short jumper on the mic board) |
| Amp Vin | XIAO VUSB (5V) |
| Amp GND | XIAO GND (twisted together with the mic GND wire, both in one hole) |
| Amp BCLK, LRC, DIN, SD | XIAO D1, D2, D3, D5 |
| Amp GAIN | nothing (9dB) |
| Speaker red & black | Amp + and − |
| Eye LED + (copper wire) | a resistor (100 to 220 ohm) to XIAO D0, one resistor per LED. Both resistor legs fit in the D0 hole. |
| Eye LED − (silver wire) | ground. I spliced both into one wire that goes to the amp’s GND hole. |

On the XIAO’s right side, starting from the USB end, the pins go VUSB, GND, 3V3, D10, D9, D8, D7. The first three are right next to each other, so check them for solder bridges before you plug anything in.

The LED wires are enameled (coated in varnish) so strippers won’t work on them. Hold the end in a blob of solder on the iron for a few seconds and the coating burns off. Check which wire is + first, using the diode setting on the multimeter. The LED glows a little when the red probe is on +.

Before you plug it in, use the meter’s beep mode to check that each wire connects end to end, and that nothing is connected to ground that shouldn’t be. My mic clock wire (D8) had a tiny short to ground (11 ohms) and the mic heard nothing until I found it.

## 4. Testing over Wi-Fi

Plug the XIAO into a USB charger and test one thing at a time.

Speaker first. In Home Assistant call `tts.speak` with `tts.haro_tts` on `media_player.haro`. Mine was really quiet until I noticed the volume starts at 50%.

The firmware has two sensors for the mic, Mic level and Mic peak. A normal room reads somewhere around −35 to −45. If it says `-inf`, the mic is sending nothing at all, which means a wiring problem. With the meter on DC volts: the mic’s VDD should read about 3.3V. SCK and WS should read about 1.6V while it’s running (a clock shows up as half the voltage on a meter). If one of them reads 0, look for a cold joint or a short.

Then try “hello Haro… what time is it?” and watch `esphome logs firmware/haro.yaml`. You should see it detect the wake word and what the speech to text heard.

The eyes are steady when idle, slow pulse when listening, quick shimmer when thinking, flicker when talking, blinking for errors and dim when muted.

## 5. Haro himself

<img src="../media/04-haro-opened.jpg" width="260" align="right" alt="Haro opened up">

Open Haro and take out the Bandai LED unit (a battery box behind the front hatch with a thin harness). I kept mine in case I want to go back to stock.

Drill a hole about 3mm across in the center of the bottom of the lower shell. The dish on the base hides it. Start small (1mm) and work up by hand, and look inside first to make sure nothing’s right behind that spot.

Thread the LEDs up through the hole into the eye sockets. If you already soldered them, undo the joint between the LED wire and the resistor, thread them and solder it again. Glue them pointing at the lenses with hot glue or clear epoxy. Don’t use superglue anywhere near the lenses because the fumes fog clear plastic.

## 6. Printing the base

<img src="../media/base-render.png" width="320" align="right" alt="Render of the base">

The STLs are in `enclosure/stl/`. If you change anything, regenerate them from `enclosure/base.scad`.

| File | Orientation | Supports |
|---|---|---|
| `base_shell.stl` (the cone and Haro’s dish) | wide end down | tree supports |
| `base_tray.stl` (15mm bottom with the speaker grille) | flat side down, tabs up | none |

I used PLA at 0.2mm with 3 walls and 15% infill. `base_bottom.stl` is the first flat bottom I printed. It’s too shallow once everything is wired, so use the tray. `base_plunger.stl` is only for a button too short to reach through the wall.

## 7. Putting it together

Cut the mounting ears off the speaker with flush cutters. The box itself fits, but not with the ears on. Don’t cut into the box itself, it’s sealed.

The speaker goes face down on the tray’s grille toward the front. The XIAO goes at the back with the USB-C in the opening, the amp on the right and the mic taped to the ceiling with its sound hole over the little hole on top. Fold the wires flat instead of leaving loops.

Hot glue where the wires leave the boards helps a lot, especially the speaker wires (mine broke once). Keep glue off the mic hole, the antenna connector and the USB-C port. The tray clips in, and a few dots of hot glue will hold it for good while still letting you pry it open.

Put some stick-on rubber bumpers under the tray so the speaker isn’t firing straight into the desk, then set Haro in the dish.

## If something’s wrong

| What happens | Why |
|---|---|
| Ignores you and the eyes are dim | He’s muted. Turn off `switch.haro_mute`. |
| “No networks found” in the logs | Antenna isn’t clipped on |
| Still has old Wi-Fi settings | You ran `upload` without `compile` |
| Mic level says `-inf` | No power, no clock or a short (see step 4) |
| Answers once and never again | Old firmware bug, fixed in `haro.yaml` |
| Wrong voice | The device isn’t set to the Haro assistant, or that assistant isn’t using Haro TTS |
| Misses you or goes off by himself | Change `probability_cutoff` in `wakeword/hello_haro.json` (it ships at 0.3). Lower is more sensitive. |
