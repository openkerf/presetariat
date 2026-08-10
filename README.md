# Presetariat

Gedeelde laserinstellingen voor [OpenKerf](https://github.com/openkerf/openkerf).
Eén preset beschrijft wat er nodig is om één materiaal, in één dikte, met één
bewerking te lasersnijden of te graveren op een bepaald soort machine.

## Wat er in zit

`presets/` — één JSON-bestand per preset, met de bestandsnaam gelijk aan het
`id`. `schema/preset.schema.json` beschrijft precies wat er in mag.
`presets.json` is de gecompileerde catalogus die de app ophaalt; die staat in de
repo en hangt ook aan elke release. CI controleert dat hij bij de presets past.

## Waarom het zo streng is

Een preset met een verkeerde vermogenswaarde is geen typefout maar verbrand
materiaal, en in het slechtste geval een brand. Daarom valideert CI elke
inzending tegen het schema, en draagt elke preset zijn herkomst mee:

| `source.kind` | Betekenis |
|---|---|
| `testraster` | Gemeten met een testraster op een echte machine |
| `handmatig` | Iemands werkende instelling, maar niet systematisch gemeten |
| `fabrikant` | Uit een tabel van de leverancier van het materiaal |

`verified: true` betekent dat een **tweede** persoon het op een eigen machine
heeft nagebrand. De app toont dat onderscheid, zodat je zelf kunt wegen hoe veel
vertrouwen een waarde verdient.

De eerste vulling (`scripts/prefill.py`) staat bewust als `handmatig` en
`verified: false`: het zijn startpunten om een testraster omheen te leggen, geen
gemeten resultaten.

## Een preset bijdragen

1. Brand een testraster in OpenKerf en laat er een preset uit halen
2. Gebruik "Deel deze preset" in de materiaalbibliotheek — dat opent een
   voorstel met de JSON er al in
3. Of met de hand: voeg `presets/<id>.json` toe en open een pull request

Machines verschillen: een 80 W-buis van twee jaar oud is geen 80 W-buis van
gisteren. Een preset is een startpunt, altijd.

## Lokaal controleren

```bash
pip install jsonschema
python scripts/validate.py   # schema, unieke id's, bestandsnamen
python scripts/compile.py    # bouwt presets.json
```

## Nog te doen

De workflows staan in `.ci-pending/` in plaats van `.github/workflows/`: het
token waarmee de repo is aangemaakt had geen `workflow`-scope. Na
`gh auth refresh -s workflow` kunnen ze op hun plek.
