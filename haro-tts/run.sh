#!/bin/sh
set -e
P=0.3
if [ -f /data/options.json ]; then
  P=$(jq -r '.interjection_p // 0.3' /data/options.json)
fi
cd /app
exec python -m haro_tts --uri tcp://0.0.0.0:10210 --voice /voices/en_US-amy-medium.onnx --interjection-p "$P"
