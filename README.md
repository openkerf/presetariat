# Presetariat

Shared laser settings for [OpenKerf](https://github.com/openkerf/openkerf). One entry says
what it takes to cut or engrave **one material, in one thickness, with one operation, on
one kind of machine**.

It is a **curated set, not a collection**. The catalogue holds at most one measured entry
and one starting point per material and machine shape, so that a person who has just set
up a laser is handed *an* answer rather than forty. Anybody may offer an entry; a
maintainer decides whether the set is better with it than without it.

## What OpenKerf does with it

You define your machine, and OpenKerf notices you have no settings for it yet. It offers
to fetch the ones that match your kind of laser and its wattage. Every import is
labelled, and can be taken back in one press — so trying the catalogue is never a
one-way door.

Nothing in the app depends on this repository being reachable: the app ships the same
starting points inside it. The catalogue is what makes them better over time.

## What is in here

```
presets/<id>.json      one entry per file, the file name is the id
boards/<uid>.json      one test board per file: what was burned, and how
photos/<uid>.jpg       the photograph of that board, about 2000 px, ≤ 4 MB
schema/                what may be in each of those, as JSON Schema
tools/validate.py      every check CI runs; run it before you offer anything
tools/compile.py       builds presets.json at release time
```

`presets.json` is **not** in the repository. It is built from the entries and attached to
a release, and the app reads
`https://github.com/openkerf/presetariat/releases/latest/download/presets.json`. Two
gates, not one: somebody merged the entry, and somebody decided the set was worth
shipping. It also keeps the generated file out of everybody's merge conflicts.

## Two tiers, and the difference matters

| `tier` | What it means |
|---|---|
| `measured` | Burned on a real machine, read off a test board that is in `boards/`, with a photograph of that board in `photos/`. |
| `starting_point` | A considered guess, or a manufacturer's figure. Good enough to begin, not good enough to trust. |

Both are welcome. The app shows the tier on every row and never hides one behind the
other — a starting point that says so is a real answer to "my machine has no settings";
a starting point pretending to be a measurement is how somebody loses a sheet of walnut.

The 54 entries that are in here now are all starting points, 27 for a 50 W and 27 for an
80 W CO₂ glass tube. They come out of tables that makers of lasers and their users have
published; the note of each entry says which, with their numbers, and says so when there was no table
for that wattage. None of them has been burned for this catalogue.

## Offering an entry

1. In OpenKerf: open the material library, find the setting, and choose **Offer to the
   Presetariat**. It writes a folder with the entry, the board and the photograph, and
   opens a pre-filled issue.
2. Drag the files from that folder into the issue. GitHub hosts them; a maintainer moves
   them into `presets/`, `boards/` and `photos/`.
3. Or do it by hand: copy an entry from `presets/`, change what needs changing, and open a
   pull request. Run `python tools/validate.py` first — it prints exactly what CI prints.

What a maintainer weighs is in [CURATION.md](CURATION.md). It is short on purpose.

**A setting that came out of this catalogue cannot come back in as evidence.** An entry
you adjusted from another one says `derived_from`, stays a starting point, and CI refuses
it as measured. Without that rule the same guess multiplies across every wattage anybody
owns, and the set stops meaning anything.

## Licence and attribution

Everything here is under [CC BY 4.0](LICENSE). Use it, ship it, sell what you make with
it — and say where it came from. Every entry carries the handle of whoever offered it in
its `by` field, and the compiled catalogue carries the licence beside the data, so an app
that passes it on can credit it without going looking.

By offering an entry you license it under the same terms.

## A word about safety

These are numbers that drive a laser. A wrong figure is not a typing mistake: it is burnt
material, a ruined lens, or a fire. The tiers, the boards, the photographs and the review
all exist for that one reason. Burn a test grid on a scrap before you trust any of this
on something you care about.
