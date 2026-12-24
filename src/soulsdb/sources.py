"""Downloads the two public source files at a fixed commit and checks that they have not changed."""

from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from soulsdb import jsliteral

CACHE = Path(os.environ.get("SOULSDB_CACHE", Path.home() / ".cache" / "soulsdb"))


@dataclass(frozen=True)
class Source:
    repository: str
    commit: str
    path: str
    sha256: str

    @property
    def url(self) -> str:
        return f"https://raw.githubusercontent.com/{self.repository}/{self.commit}/{self.path}"


BOSSES = Source(
    "danielpmonteyro/soulsborne",
    "748a35ba5faf135dd71234c474ffc9466732d9f8",
    "dark-souls-1/bossData.json",
    "bc8e17afd8364c5e5ed9a81188469dc5461ee7342144f68fbae06235c5d0b994",
)
ITEMS = Source(
    "ThomasLincoln/Souls_API",
    "e98dd8aa298434d2280e3cfe1a72b5ba57206f6b",
    "src/database/seeds/items.js",
    "0622adebbe57f97ecbaa35ad23f6b2eb6810afddd78a756bba06c0cb570f1d37",
)


def fetch(source: Source, cache: Path = CACHE) -> str:
    """Text of a source file, from the cache or from GitHub. A different checksum stops the build."""
    path = cache / source.sha256[:16] / Path(source.path).name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(source.url, timeout=60) as response:
            path.write_bytes(response.read())
    data = path.read_bytes()
    found = hashlib.sha256(data).hexdigest()
    if found != source.sha256:
        path.unlink()
        raise RuntimeError(f"{source.url}: sha256 is {found}, expected {source.sha256}")
    return data.decode("utf-8")


class _Unused:
    """Stands for the texts this project does not read."""

    def __getitem__(self, index: int) -> None:
        return None


def raw_bosses() -> list[dict]:
    return json.loads(fetch(BOSSES))


def raw_items() -> list[dict]:
    """Rows of the item list: name, type and the texts that say where the item can be found."""
    code = fetch(ITEMS)
    texts = jsliteral.constant(code, "Localizacao")
    rows = jsliteral.constant(code, "items", {"location": texts, "usage": _Unused(), "notes": _Unused()})
    return [
        {
            "name": " ".join(row["Name"].split()),
            "type": " ".join(row["Type"].split()),
            "where": [text for text in row["Availability"].values() if text.strip()],
        }
        for row in rows
    ]
