#!/usr/bin/env python3
"""Verify the PS4 system-theme identity in a PARAM.SFO."""
from pathlib import Path
import struct
import sys

path = Path(sys.argv[1])
raw = path.read_bytes()
if len(raw) < 0x14 or raw[:4] != b"\x00PSF":
    raise SystemExit("ERROR: invalid PARAM.SFO header")

_, version, key_base, data_base, count = struct.unpack_from("<4sIIII", raw, 0)
values = {}
for i in range(count):
    off = 0x14 + i * 0x10
    key_off, fmt, length, max_len, data_off = struct.unpack_from("<HHIII", raw, off)
    key_start = key_base + key_off
    key_end = raw.find(b"\0", key_start)
    if key_end < 0:
        raise SystemExit("ERROR: malformed SFO key")
    key = raw[key_start:key_end].decode("utf-8", "strict")
    start = data_base + data_off
    payload = raw[start:start + length]
    if len(payload) != length:
        raise SystemExit(f"ERROR: truncated SFO value: {key}")
    if fmt == 0x0404:
        if length < 4:
            raise SystemExit(f"ERROR: malformed integer field: {key}")
        values[key] = struct.unpack_from("<I", payload)[0]
    elif fmt in (0x0204, 0x0004):
        values[key] = payload.split(b"\0", 1)[0].decode("utf-8", "replace")

required = {
    "ATTRIBUTE": 0,
    "CATEGORY": "ac",
    "IRO_TAG": 2,
    "FORMAT": "obs",
    "CONTENT_VER": "01.00",
}
for key, expected in required.items():
    actual = values.get(key)
    print(f"{key}={actual!r}")
    if actual != expected:
        raise SystemExit(f"ERROR: {key} must be {expected!r}, got {actual!r}")

for key in ("APP_TYPE", "APP_VER", "DOWNLOAD_DATA_SIZE", "PARENTAL_LEVEL",
            "REMOTE_PLAY_KEY_ASSIGN", "SYSTEM_VER"):
    if key in values:
        raise SystemExit(f"ERROR: application-only field {key} must not exist in a system-theme SFO")

if any(key.startswith("SERVICE_ID_ADDCONT_ADD_") or key.startswith("USER_DEFINED_PARAM_") for key in values):
    raise SystemExit("ERROR: application/add-on-only fields found in system-theme SFO")

print("PASS: PARAM.SFO matches the system-theme profile and contains no application/add-on fields.")
