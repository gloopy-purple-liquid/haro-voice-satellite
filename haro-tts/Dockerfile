FROM python:3.12-slim-bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg curl jq \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Voice is bundled in the build context (voices/, gitignored) rather than
# downloaded: the HA build sandbox could not reach the Hugging Face CDN.
# Fetch: https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/amy/medium
COPY voices/en_US-amy-medium.onnx voices/en_US-amy-medium.onnx.json /voices/

COPY haro_tts ./haro_tts
COPY run.sh /run.sh
RUN chmod +x /run.sh

CMD ["/run.sh"]
