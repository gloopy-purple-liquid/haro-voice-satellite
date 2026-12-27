# Haro TTS add-on

Serves one TTS voice, **Haro**, over the Wyoming protocol on port 10210. It runs Piper `en_US-amy-medium` and then the approved "slow1" robot filter (see the design doc).

## Install (HAOS)

1. Install the **Samba share** or **Advanced SSH & Web Terminal** add-on, which gives you access to `/addons`.
2. Copy this whole `haro-tts/` folder to `/addons/haro_tts/`. Leave out `.venv/`, `tests/`, `uv.lock` and `__pycache__/`. Include `voices/en_US-amy-medium.onnx{,.json}`: the image bundles the voice because the HA build sandbox couldn't reach the Hugging Face CDN. Copy with `cp`, since rsync fails on the Samba share.
3. Go to Settings → Add-ons → Add-on Store → ⋮ → **Check for updates**. **Haro TTS** appears under *Local add-ons*. Install it (the build takes a few minutes), then start it.
4. Go to Settings → Devices & services → Add integration → **Wyoming Protocol**. Host: `local-haro-tts`, port `10210`. If that hostname doesn't resolve, use the HA machine's IP.

## Options

- `interjection_p` (0–1, default 0.3) is how often "Haro! Haro!" gets added before a reply. It's never added to replies that start with "Sorry" or "Haro". Set it to 0 once Claude handles the persona.

## Verified

- TTS entity id: `tts.haro_tts`, voice `Haro` (add-on slug `local_haro_tts`, verified 2026-11-21)
- Latency: `tts_get_url` + fetch for a 7.1 s line ≈ 0.7 s (3 runs, 0.66–0.70 s). Target was ≤ 4 s.
