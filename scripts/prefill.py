"""
Eerste vulling van de catalogus.

Deze waarden zijn **startpunten**, geen gemeten resultaten: ze staan als
`handmatig` en `verified: false` in de catalogus. Ze bestaan zodat een nieuwe
gebruiker niet vanaf nul hoeft te gokken, en zodat er iets is om een testraster
omheen te leggen. Zodra iemand een raster brandt, hoort de gemeten waarde deze
te vervangen — dan met `kind: testraster`.

Referentiemachine: CO2-glasbuis van 80 W met een 50,8 mm lens.
"""

import json
import pathlib
import re
import unicodedata

MACHINE = {"laser_type": "co2-glass", "power_watt": 80, "lens_mm": 50.8}

# (materiaal, synoniemen, dikte, bewerking, snelheid mm/s, vermogen %, passes)
ROWS = [
    ("Berkentriplex", ["berken multiplex", "birch plywood"], 3, "snijden", 12, 65, 1),
    ("Berkentriplex", ["berken multiplex", "birch plywood"], 4, "snijden", 9, 70, 1),
    ("Berkentriplex", ["berken multiplex", "birch plywood"], 6, "snijden", 6, 80, 1),
    ("Berkentriplex", ["berken multiplex", "birch plywood"], 3, "graveren-vector", 250, 20, 1),
    ("Berkentriplex", ["berken multiplex", "birch plywood"], 3, "graveren-raster", 350, 25, 1),
    ("MDF", ["medium density fibreboard"], 3, "snijden", 10, 70, 1),
    ("MDF", ["medium density fibreboard"], 6, "snijden", 5, 85, 1),
    ("MDF", ["medium density fibreboard"], 3, "graveren-vector", 220, 22, 1),
    ("Acrylaat (gegoten)", ["plexiglas", "PMMA", "cast acrylic"], 3, "snijden", 14, 60, 1),
    ("Acrylaat (gegoten)", ["plexiglas", "PMMA", "cast acrylic"], 5, "snijden", 8, 75, 1),
    ("Acrylaat (gegoten)", ["plexiglas", "PMMA", "cast acrylic"], 8, "snijden", 4, 90, 1),
    ("Acrylaat (gegoten)", ["plexiglas", "PMMA", "cast acrylic"], 3, "graveren-vector", 300, 25, 1),
    ("Acrylaat (geëxtrudeerd)", ["extruded acrylic", "XT"], 3, "snijden", 16, 55, 1),
    ("Populieren triplex", ["poplar plywood"], 3, "snijden", 14, 60, 1),
    ("Massief eiken", ["oak", "eikenhout"], 6, "snijden", 4, 90, 2),
    ("Massief eiken", ["oak", "eikenhout"], 6, "graveren-vector", 180, 30, 1),
    ("Karton", ["cardboard", "grijsbord"], 2, "snijden", 30, 35, 1),
    ("Papier", ["paper", "kaartpapier"], 0.3, "snijden", 60, 20, 1),
    ("Leer (plantaardig gelooid)", ["leather", "veg-tan"], 2, "snijden", 20, 45, 1),
    ("Leer (plantaardig gelooid)", ["leather", "veg-tan"], 2, "graveren-vector", 300, 18, 1),
    ("Vilt (wol)", ["felt", "wolvilt"], 3, "snijden", 25, 40, 1),
    ("Kurk", ["cork"], 3, "snijden", 18, 50, 1),
    ("Rubber (lasergraveerbaar)", ["laser rubber", "stempelrubber"], 2.3, "graveren-raster", 200, 60, 1),
    ("Glas", ["glass"], None, "markeren", 300, 35, 1),
    ("Geanodiseerd aluminium", ["anodised aluminium"], None, "markeren", 400, 60, 1),
    ("Steen (leisteen)", ["slate", "leisteen"], None, "graveren-vector", 250, 45, 1),
]

NOTE = (
    "Startwaarde, niet gemeten. Brand een testraster voordat je hier op vertrouwt."
)


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-")


def main() -> None:
    target = pathlib.Path(__file__).resolve().parent.parent / "presets"
    target.mkdir(exist_ok=True)
    for material, synonyms, thickness, operation, speed, power, passes in ROWS:
        thick = "" if thickness is None else f"-{str(thickness).replace('.', 'p')}mm"
        key = f"{slug(material)}{thick}-{slug(operation)}-co2-80w"
        preset = {
            "id": key,
            "material": material,
            "synonyms": synonyms,
            "thickness_mm": thickness,
            "operation": operation,
            "machine": MACHINE,
            "speed_mm_s": speed,
            "power_percent": power,
            "passes": passes,
            "air_assist": operation != "markeren",
            "focus_offset_mm": 0,
            "note": NOTE,
            "source": {"kind": "handmatig", "by": "presetariat-prefill"},
            "verified": False,
        }
        path = target / f"{key}.json"
        path.write_text(json.dumps(preset, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(ROWS)} presets geschreven naar {target}")


if __name__ == "__main__":
    main()
