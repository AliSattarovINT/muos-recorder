"""Fetch verified optional modules on a desktop. Never load them here."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parent / "MUOS"
dest = root / "application/RECORDER/modules"
revision = "39eb5b2f1cb0f2931bc6d1c183d9562945aa1a16"
base = ("https://raw.githubusercontent.com/lorencouse/"
        f"muos-rg35xx-sp-bluetooth/{revision}/MUOS/application/Bluetooth/modules/")
checks = {}
for line in (root / "init/recorder-usb.sh").read_text().splitlines():
    if line.endswith(".ko"):
        digest, name = line.split()
        checks[name] = digest
if set(checks) != {"snd-hwdep.ko", "snd-usbmidi-lib.ko", "snd-usb-audio.ko"}:
    raise SystemExit("Unexpected module list")
dest.mkdir(exist_ok=True)
for name, digest in checks.items():
    path = dest / name
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(base + name, timeout=30) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise SystemExit(f"Checksum mismatch: {name}. Stop installation.")
    if not path.exists():
        with path.open("xb") as f:
            f.write(data)
    print("Verified", name)
