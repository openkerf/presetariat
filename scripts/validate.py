"""
Controleert elke preset tegen het schema, plus de regels die een schema niet
kan uitdrukken: unieke id's, en een id die past bij de inhoud.

Draait in CI op elke pull request, want een preset met een verkeerde
vermogenswaarde is niet een typefout maar verbrand materiaal.
"""

import json
import pathlib
import sys

import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    schema = json.loads((ROOT / "schema" / "preset.schema.json").read_text())
    validator = jsonschema.Draft202012Validator(schema)
    problems: list[str] = []
    seen: dict[str, str] = {}

    files = sorted((ROOT / "presets").glob("*.json"))
    if not files:
        print("Geen presets gevonden.")
        return 1

    for path in files:
        try:
            preset = json.loads(path.read_text())
        except json.JSONDecodeError as error:
            problems.append(f"{path.name}: ongeldige JSON — {error}")
            continue
        for error in validator.iter_errors(preset):
            where = "/".join(str(p) for p in error.path) or "(wortel)"
            problems.append(f"{path.name}: {where}: {error.message}")
        key = preset.get("id")
        if key:
            if key in seen:
                problems.append(f"{path.name}: id '{key}' staat ook in {seen[key]}")
            seen[key] = path.name
            if path.stem != key:
                problems.append(
                    f"{path.name}: bestandsnaam hoort gelijk te zijn aan het id '{key}'"
                )

    if problems:
        print(f"{len(problems)} probleem(en) in {len(files)} presets:\n")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"{len(files)} presets in orde.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
