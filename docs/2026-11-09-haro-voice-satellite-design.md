# Haro Desk Voice Assistant: Design

Date: 2026-11-09
Status: draft, awaiting approval

## Intent

Turn the owner's **Figure-rise Mechanics THE GUNDAM BASE LIMITED HARO (Lighting Model)** (Bandai kit, ~80 mm tall, ships with a Bandai LED unit that lights the eyes through the plastic) into a desk-top voice assistant for their existing Home Assistant. You say "hello haro," Haro's eyes show it is listening, you ask it something ("turn on the office lights"), and it answers in a Haro-like robot voice. The long-term brain is Claude, so the device can handle both house control and open-ended questions. **v1 uses HA's built-in conversation agent (device control only), and Claude gets added later** (see "Later: Claude").

The point is charm: it should feel like Haro lives on the desk, not like a smart speaker with a ball glued on top.

## Goals (v1)

1. Wake word "hello haro," detected on the device.
2. Voice control of Home Assistant devices through HA's built-in conversation agent (`conversation.home_assistant`).
3. Replies spoken in the chosen Haro voice (below), with Haro flavor (see Personality).
4. Haro's eyes become RGB status indicators driven by the ESP32.
5. A 3D-printed base holding all electronics, with Haro mounted on top.

## Non-goals (v1, possibly later)

- Claude as the conversation agent. The owner only has a claude.ai login, and HA's Anthropic integration needs a separate Anthropic Console API key, so the owner chose to add Claude later. v1 must not block this.
- Up-to-date information (news, scores, prices). This doesn't apply until Claude is added, and even then it starts off (Claude's own knowledge only) for speed and cost. *(Claude's call.)*
- Calendar, "tell me about my day," email, weather briefings, and other personal-assistant features. The owner explicitly deferred these. Only devices and general questions are in scope for v1.
- A true clone of the show's Haro voice. No existing Haro RVC model was found, and the show has too little clean Haro dialogue to train one reliably. This is shelved.
- Moving arms or legs, or any other animation of the kit beyond the eyes.
- Battery power. The device is always plugged in via USB-C.

## Anti-goals (would be a failure even if it technically works)

- Audio streaming off the device all the time. The wake word runs on the ESP32. A server-side wake word is only a fallback.
- Haro sounding like a generic assistant voice, or Claude answering in long, assistant-style paragraphs.
- An enclosure that visually dominates Haro.
- Damaging the kit irreversibly when it can be avoided. Prefer routing wires through the existing stand/mount over drilling the shell.

## Constraints and existing environment

- **Home Assistant:** 2026.7.4 on HAOS (Supervisor present), running on a small PC with **no GPU**.
- **Already installed in HA:** `assist_pipeline`, Wyoming with `stt.faster_whisper`, `tts.piper`, `wake_word.openwakeword`, and the built-in `conversation.home_assistant` agent. **Not yet installed:** ESPHome integration/add-on (no ESPHome devices yet). No Anthropic integration and no API key, which is deferred.
- **Tools:** a 3D printer and an Apple Silicon Mac for training and firmware builds.
- **Kit size:** about 80 mm tall, so nothing fits inside Haro. All electronics go in the base.

## Decisions made with the owner

### Voice: "robot amy, slow1"

Prototyped and approved by ear on 2026-11-09. The exact recipe:

1. Piper voice `en_US-amy-medium`, `--length-scale 1.0`, output 22050 Hz.
2. Post-process with this ffmpeg filter chain:

```
asetrate=22050*1.6,aresample=44100,atempo=0.72,
acrusher=bits=10:mix=0.35:mode=log,
flanger=delay=1:depth=1:regen=40:speed=8,
vibrato=f=11:d=0.12,
highpass=f=250,volume=1.4
```

The result is pitched up 1.6×, with light bit-crush, comb flange, and warble, at roughly 1.15× natural speaking speed. The owner first heard a faster version (atempo 0.8 with length-scale 0.85), found it too fast, and picked this one. The reference clip is `robot_amy_slow1.wav`, in the brainstorming session's scratchpad, which is temporary. Regenerate it from the recipe if needed.

Synthesis took about 1.3 s for a 3-sentence line on the M1 (including model load). The micro PC is expected to take 2 to 3 times as long, which is acceptable.

**Integration requirement:** HA must be able to select this as a TTS voice ("Haro") in an Assist pipeline. Piper alone can't apply the filter, so a small TTS service is needed that runs Piper and then the filter chain and is exposed to HA. Wrapping it as a Wyoming TTS server, packaged as a local HAOS add-on, is the expected route. The builder chooses the exact packaging.

### Personality

Haro style means short sentences, cheerful, with occasional signature interjections and repetition ("Haro! Haro!", "Genki! Genki!", repeating a key word). The style is flavor and must never replace or garble the actual answer.

- **v1 (built-in agent):** the built-in agent's replies are fixed ("Turned on the office lights"). Haro flavor in v1 comes from (a) the Haro TTS service occasionally adding an interjection, e.g. "Haro! Haro!" before a reply some of the time, never on error messages, and (b) optionally customizing HA's intent response text through custom sentences/responses. *(Claude's call. The builder decides the exact mechanism and frequency.)*
- **Later (Claude):** the system prompt carries the persona instead, and the TTS interjection should be turned off or toned down so it doesn't double up.

### Hardware: separate boards (owner's choice)

The owner prefers separate mic and amp boards over gutting a Home Assistant Voice Preview Edition.

- **MCU:** ESP32-S3 **with PSRAM** (needed for on-device wake word plus audio). A small board such as the Seeed XIAO ESP32-S3 (8 MB PSRAM, USB-C) is suggested for the tight base. The builder can substitute.
- **Mic:** INMP441 I2S MEMS mic board.
- **Amp:** MAX98357A I2S class-D amp board.
- **Speaker:** about 40 mm full-range, 4 to 8 Ω, sized to fit the base.
- **Eyes:** replace the Bandai LED unit with small addressable RGB LEDs (e.g., WS2812B-2020 / SK6805 or pre-wired "nano" LEDs), driven by the ESP32. The wiring runs from Haro down into the base.
- **Power:** USB-C into the MCU board.

### Enclosure (owner's dimensions)

- A cone-shaped base about **3 × 3 in (~76 mm) at the footprint**, tapering upward, with Haro mounted on top.
- **As short as the parts allow.** The owner wants it low, so the parts layout should minimize height.
- **The base replaces the kit's own stand.** Haro sits directly on top of the base. The builder designs the mount to match the kit's existing stand interface.

### Physical control *(Claude's call. The owner can overrule.)*

One small button on the base. A short press toggles mic mute (the eyes show a distinct "muted" color while muted), and a long press starts listening without the wake word. No volume knob, since volume is controlled from HA.
- The mic and speaker need openings (a grille). Keep the mic acoustically separated from the speaker as much as practical.
- Haro must be removable or serviceable enough to get at the eye LED wiring.

### Wake word

**Pronunciation (from the owner):** "hello HAH-ro". The "a" is as in "father," and the stress falls on the first syllable of Haro. Synthetic training samples must match this. Check the TTS generator's output by ear, and use a phonetic spelling if it mispronounces "haro." Owner-approved by ear (2026-11-23): **"hello hahro"** (espeak /ˈhɑːɹoʊ/). "hah-roh" adds a pause; "haro" comes out as "harrow".

"hello haro," a custom **microWakeWord** model running on the ESP32-S3 (trained on the Mac, e.g., with the community microWakeWord training flow using synthetic samples). **Fallback:** if the on-device model is unreliable, use HA's existing openWakeWord with a custom "hello haro" model instead. That means streaming audio to HA, which is acceptable only as a fallback.

### Eye states

| State | Eyes | Source |
|---|---|---|
| Idle | **Steady on**, at normal brightness | Owner |
| Wake word heard / listening | Soft pulse | Claude, accepted |
| Thinking (STT / agent) | Flicker or "spinning" effect | Claude, accepted |
| Speaking | Brighter than idle, flickering with the speech | Claude's call, since idle is now steady |
| Muted (button) | Steady but dim (~12% vs idle 60%) | Owner 2026-11-21: the kit lenses are red, so every state shows as red and states must differ by brightness/pattern, not color |
| Error / no connection | **Blinking** (red) | Owner said blinking; red is Claude's call |

The eyes should also be exposed to HA as a `light` entity so automations can use them later (e.g., a doorbell flash). In v1 that's only the exposure, with no automations built.

## Request flow

```
"hello haro" ──▶ ESP32-S3 (microWakeWord) ──▶ eyes: listening
                    │ audio stream
                    ▼
            HA Assist pipeline
              STT: faster-whisper (existing)
              Conversation: v1 = HA built-in agent (existing)
                            later = Claude, Haro persona, "prefer local" on
              TTS: "Haro" service = Piper amy + filter (new)
                    │ audio
                    ▼
            ESP32-S3 ──▶ MAX98357A ──▶ speaker   (eyes: speaking → idle)
```

## Left to the builder

- Exact ESP32 board, pinout, speaker model, and LED part.
- ESPHome configuration details. HA's Voice PE ESPHome config is a good reference for voice_assistant, micro_wake_word, and media_player.
- How the Haro TTS service is packaged and deployed on HAOS.
- Which HA entities are exposed to Assist (start with lights and other low-risk devices).
- The mechanical design of the base: Haro mount, wire path, grille, and how it opens for service.
- The eye-LED retrofit method, after inspecting the Bandai LED unit and the kit's stand.

## Later: Claude

This isn't part of v1, but it's recorded so v1 doesn't paint it into a corner:

- The owner creates an Anthropic Console account and API key with prepaid credit and a monthly spending limit. The owner does this personally.
- Add HA's Anthropic integration and point the Haro pipeline's conversation agent at it, with **"prefer handling commands locally"** enabled so simple device commands stay free and instant.
- Prefer a fast model (e.g., Haiku 5.5) for voice latency.
- Write the Haro-persona system prompt and tone down the TTS-side interjections.

## Success looks like

From the desk chair, with normal background noise, "hello haro, turn on the office lights" works on the first try most of the time. The eyes visibly react at each stage. The reply comes back in the robot-amy Haro voice, short and in character, within a few seconds.
