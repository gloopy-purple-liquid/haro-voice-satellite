import argparse
import asyncio
import logging

from .server import build_server


def main() -> None:
    ap = argparse.ArgumentParser(prog="haro_tts")
    ap.add_argument("--uri", default="tcp://0.0.0.0:10210")
    ap.add_argument("--voice", required=True, help="path to en_US-amy-medium.onnx")
    ap.add_argument("--interjection-p", type=float, default=0.3)
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO)
    server = build_server(args.uri, args.voice, args.interjection_p)
    logging.info("haro-tts listening on %s", args.uri)
    asyncio.run(server.run_forever())


if __name__ == "__main__":
    main()
