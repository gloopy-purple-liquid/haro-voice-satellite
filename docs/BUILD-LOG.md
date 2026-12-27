# Build log

* * *

**November 9 to 21.** I wanted Haro to feel like Haro and not like a smart speaker with a Gundam sticker on it. The kit is only about 8cm tall, so nothing fits inside him. Everything would go in a printed base, and the eyes would be the status light.

There’s no Haro voice model out there and not enough clean audio from the show to make one, so his voice is Piper’s “amy” pitched way up & run through a bit crusher, a flanger and some warble. I tried a few versions and picked the one we called slow1. It also throws in a “Haro! Haro!” now and then. It runs as a Home Assistant add-on. The add-on build couldn’t download the voice on its own, so the voice files get copied in with it.

I was going to use color LEDs for the eyes but the kit’s lenses are red anyway, so it’s two plain red LEDs and the states are told apart by brightness and blinking. Parts were ordered on the 23rd (about $100) and showed up December 5th.

**November 23.** Training the wake word. It learns from computer-generated speech, and the computer kept saying ‘harrow’ until I spelled it “hello hahro”. The first try failed because the fake voices talked faster than I do. The second try (with slower samples added) caught 19 out of 20 of my recordings with no false alarms in half an hour of desk noise.

**December 24.** I measured the stock stand: 38.45mm across the bottom, 29.56mm across the top, 12mm tall, with a 3.13mm dish and no peg. Haro just sits in it, so the base copies the dish. Inside Haro, the Bandai light is a small battery box with a switch on a thin harness, and it comes right out.

The first flash on the bare board found no Wi-Fi at all, because I hadn’t clipped the antenna on. Then it kept trying to join a network called FILL_IN, because I’d uploaded an old build. After a proper rebuild it joined right away and Home Assistant found it.

**December 25 & 26.** Soldering. I didn’t have a breadboard and headers wouldn’t have fit in the base anyway, so everything got wired directly. The speaker worked right away (just quiet, the volume started at 50%) but the mic read exactly zero. Not quiet, nothing. It took a few rounds with the multimeter:

The 3V3 pin read 0V even though the board was clearly running. Cold joint, the solder was on the wire but not stuck to the pad. Reheating that fixed the power but the mic was still silent.

The WS line read 1.6V (a clock looks like half the voltage on a meter) but SCK read 0. So the chip was sending the clock and something was eating it.

D8 measured 11 ohms to ground. A short. Once that was cleared up the mic came alive.

The wake word got me 5 for 5 at the desk. But he only ever answered once per boot, because the wake word turns itself off when it hears you and nothing turned it back on after a conversation. That’s fixed in the firmware now. His replies were coming out in the normal assistant voice until I made him his own Haro assistant in Home Assistant.

The LEDs have enameled wires (a varnish coating instead of plastic), so I burned the coating off in a blob of solder. Each one gets its own resistor and both go to one pin. All of the eye states worked.

**December 26, printing.** The dish Haro sits in was perfect on the first print. The button plunger I designed wasn’t needed because the button I had was long enough to reach through the wall on its own. The bottom plate sat in place but didn’t really clip.

Then the speaker wouldn’t lie flat. It has little screw ears that I didn’t measure, so I clipped them off. It still wouldn’t close because ten centimeters of wire per connection takes up a lot more room than the parts do. Instead of reprinting the shell I made a 15mm deep tray for the bottom. The first version had the clip ring hanging over nothing, which needed a thicker wall. I also printed it flat without feet, so it needs stick-on bumpers.

The mute button didn’t make it. Getting it to sit where it could be pressed inside the deeper base was more trouble than it was worth.

After it was all together Haro stopped responding. A speaker wire had broken and I’d resoldered it, so I figured that was it. Nope, I’d bumped the button putting everything together and muted him. (Muted Haro has dim eyes. Now I know.)

He works now. “Hello Haro, turn off the Gundam lights” does exactly that.

Still to do: tune the wake word now that he’s in the base (a few times he only just heard me), and eventually swap in Claude as his brain with a real Haro personality.

* * *
