#!/usr/bin/env python3
"""Verify the extracted PS4 theme package layout, not just its PARAM.SFO."""
from pathlib import Path
from PIL import Image
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1])
required = [
    "Sc0/param.sfo", "Sc0/icon0.png", "Sc0/pic1.png",
    "Image0/theme.xml",
    "Image0/texture/background/homescreen.png",
    "Image0/texture/background/functionscreen.png",
    "Image0/texture/preview.png",
]
content_icons = [
    "browser", "disc", "discoverlay", "folder", "gallery",
    "library", "livefromps", "shareplay", "tvvideo", "usbmusic",
]
function_icons = [
    "community", "event", "friend", "message", "notification",
    "party", "power", "setting", "trophy",
]
required += [f"Image0/texture/content_icon/{name}.png" for name in content_icons]
required += [f"Image0/texture/function_icon/{name}.png" for name in function_icons]
required += [f"Image0/texture/function_icon/{name}_glow.png" for name in function_icons]

missing = [p for p in required if not (root / p).is_file()]
if missing:
    raise SystemExit("ERROR: missing canonical theme package files:\n" + "\n".join(missing))

sizes = {
    "Sc0/icon0.png": (512, 512),
    "Sc0/pic1.png": (1920, 1080),
    "Image0/texture/background/homescreen.png": (1920, 1080),
    "Image0/texture/background/functionscreen.png": (1920, 1080),
    "Image0/texture/preview.png": (740, 416),
}
sizes.update({f"Image0/texture/content_icon/{n}.png": (512, 512) for n in content_icons})
sizes.update({f"Image0/texture/function_icon/{n}.png": (128, 128) for n in function_icons})
sizes.update({f"Image0/texture/function_icon/{n}_glow.png": (152, 152) for n in function_icons})
for rel, expected in sizes.items():
    with Image.open(root / rel) as im:
        actual = im.size
    if actual != expected:
        raise SystemExit(f"ERROR: {rel}: expected {expected}, got {actual}")

xml = ET.parse(root / "Image0/theme.xml").getroot()
values = {child.tag: (child.text or "").strip() for child in xml}
for key, expected in {"format-version": "4.0", "themecolor": "5"}.items():
    if values.get(key) != expected:
        raise SystemExit(f"ERROR: theme.xml {key} must be {expected!r}, got {values.get(key)!r}")

print(f"PASS: extracted theme tree contains {len(required)} required files.")
print(f"PASS: checked {len(sizes)} PNG dimensions and theme.xml format/color.")
print("NOTE: this validates package structure only; it cannot certify PS4 hardware compatibility.")
