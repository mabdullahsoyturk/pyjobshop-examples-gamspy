"""Project scheduling instances of PSPLIB from the PyJobShop repository.

They are not part of this repository, because the terms of PSPLIB are not stated there. They are downloaded on first
use, checked against a hash and kept in data/cache.
"""

import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "data" / "cache"
SOURCE = "https://raw.githubusercontent.com/PyJobShop/PyJobShop/20d51abc40c11d32880898f038c4addc1e6e77c5/examples/data"
FILES = {
    "j9041_6.sm": "20ec4b873ace12a442803acded208b665f67b125f45d895180e0cca2a1b1b8ef",
    "r54_9.mm": "f07837a18503c27a5ec1000f1ebd9450061849dd8dd430c56b31e9978434b4a6",
}


def fetch(name: str) -> Path:
    url, target = f"{SOURCE}/{name}", CACHE / Path(name).name
    if not target.exists():
        with urllib.request.urlopen(url, timeout=120) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != FILES[name]:
            raise RuntimeError(f"{url} has changed since the reference values were recorded")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as file:
            file.write(content)
        os.replace(file.name, target)  # atomic, because several tests may download at the same time
    return target
