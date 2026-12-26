# TCaddy Courses — golf course editor and data

Tools and data to map golf courses
in the TCaddy format:
white, yellow and red tee distances,
where the course has them,
green centre,
playing line with landing areas,
official distances.

## The editor

Open `index.html` in your browser.
No installation needed.
Satellite map, draggable points,
automatic playing line, live checks,
JSON export/import.

- **Load a course by name:** type the course name,
  press "Load course" and choose the right result.
  Holes, white/yellow/red tees, green centres, par
  and landing areas load from OpenStreetMap as a draft.
  Verify hole by hole, drag any point that is off,
  move the landing where the hole is really played,
  then "Confirm hole and next".
  Distances start as estimates from the line:
  check them against the scorecard.
  Where OpenStreetMap has no numbered holes,
  use "New empty course" and "Add hole (2 clicks)".
- **Landing areas:** proposed automatically
  from the par (par 4: 1, par 5: 2).
  Add or remove them by hand
  with "+ Landing" (click on the map),
  "− Last landing",
  and Shift+click on a landing area.
  Their number may differ from the par:
  the editor warns, but does not block.
- **OSM reference:** the "OSM golf reference" button
  loads OpenStreetMap tees, greens and fairways
  within 3 km, as a visual guide.
- **Official distances:** enter them
  from the scorecard.
  If they differ from the playing line
  by more than 8%, the editor warns.

With GitHub Pages enabled on this repository,
the editor is also available online
at the Pages site address.

## Tools

- `tools/osm_import.py` — downloads holes,
  tees and greens for a course
  from OpenStreetMap (Overpass)
  and generates a draft in the TCaddy data model
  (playing line from the `golf=hole` way,
  green centre from the polygon,
  tees assigned by length,
  automatic landing areas).
- `tools/validate_course.py` — validates a course file:
  structural errors kept separate from warnings,
  distance differences per tee.
  Usage: `python3 tools/validate_course.py courses/<course>.json`

## Data model

One JSON file per course in `courses/`:
a `course` object
(id, name, city, source, version)
and `holes` with number, par, stroke index,
tees (coordinates and official distance),
green centre, `playing_line`
and `landing_areas` (coordinates and radius).
Full schema and validation rules
are in `docs/mappatura-campi-scalabile.md`.

## Sources and licences

- Code (editor and tools): MIT licence, see `LICENSE`.
- Geometries derived from OpenStreetMap:
  © OpenStreetMap contributors, ODbL licence.
  Each course file declares its own source
  in the `source` field.
- Facts collected by contributors themselves
  (GPS on the course, numbers from a scorecard):
  contributed under a CC0 licence,
  under the rules in `CONTRIBUTING.md`.

## Contributing

Courses are accepted only in countries
compatible with the Rules of Golf
TCaddy is built on
(R&A/USGA Rules and the WHS handicap system).
Read `CONTRIBUTING.md`:
mandatory source declaration,
no commercial database extracts,
review before publication.
Rights and privacy safeguards are in
`docs/editor-campi-diritti-privacy.md`.
