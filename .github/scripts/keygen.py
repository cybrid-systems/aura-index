#!/usr/bin/env python3
"""Generate an ed25519 key for signing aura-index lines.

    python3 .github/scripts/keygen.py <private-key-file>

Writes the private key as PKCS#8 PEM to <private-key-file> (mode 0600; an
existing file is never overwritten) and prints only the public key in the
form config.json `keys` takes: ed25519:<64 lowercase hex>. The private key
is never printed. Needs the `cryptography` package.
"""

from __future__ import annotations

import os
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = sys.argv[1]
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print(f"error: {path} exists; refusing to overwrite", file=sys.stderr)
        return 1
    with os.fdopen(fd, "wb") as out:
        out.write(pem)
    os.chmod(path, 0o600)
    raw = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    print("ed25519:" + raw.hex())
    return 0


if __name__ == "__main__":
    sys.exit(main())
