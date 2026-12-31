"""
Everything about a contribution that a machine can check, so that a human only has to
judge what a machine cannot.

Runs on every pull request. A preset with the wrong power in it is not a typing mistake
but burnt material, and in the worst case a fire — so the checks that can be mechanical
are mechanical, and the ones that cannot are written out in CURATION.md for whoever
presses Merge.

Five checks, none of them a judgement:

1. **The schema**, and the id equal to the file name. A board's uid likewise.
2. **The tuple rule**, in two strengths. Two entries whose material names come to the
   same thing — "Berkentriplex" and "berken multiplex" — are a duplicate and an error.
   Two entries in the same *family* whose names really differ are a **warning** the
   reviewer has to answer, because cast and extruded acrylic are one family and two
   materials, and CI is not the one to decide which. Without either, forty variants of
   3 mm birch arrive and nobody can say which to use; with only the strong form, a real
   distinction cannot be recorded at all.
3. **No laundering.** A measured entry may not carry `derived_from`: a number that came
   out of this catalogue cannot be washed back into it as evidence.
4. **The evidence gate.** A measured entry needs a board, a photograph of that board, and
   a code *in* that photograph that names the board. This is the one check that separates
   "somebody says they burned it" from "here is the tile".
5. **presets.json is not in the repository.** It is built at release time. One big
   generated file in a repository with contributors is a merge conflict on every pull
   request, and that is how a curated set turns into one nobody wants to touch.

`python tools/validate.py` runs the lot locally and prints the same words CI prints.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
UID = re.compile(r"^OK1[0-9A-HJKMNP-TV-Z]{8}$")

#: The wattage bands the tuple rule counts in. A 50 W and an 80 W CO2 laser are two
#: different machines as far as a sheet of plywood is concerned; a 60 and a 65 are not.
BANDS = ((0, 15), (16, 45), (46, 65), (66, 90), (91, 150), (151, 100000))


def band_of(watt) -> str:
    try:
        value = float(watt)
    except (TypeError, ValueError):
        return "unknown"
    for low, high in BANDS:
        if low <= value <= high:
            return f"{low}-{high}"
    return "unknown"


def families() -> dict:
    payload = json.loads((ROOT / "schema" / "families.json").read_text())
    return payload["families"]


def family_of(material: str, table: dict) -> str:
    """
    Which family a material name belongs to, by the same words the app uses.

    The words are multilingual on purpose — somebody writes "Berkentriplex" and somebody
    else "birch plywood", and the tuple rule has to see one material. A name that matches
    nothing is its own family under its own lower-cased name, so an unusual material is
    still counted once rather than lumped in with everything else unknown.
    """
    words = material.lower()
    hits = [
        name for name, triggers in table.items() if any(w in words for w in triggers)
    ]
    return "+".join(sorted(hits)) if hits else words.strip()


def read(path: pathlib.Path, problems: list) -> dict | None:
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as error:
        problems.append(f"{path.name}: not valid JSON — {error}")
        return None


def check_schema(kind: str, files: list, problems: list) -> list:
    schema = json.loads((ROOT / "schema" / f"{kind}.schema.json").read_text())
    validator = jsonschema.Draft202012Validator(schema)
    out = []
    key = "id" if kind == "preset" else "uid"
    for path in files:
        entry = read(path, problems)
        if entry is None:
            continue
        for error in validator.iter_errors(entry):
            where = "/".join(str(part) for part in error.path) or "(root)"
            problems.append(f"{path.name}: {where}: {error.message}")
        if entry.get(key) != path.stem:
            problems.append(
                f"{path.name}: the {key} is {entry.get(key)!r} and the file is called "
                f"{path.stem!r}. They have to be the same, because that is what makes an "
                "entry findable by name."
            )
        out.append((path, entry))
    return out


def plain(name: str) -> str:
    """
    A material name reduced to what it really says.

    Case, punctuation and the order of the words go, so that "Berkentriplex",
    "berken multiplex" and "Berken-multiplex" are one material — which is the duplicate
    the strong half of the tuple rule exists to refuse. What stays is every word,
    including a qualifier: "Acrylaat (gegoten)" and "Acrylaat (geëxtrudeerd)" are two
    materials that cut differently, and a rule that flattened those would make the
    catalogue unable to record a real distinction.
    """
    words = re.findall(r"[a-z0-9]+", name.lower())
    return " ".join(sorted(words))


def check_tuples(presets: list, problems: list, warnings: list) -> None:
    table = families()
    by_name: dict[tuple, str] = {}
    by_family: dict[tuple, tuple[str, str]] = {}
    for path, preset in presets:
        shape = (
            preset.get("thickness_mm"),
            preset.get("operation"),
            (preset.get("machine") or {}).get("laser_type"),
            band_of((preset.get("machine") or {}).get("power_watt")),
            preset.get("tier"),
        )
        material = preset.get("material", "")
        strong = (plain(material), *shape)
        if strong in by_name:
            problems.append(
                f"{path.name} and {by_name[strong]} are the same entry: {material}, "
                f"{shape[0]} mm, {shape[1]}, {shape[2]} in the {shape[3]} W band, tier "
                f"{shape[4]}. Reconcile them into one — the catalogue holds one of each, "
                "which is what keeps it a set and not a drawer."
            )
            continue
        by_name[strong] = path.name

        family = (family_of(material, table), *shape)
        if family in by_family:
            other, other_material = by_family[family]
            warnings.append(
                f"{path.name} ({material}) and {other} ({other_material}) are the same "
                f"{family[0]} at {shape[0]} mm, {shape[1]}, {shape[2]}, {shape[3]} W, "
                f"tier {shape[4]}. If those are two names for one material, keep one. If "
                "they really are two materials — cast and extruded acrylic are — say so "
                "in the note of each, and tick the box in the pull request."
            )
            continue
        by_family[family] = (path.name, material)


def check_evidence(presets: list, boards: dict, problems: list) -> None:
    for path, preset in presets:
        tier = preset.get("tier")
        derived = preset.get("derived_from")
        if tier == "measured":
            if derived:
                problems.append(
                    f"{path.name}: a measured entry cannot say derived_from "
                    f"({derived!r}). A number that came out of this catalogue is not "
                    "evidence for itself; burn it and point at the board."
                )
            uid = preset.get("board")
            if not uid:
                problems.append(
                    f"{path.name}: a measured entry needs the board it was read off. "
                    "Without one there is nothing anybody can check."
                )
            elif uid not in boards:
                problems.append(
                    f"{path.name}: names board {uid}, and boards/{uid}.json is not here."
                )
            if not preset.get("measured_at"):
                problems.append(f"{path.name}: a measured entry needs measured_at.")
            if not preset.get("result"):
                problems.append(
                    f"{path.name}: a measured entry needs a result — whether it cut "
                    "through, and how much it charred. A number without an outcome is "
                    "not something anybody can judge."
                )
        elif preset.get("board"):
            problems.append(
                f"{path.name}: only a measured entry points at a board. A starting point "
                "that names one claims evidence it does not have."
            )
        if derived:
            other = ROOT / "presets" / f"{derived}.json"
            if not other.is_file():
                problems.append(f"{path.name}: derived_from {derived!r} does not exist.")
            else:
                mine = (preset.get("machine") or {}).get("power_watt")
                theirs = (json.loads(other.read_text()).get("machine") or {}).get(
                    "power_watt"
                )
                if mine and theirs and abs(float(mine) - float(theirs)) > 1e-6:
                    problems.append(
                        f"{path.name}: derived from {derived}, which is {theirs} W while "
                        f"this is {mine} W. Adjusting a number across wattages is a new "
                        "guess, not a derivation — say so in the note and drop the field."
                    )


def check_photos(boards: dict, problems: list, notes: list) -> None:
    """
    A photograph for every board, and a code in it that names that board.

    The decode needs opencv, which CI installs and a contributor may not have. Without it
    the check says so and passes: a local run that cannot see the code must not look like
    a clean bill of health.
    """
    try:
        import cv2  # noqa: F401
    except ImportError:
        notes.append(
            "opencv is not installed here, so the codes in the photographs were not "
            "read. CI does read them."
        )
        cv2 = None  # type: ignore[assignment]
    else:
        import cv2  # noqa: F811

    for uid, (path, board) in boards.items():
        photo = ROOT / "photos" / f"{uid}.jpg"
        if board.get("photo") in (None, ""):
            continue
        if not photo.is_file():
            problems.append(
                f"{path.name}: says its photograph is {board['photo']}, and that file is "
                "not here."
            )
            continue
        if photo.stat().st_size > 4 * 1024 * 1024:
            problems.append(
                f"photos/{uid}.jpg is {photo.stat().st_size // 1024} kB. Keep a "
                "photograph under 4 MB; the tile has to be readable, not archival."
            )
        # And big enough to read. Measured on an 18 mm code on a 300 mm board, forty
        # boards each: 1200 px wide decoded 34 of 40, 1600 px 36 of 40, and 2000 px and up
        # 40 of 40. The old rule here said "under 1600 px", which would have thrown away
        # honest submissions — the picture has to be *large* enough for the gate below to
        # do its work.
        try:
            from PIL import Image

            with Image.open(photo) as opened:
                if max(opened.size) < 2000:
                    problems.append(
                        f"photos/{uid}.jpg is {opened.size[0]}x{opened.size[1]}. A board "
                        "code needs about 2000 px on the long side to be readable — "
                        "measured 36 of 40 at 1600 px and 40 of 40 at 2000."
                    )
        except ImportError:
            notes.append("Pillow is not installed here, so the photograph sizes were not checked.")
        except Exception as error:  # pragma: no cover - a file that is not an image
            problems.append(f"photos/{uid}.jpg cannot be read as an image ({error}).")
        if cv2 is None:
            continue
        image = cv2.imread(str(photo))
        if image is None:
            problems.append(f"photos/{uid}.jpg cannot be read as an image.")
            continue
        # `QRCodeDetectorAruco().detectAndDecodeMulti` and not the plain detector: measured
        # on synthetic board photographs, the plain `QRCodeDetector` read 1 of 10 at 8.3
        # pixels per module where this one read 9 of 10 at 5.0. What loses the plain
        # detector is the board's own grid of dark squares — which every board photograph
        # has, by definition. A gate that cannot read an honest tile is worse than no gate.
        found = ""
        try:
            detector = cv2.QRCodeDetectorAruco()
            ok, texts, *_ = detector.detectAndDecodeMulti(image)
            if ok:
                found = next((text for text in texts if text.strip()), "")
        except AttributeError:  # pragma: no cover - very old OpenCV
            found, *_ = cv2.QRCodeDetector().detectAndDecode(image)
        wanted = f"OK1:{uid[3:]}"
        if not found:
            problems.append(
                f"photos/{uid}.jpg has no code in it that this tool can read. A measured "
                "entry stands on the photograph, so the board's own code has to be in "
                "the frame and in focus."
            )
        elif found.strip() != wanted:
            problems.append(
                f"photos/{uid}.jpg carries {found.strip()!r} and the board is {wanted!r}. "
                "The photograph belongs to another board."
            )


def main() -> int:
    problems: list[str] = []
    notes: list[str] = []

    if (ROOT / "presets.json").exists():
        problems.append(
            "presets.json is in the repository. It is built at release time "
            "(tools/compile.py) and tracking it makes a merge conflict out of every "
            "contribution."
        )

    preset_files = sorted((ROOT / "presets").glob("*.json"))
    if not preset_files:
        problems.append("There are no presets in presets/.")
    presets = check_schema("preset", preset_files, problems)

    board_files = sorted((ROOT / "boards").glob("*.json")) if (ROOT / "boards").is_dir() else []
    boards_checked = check_schema("board", board_files, problems)
    boards = {entry.get("uid"): (path, entry) for path, entry in boards_checked}
    for uid in boards:
        if uid and not UID.match(uid):
            problems.append(f"{uid} is not a board name: expected OK1 and eight characters.")

    warnings: list[str] = []
    check_tuples(presets, problems, warnings)
    check_evidence(presets, boards, problems)
    check_photos(boards, problems, notes)

    for note in notes:
        print(f"note: {note}")
    for warning in warnings:
        # A warning is for the person who presses Merge, so it is printed loudly and
        # does not fail the run: CI cannot tell two materials from two names for one.
        print(f"look at this: {warning}")
    if problems:
        print(f"\n{len(problems)} thing(s) to put right:\n")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    measured = sum(1 for _, p in presets if p.get("tier") == "measured")
    print(
        f"{len(presets)} presets ({measured} measured, {len(presets) - measured} starting "
        f"points), {len(boards)} boards. Nothing to put right."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
