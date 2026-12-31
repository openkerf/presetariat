"""
Builds the one file the app fetches: presets.json, the release asset.

Never hand-edited and never committed. It is written at release time and attached to the
tag, and the app reads it from
`https://github.com/openkerf/presetariat/releases/latest/download/presets.json`.

That indirection is the whole of "curated" as a client can see it: a person merged the
entry, and then a person decided the set was worth shipping. A branch tip only has the
first of those two.

`version` is a hash of the bodies rather than a number somebody remembers to raise, so
two builds of the same content are the same version and any change is a new one.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_VERSION = 2

#: What the app puts in front of somebody who has just set up a machine. Kept as a list
#: rather than derived, because "the first settings a stranger should be handed" is a
#: judgement and not a query: one per common material, cutting before engraving.
STARTER = [
    "berkentriplex-3mm-snijden-co2-50w",
    "berkentriplex-3mm-graveren-raster-co2-50w",
    "berkentriplex-6mm-snijden-co2-50w",
    "populieren-triplex-3mm-snijden-co2-50w",
    "mdf-3mm-snijden-co2-50w",
    "mdf-3mm-graveren-vector-co2-50w",
    "acrylaat-gegoten-3mm-snijden-co2-50w",
    "acrylaat-gegoten-3mm-graveren-vector-co2-50w",
    "karton-2mm-snijden-co2-50w",
    "papier-0p3mm-snijden-co2-50w",
    "leer-plantaardig-gelooid-2mm-snijden-co2-50w",
    "vilt-wol-3mm-snijden-co2-50w",
    "berkentriplex-3mm-snijden-co2-80w",
    "berkentriplex-3mm-graveren-raster-co2-80w",
    "berkentriplex-6mm-snijden-co2-80w",
    "populieren-triplex-3mm-snijden-co2-80w",
    "mdf-3mm-snijden-co2-80w",
    "mdf-3mm-graveren-vector-co2-80w",
    "acrylaat-gegoten-3mm-snijden-co2-80w",
    "acrylaat-gegoten-3mm-graveren-vector-co2-80w",
    "karton-2mm-snijden-co2-80w",
    "papier-0p3mm-snijden-co2-80w",
    "leer-plantaardig-gelooid-2mm-snijden-co2-80w",
    "vilt-wol-3mm-snijden-co2-80w",
]


def main() -> int:
    presets = []
    for path in sorted((ROOT / "presets").glob("*.json")):
        presets.append(json.loads(path.read_text()))
    boards = []
    if (ROOT / "boards").is_dir():
        for path in sorted((ROOT / "boards").glob("*.json")):
            boards.append(json.loads(path.read_text()))

    bodies = json.dumps(
        {"presets": presets, "boards": boards}, sort_keys=True, ensure_ascii=False
    ).encode("utf-8")
    version = hashlib.sha256(bodies).hexdigest()[:12]

    known = {preset["id"] for preset in presets}
    missing = [one for one in STARTER if one not in known]
    if missing:
        print(f"The starter list names entries that are not here: {', '.join(missing)}")
        return 1

    counts = {"measured": 0, "starting_point": 0}
    for preset in presets:
        counts[preset.get("tier", "starting_point")] = (
            counts.get(preset.get("tier", "starting_point"), 0) + 1
        )

    payload = {
        "schema_version": SCHEMA_VERSION,
        "version": version,
        "released_at": datetime.date.today().isoformat(),
        # The licence travels with the data, because CC-BY means whoever passes it on has
        # to be able to say where it came from. Every entry carries its own `by` as well.
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "attribution": "The Presetariat contributors (openkerf/presetariat)",
        "counts": counts,
        "starter": STARTER,
        "boards": boards,
        "presets": presets,
    }
    out = ROOT / "presets.json"
    out.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    print(
        f"presets.json: {len(presets)} presets ({counts['measured']} measured), "
        f"{len(boards)} boards, version {version}, {out.stat().st_size // 1024} kB"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
