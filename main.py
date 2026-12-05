#!/usr/bin/env python3
"""THE WORLD TODAY — Saturday 5 December 2026 (make.fun news-image-20261205).

Entry program: decodes the base64 payload in entry.png.b64 (stored
beside this file), verifies it is a whole 1024x1024 PNG with the
expected SHA-256, and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output). Python 3.13, standard library only. Deterministic:
every run writes identical bytes.
"""
import base64
import hashlib
import os

EXPECTED_SHA256 = "73104f111789ec278beba40fced9f26ac26f5b5a19ddebb79ddf387b4460e861"
EXPECTED_BYTES = 131945
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def load_payload():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "entry.png.b64")
    with open(path, "rb") as handle:
        raw = base64.b64decode(handle.read(), validate=True)
    if raw[:8] != PNG_MAGIC:
        raise SystemExit("entry payload is not a PNG")
    if len(raw) != EXPECTED_BYTES:
        raise SystemExit(
            "entry payload size mismatch: got %d bytes, expected %d"
            % (len(raw), EXPECTED_BYTES))
    # IHDR chunk: width and height are big-endian uint32 at bytes 16-24.
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    if (width, height) != (1024, 1024):
        raise SystemExit(
            "entry payload is %dx%d, expected 1024x1024"
            % (width, height))
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("entry payload sha256 mismatch: " + digest)
    return raw


def main():
    image = load_payload()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as handle:
        handle.write(image)


if __name__ == "__main__":
    main()
