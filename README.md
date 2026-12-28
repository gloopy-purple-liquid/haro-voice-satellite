# Haro voice satellite

<img src="media/11-haro-on-desk.jpg" width="320" align="right" alt="Haro on the printed base with his eyes lit">

I wanted a cool voice assistant for Home Assistant. I'd recently visited the Gundam Base and gotten a Haro. I thought it would be pretty cool to have it be interactive. Say “hello Haro” and his eyes pulse while he listens, then he answers in a Haro voice (could use some work) & does whatever you ask around Home Assistant controls.

The wake word runs on the board itself, so nothing is sent anywhere until he hears his name. Speech recognition and his voice run on the Home Assistant server. All of the electronics are in a 3D printed base and Haro just sits in a dish on top, same as on the stock stand.

There’s a short demo in [media/haro-demo.mp4](media/haro-demo.mp4).

If you want to build one start with the [build guide](docs/BUILD.md). The [build log](docs/BUILD-LOG.md) has everything that went wrong along the way, which is probably more useful.

What’s in here:

- `firmware/` is the ESPHome config for the XIAO ESP32-S3, plus the [wiring](firmware/WIRING.md)
- `enclosure/` is the OpenSCAD base and the STLs I printed
- `haro-tts/` is the Home Assistant add-on for his voice (Piper amy with robot filters on top)
- `wakeword/` is the trained “hello Haro” model and how I trained it
- `docs/bom.md` is the parts list (about $100)

The hardware is a Seeed XIAO ESP32-S3, an INMP441 mic, a MAX98357A amp, a small 31 x 28mm box speaker and two pre-wired red LEDs behind the eye lenses, all powered over USB-C.

I hope you enjoy and if you feel inspired, please share & feel free to help improve!
