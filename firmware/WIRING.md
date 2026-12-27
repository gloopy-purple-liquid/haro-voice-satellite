# Haro wiring (Seeed XIAO ESP32-S3)

| Function | GPIO (XIAO pad) | Goes to |
|---|---|---|
| Eye LEDs (2× in parallel, PWM) | GPIO1 (D0) | each LED: GPIO1 → resistor → LED anode (red wire); cathode (silver wire) → GND |
| Amp BCLK | GPIO2 (D1) | MAX98357A BCLK |
| Amp LRC | GPIO3 (D2) | MAX98357A LRC |
| Amp DIN | GPIO4 (D3) | MAX98357A DIN |
| Button (to GND, internal pull-up) | GPIO5 (D4) | button → GND |
| Amp SD (enable, low = off, kills idle hiss) | GPIO6 (D5) | MAX98357A SD |
| Mic SCK | GPIO7 (D8) | INMP441 SCK |
| Mic WS | GPIO8 (D9) | INMP441 WS |
| Mic SD | GPIO9 (D10) | INMP441 SD |

## Power

| From | To |
|---|---|
| XIAO 5V (USB VBUS) | MAX98357A VIN |
| XIAO 3V3 | INMP441 VDD |
| XIAO GND | MAX98357A GND, INMP441 GND, INMP441 L/R, eye LED cathodes, button |

- **INMP441 L/R → GND** selects the left channel, which the firmware reads (`channel: left`).
- **MAX98357A GAIN** left floating = 9 dB. Speaker: DWEII 4 Ω 3 W enclosed box (31 × 28 × 15 mm) on the amp's + / − outputs; cut off the JST plug or solder to the pads.
- Eye LEDs: Bowerful pre-wired 0603 red. Give each LED **its own** series resistor (one resistor shared by both makes them unevenly bright). Use the resistors labelled for 5 V that come in the pack (about 100–150 Ω). From the 3.3 V pin that's about 9–13 mA per LED, about 25 mA total, under the ESP32-S3's 40 mA pin limit. If you have 220 Ω resistors, those give a safer ~6 mA each and are still bright behind the lens.
- GPIO3 is an ESP32-S3 strapping pin (JTAG source select). It's only read at boot and is used here as an output, so it's safe.

## Notes

- The XIAO's onboard USB-C is used for power and for the first flash. After that, updates go over Wi-Fi (OTA).
- Secrets: copy `secrets.example.yaml` to `secrets.yaml` and fill in Wi-Fi before the first flash.
