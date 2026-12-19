#!/usr/bin/env python3
"""Check the snapshot manifest and its OpenTimestamps proof.

Run from anywhere:  python timestamp/check.py
Needs: pip install opentimestamps-client   (only for the .ots part)
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = os.path.join(HERE, "MANIFEST.sha256")
PROOF = os.path.join(HERE, "MANIFEST.sha256.ots")

bad = 0
n = 0
for line in open(MANIFEST, encoding="ascii").read().splitlines():
    if not line.strip():
        continue
    h, rel = line.split("  ", 1)
    n += 1
    f = os.path.join(ROOT, rel)
    if not os.path.exists(f):
        print("MISSING", rel)
        bad += 1
        continue
    g = hashlib.sha256(open(f, "rb").read()).hexdigest()
    if g != h:
        print("MISMATCH", rel)
        bad += 1
print("manifest: %d files, %d bad" % (n, bad))

digest = hashlib.sha256(open(MANIFEST, "rb").read()).hexdigest()
print("manifest sha256:", digest)

try:
    from opentimestamps.core.timestamp import DetachedTimestampFile
    from opentimestamps.core.serialize import BytesDeserializationContext
except ImportError:
    print("opentimestamps-client not installed; skipping the .ots check")
    sys.exit(0 if bad == 0 else 1)

ctx = BytesDeserializationContext(open(PROOF, "rb").read())
ts = DetachedTimestampFile.deserialize(ctx).timestamp
print("ots commits to:", ts.msg.hex())
print("ots digest ok:", ts.msg.hex() == digest)

att = list(ts.all_attestations())
print("attestations:", len(att))
for _, a in att:
    name = type(a).__name__
    if "Bitcoin" in name or "Litecoin" in name:
        print("  BLOCK ATTESTATION:", name, "height", getattr(a, "height", "?"))
    else:
        print("  ", name)
