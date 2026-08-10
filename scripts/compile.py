"""
Bundelt alle presets tot één `presets.json`.

De app haalt dat ene bestand op in plaats van honderden losse: dat is één
verzoek in plaats van honderden, en het bevat een versie zodat de app weet of
er iets veranderd is.
"""

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    presets = [
        json.loads(path.read_text())
        for path in sorted((ROOT / "presets").glob("*.json"))
    ]
    body = json.dumps(presets, sort_keys=True, ensure_ascii=False)
    catalogue = {
        "schema_version": 1,
        # Vingerafdruk van de inhoud, niet van het moment: dezelfde presets
        # geven dezelfde versie, ook bij een herbouw.
        "version": hashlib.sha256(body.encode()).hexdigest()[:12],
        "count": len(presets),
        "presets": presets,
    }
    target = ROOT / "presets.json"
    target.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(presets)} presets → {target} (versie {catalogue['version']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
