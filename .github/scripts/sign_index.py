#!/usr/bin/env python3
"""Sign aura-index lines that carry no `sig`.

    python3 .github/scripts/sign_index.py [--names aura-] [--key-env VAR | --key-file F] <file>...

For each NDJSON line in the given package files whose name starts with one
of --names (default `aura-`) and that has no `sig`, add
`"sig":"ed25519:<128 hex>"`: ed25519 over the raw SHA-256 of the canonical
JSON of the line without `sig` (sorted keys, no whitespace), the rule in
cybrid-systems/aura docs/pkg/index.md. Lines that already carry `sig` and
lines of other names are left byte-for-byte unchanged.

The private key is PKCS#8 PEM (.github/scripts/keygen.py writes that) or 64 hex digits
of the raw seed, read from the environment variable --key-env (default
AURA_INDEX_SIGNING_KEY) or from --key-file. It is never printed. The public
key that signed is printed, so a run can be matched to config.json `keys`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, load_pem_private_key


def load_key(text: str) -> Ed25519PrivateKey:
    text = text.strip()
    if text.startswith("-----BEGIN"):
        key = load_pem_private_key(text.encode(), password=None)
        if not isinstance(key, Ed25519PrivateKey):
            raise SystemExit("error: the signing key is not ed25519")
        return key
    if len(text) == 64:
        try:
            return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(text))
        except ValueError:
            pass
    raise SystemExit("error: the signing key is neither PKCS#8 PEM nor 64 hex digits")


def canonical(obj: object) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


def sign_line(obj: dict[str, object], key: Ed25519PrivateKey) -> dict[str, object]:
    digest = hashlib.sha256(canonical(obj)).digest()
    out = dict(obj)
    out["sig"] = "ed25519:" + key.sign(digest).hex()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="sign aura-index lines without sig")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--names", action="append", default=None, help="name prefix to sign (default aura-)")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--key-env", default="AURA_INDEX_SIGNING_KEY")
    src.add_argument("--key-file")
    args = ap.parse_args()
    prefixes = args.names or ["aura-"]
    if args.key_file:
        text = Path(args.key_file).read_text()
    else:
        text = os.environ.get(args.key_env, "")
        if not text:
            raise SystemExit(f"error: {args.key_env} is empty")
    key = load_key(text)
    pub = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    print("signing key: ed25519:" + pub.hex())
    signed = 0
    for name in args.files:
        path = Path(name)
        lines = path.read_text(encoding="utf-8").splitlines()
        out: list[str] = []
        for line in lines:
            if not line.strip():
                out.append(line)
                continue
            obj = json.loads(line)
            if "sig" in obj or not any(str(obj.get("name", "")).startswith(p) for p in prefixes):
                out.append(line)
                continue
            out.append(json.dumps(sign_line(obj, key), ensure_ascii=False, separators=(",", ":")))
            signed += 1
            print(f"signed {obj.get('name')} {obj.get('vers')}")
        path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{signed} line(s) signed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
