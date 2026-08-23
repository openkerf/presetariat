# Curating this set

One person with a laser and a GitHub account has to be able to do this in ten minutes a
week, or it will not be done at all. So the checks a machine can make are in
`tools/validate.py`, and what is left here is only what needs a person.

## What CI already decided before you look

- The entry fits the schema, and its file name is its id.
- No duplicate: no second entry for the same material, thickness, operation, laser kind
  and wattage band at the same tier.
- Nothing measured is derived from something that was already in here.
- A measured entry has a board, a photograph of about 2000 px, and a **code in that
  photograph that names the board**. Measured: a 1600 px picture of an 18 mm code decodes
  36 times out of 40 and a 2000 px one 40 out of 40, so the size is a rule and not a
  preference.
- The compiled catalogue is not in the pull request.

If CI is red, the answer is "put that right first". You are not the linter.

## What a person has to weigh — four questions

**1. Is it plausible for that machine?**
A 3 mm birch cut at 60 mm/s on a 40 W tube is not plausible. You do not need a table for
this; you need the smell test of somebody who has cut plywood. If it is far outside what
you would expect, ask in the pull request rather than merging or closing.

**2. Does the tier match the evidence?**
`measured` means there is a tile. Look at the photograph: is that a test board, is it in
focus, does the cell the entry claims look like the cell it says? A measured entry whose
photograph shows nothing readable is a starting point with a story.

**3. Does the set get better, or only bigger?**
This is the whole job. A second entry for a material and machine already covered has to
be *better* than the one there — measured against a guess, a newer tube, a note that says
what to watch for. If it is merely different, keep the one that is there and say why.
CI's "look at this" warning is exactly this question in the cases it can spot: two names
for one material, or two materials that share a family. Cast and extruded acrylic are two
materials. "Berkentriplex" and "berken multiplex" are one.

**4. Would this hurt somebody?**
Anything about metals, anything that asks for air assist to be off, anything with a
material that gives off chlorine (PVC, vinyl, artificial leather) — those do not go in at
all, whatever the numbers say. There is no entry good enough to be worth a lung.

## Merging

- Ask CI to be green, ask yourself the four questions, and merge with a one-line reason.
  The reason is for the next maintainer, who may be you in a year.
- Fill in `catalogued_at` and `by` if the contributor did not.
- Add yourself to `verified_by` **only** when you burned it on your own machine and got
  the same result. That field is the one claim a single maintainer can actually make.

## Releasing

The app reads the release asset, not the branch. So merging changes nothing for anybody
until you tag:

```
git tag v3 && git push origin v3
```

The release workflow builds `presets.json` and attaches it. Tag when the set is better
than the last one — not on a schedule, and not for every entry.

## Turning something down

Say why in one sentence, and prefer "not yet" to "no": *"This is the fourth 3 mm birch
starting point; the one in there has been burned. If yours is measured, offer the board
and I will swap them."* A pull request closed with a reason is somebody who comes back.

## What this set is not

- Not a database of every material anybody has cut. That is a forum thread, and this is a
  set you can hand to a stranger.
- Not a substitute for a test grid. Every entry says so in its own note, and OpenKerf says
  it again when it imports one.
- Not a place for machine profiles, jobs, or anything with a person's name or address in
  it. Settings and boards, nothing else.
