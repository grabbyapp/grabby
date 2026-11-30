#!/usr/bin/env python3
"""Sign a Grabby release asset with the update Ed25519 key.

Usage: python tools/sign_update.py <file> [out.sig]

The private key is read from GRABBY_UPDATE_SIGNING_KEY: either PEM text (with
real newlines or literal \\n characters) or base64 of the raw 32-byte seed.
Never commit that key to the repository.
"""
import base64
import os
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519


def load_key(raw):
    raw = raw.strip()
    if "-----BEGIN" in raw:
        pem = raw.replace("\\n", "\n").encode("utf-8")
        key = serialization.load_pem_private_key(pem, password=None)
        if not isinstance(key, ed25519.Ed25519PrivateKey):
            raise ValueError("the signing key is not an Ed25519 private key")
        return key
    seed = base64.b64decode("".join(raw.split()), validate=True)
    return ed25519.Ed25519PrivateKey.from_private_bytes(seed)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) not in (1, 2):
        print("usage: python tools/sign_update.py <file> [out.sig]", file=sys.stderr)
        return 2

    secret = os.environ.get("GRABBY_UPDATE_SIGNING_KEY", "").strip()
    if not secret:
        print("error: GRABBY_UPDATE_SIGNING_KEY is not set. Add the private key as a "
              "GitHub Actions secret (Settings > Secrets and variables > Actions).", file=sys.stderr)
        return 2

    src, out = argv[0], (argv[1] if len(argv) == 2 else argv[0] + ".sig")
    try:
        with open(src, "rb") as f:
            data = f.read()
    except OSError as e:
        print(f"error: could not read {src}: {e}", file=sys.stderr)
        return 2

    try:
        key = load_key(secret)
        signature = key.sign(data)
    except Exception as e:  # noqa - bad key material must never silently pass
        print(f"error: could not load GRABBY_UPDATE_SIGNING_KEY: {e}", file=sys.stderr)
        return 2

    try:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "wb") as f:
            f.write(base64.b64encode(signature))
    except OSError as e:
        print(f"error: could not write {out}: {e}", file=sys.stderr)
        return 2

    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
