# TCaddy — Course mapping: from manual work to a scalable system

## 1. How it works today (Stefano's method)

For each course, by hand on Google Maps:

1. Mark the **white, yellow and red** tees of every hole,
   where the course has them.
2. Build the database of **official distances** for every hole (from the scorecard).
3. Select the **centre of the green** for every hole.
4. Trace the **playing line** from the tee to the centre of the green:
   - par 3: direct line tee → green;
   - par 4: the line passes through one **landing area**;
   - par 5: the line passes through **two landing areas**.

The method is sound and produces quality data worthy of a real caddy. The problem is cost: hours of work per course, for hundreds of courses. That does not scale, and a golfer who cannot find their course does not sign up.

**The thesis of this document: the remedy exists, and it is the same principle as the bag that calibrates itself as you play.** You do not map everything first: you generate an automatic first version, validate it in a few minutes, and the data is refined through use. Human work shifts from "creating" to "checking", and the community of golfers becomes the workforce.

---

## 2. The data model (to formalise straight away)

Each course is a GeoJSON file with this structure. It is the format to use in the TCaddy database, in the mapping editor and in the open repository.

```json
{
  "course": {
    "id": "conero",
    "name": "Conero Golf Club",
    "city": "Sirolo (AN)",
    "country": "IT",
    "holes_count": 18,
    "source": "osm+manual-validation",
    "version": 3,
    "mapped_by": ["stefano"],
    "validated": true
  },
  "holes": [
    {
      "number": 1,
      "par": 4,
      "stroke_index": 7,
      "tees": {
        "white":  { "lat": 43.51210, "lon": 13.59120, "official_distance_m": 385 },
        "yellow": { "lat": 43.51205, "lon": 13.59105, "official_distance_m": 365 },
        "red":    { "lat": 43.51198, "lon": 13.59088, "official_distance_m": 320 }
      },
      "green_center": { "lat": 43.51480, "lon": 13.59410 },
      "playing_line": [[13.59105, 43.51205], [13.59260, 43.51310], [13.59410, 43.51480]],
      "landing_areas": [
        { "lat": 43.51310, "lon": 13.59260, "radius_m": 25 }
      ]
    }
  ]
}
```

Automatic validation rules (to run on every contribution):
- 9 or 18 holes, numbers 1..N with no duplicates;
- par between 3 and 6, stroke index a permutation of 1..N;
- official distances consistent with the length of the playing line (maximum deviation ~8%: the playing line approximates the official measurement, it does not replace it);
- landing areas: 0 for par 3s, 1 for par 4s, 2 for par 5s, positioned along the playing line;
- coordinates within a reasonable radius of the centre of the course.

---

## 3. Remedy 1 — Import what already exists: OpenStreetMap

OpenStreetMap already contains, for many courses around the world, golf geometries traced by volunteers: `golf=tee`, `golf=green`, `golf=fairway`, `golf=hole` (with the hole's par, ref and handicap), `golf=bunker`, `golf=water_hazard`. Through the Overpass API, they can be downloaded in bulk for an area.

What you get for free:
- tee and green positions (the centre of the green is calculated as the centroid of the polygon);
- fairway polygons, from which to derive the playing line (see §4);
- often par and stroke index per hole.

What remains to do: link tee/green/fairway to the right hole (`golf=hole` helps), add the official distances from the scorecard, validate visually. From hours to tens of minutes.

**Coverage verified on 9 December 2026** (Overpass query on four known courses, 3 km radius):

| Course | Golf elements in OSM | What is missing |
|---|---|---|
| Marco Simone (Ryder Cup 2023) | 327: 102 tees, 29 greens, 21 fairways, 27 holes with number and par, 77 bunkers | stroke index, official distances, playing line |
| Argentario | 98: paths and bunkers | tees, greens, holes |
| Poggio dei Medici | 2 | almost everything |
| Conero | 1: only the course perimeter | everything else |

Honest conclusion: in Italy, OSM coverage is **very uneven** — excellent on famous courses, absent on many others, Conero included. OSM import is therefore a valuable accelerator for the best-known courses (which coincide with the "first the 30-50 most-played courses" strategy, §7), but it does not solve the problem on its own: for the other courses, the editor and on-course mapping are needed (§5, §6). One opportunity remains: the data collected for TCaddy can be given back to OSM, so every course mapped once serves everyone and attracts other mappers.

Note on licences: OSM data is open (ODbL) and reusable with attribution. Coordinates traced by hand on Google Maps, by contrast, derive from Google material: for a database intended to be opened on GitHub, it is cleaner to rely on OSM, on free satellite imagery (e.g. Esri World Imagery) or on GPS points collected on the course. To keep in mind before publishing the repository.

---

## 4. Remedy 2 — Generate playing lines and landing areas automatically

The "caddy" part of Stefano's work can be automated almost entirely:

- **Par 3:** direct line from the tee (yellow as reference) to the centre of the green. 100% automatic.
- **Par 4 and 5 with OSM fairway:** the playing line is the **centre line of the fairway** (skeleton of the polygon, simplified), joined between tee and green. Landing areas are positioned on the line at standard distances from the tee: first landing area at about 210-230 m (the arrival zone of an average drive), second on par 5s at about 190-210 m beyond the first or 100-120 m from the green, depending on the length of the hole.
- **Par 4 and 5 without OSM fairway:** tee → green line with an intermediate point proposed based on the shape of the course from satellite; the human moves the point onto the dogleg with one click. One click per hole, not a full tracing.

The human validator sees the proposal already drawn on the satellite map and does three things: moves misplaced points, confirms the official distances, approves. Goal: **15-30 minutes per course** instead of hours.

Official distances are collected from club scorecards (PDFs on club websites, Italian Golf Federation (FIG) data on course rating and lengths). Semi-automatic extraction from a scorecard PDF/photo with human confirmation is a later addition; at the start, 18 transcribed numbers are enough, which a local contributor does in 3 minutes.

---

## 5. Remedy 3 — The mapping editor: the prerequisite for crowdsourcing

On GitHub, on its own, a repository of GeoJSON files is not enough: almost no golfer knows what a GeoJSON is. What is needed is a **simple web editor** that does the dirty work:

1. Search for the course (name or map) → the satellite view centred on the course opens.
2. If OSM has data, tees/greens/fairways are already preloaded and the playing line is already proposed.
3. The contributor, hole by hole: drags the tees (white/yellow/red, where the course has them) into the right place, confirms the centre of the green, fixes the landing area, enters par, stroke index and official distances from the scorecard.
4. "Submit" button: the editor generates the GeoJSON file and opens the pull request on the repository (or sends it to a TCaddy review queue, for those without a GitHub account).
5. Immediate automatic validation (§2) + light human review for each author's first contributions.

Time for a golfer who knows their course: about 20 minutes, once only. It is the same model that built OpenStreetMap: a simple tool, a small task, an immediate benefit (their course enters TCaddy).

**Incentives that work:**
- the mapped course carries the contributor's name ("Mapped by Marco R., club member");
- free PRO account for whoever maps and validates a course;
- mapper leaderboard and badges in the bot ("You are the first to map this course");
- the clubs themselves: a course present and accurate in TCaddy is a service to members; club offices and pros are the natural validators.

**Who would really contribute?** Not "the open-source world" in the abstract: club members (they know every hole), pros (the Maestro Method PDF report is their channel), and tech golfers who already map on OSM. The request should be made to them, with the editor ready and one course at a time ("Is your course missing? 20 minutes and you're in").

---

## 6. Remedy 4 — The course refines itself as you play (the bag principle, applied to courses)

Just as club distances are calibrated from GPS shots, so course data is refined through use:

- **Real landing areas:** the arrival points of players' drives accumulate into point clouds. The "true" landing area of a hole is where balls really arrive: the bot can propose moving the theoretical landing area onto the centre of the real cloud.
- **On-course mapping from the bot:** on an unmapped course, the first player can mark tees and greens with a GPS tap while playing ("I'm on the 1st tee" / "I'm at the centre of the green"). Three players marking the same points confirm them by consensus. The course is born from use, without an editor.
- **Corrections proposed by players:** "The yellow tee on the 7th has moved" → report with GPS position → review in one tap.

Result: data quality grows with users instead of requiring work proportional to the number of courses. It is the structural advantage that competitors' static databases do not have.

---

## 7. Coverage strategy: there is no need to map everything

In Italy, Italian Golf Federation (FIG)-affiliated courses number a few hundred, but golfers are concentrated: the first 30-50 courses by members and attendance cover the great majority of rounds played. Order of work:

1. **The courses already mapped by Stefano** (done, they are the base and the quality model).
2. **Nearby and "friendly" courses:** clubs where Stefano has relationships (competitions already played are the social proof for asking for the official scorecard and a local validator).
3. **Italy's most-played courses** via the OSM pipeline + validation.
4. **The rest via editor + community**, at players' request ("Is your course missing? Map it in 20 minutes").

Every course added is also an acquisition channel: that club's members become potential users, and the club becomes a partner.

---

## 8. Recommended build order

1. **Formalise the data model** (§2) and convert the courses already mapped into GeoJSON format. Straight away, low cost.
2. **OSM import script** (Overpass): for a given course, downloads tee/green/fairway/hole and generates the draft GeoJSON with proposed playing line and landing areas (§4).
3. **Minimal web editor**: satellite map, drag points, fields for par/SI/distances, export GeoJSON. It is the piece that unlocks everything else.
4. **GitHub repository `tcaddy-courses`** with schema, automatic validator, contributor guide and an open licence on the data (only data derived from open sources or GPS, §3).
5. **Mapping from the bot and refinement from shots** (§6), once users are playing on courses already present.

Success criterion: a new course enters TCaddy in under 30 minutes of total human work, and improves by itself with every round played.

---

*Document prepared on 9 December 2026. OpenStreetMap coverage verified the same day on Conero, Marco Simone, Argentario and Poggio dei Medici (see §3): rich on famous courses, absent on many others. The mapping editor (§5) is therefore the central piece of the strategy, with OSM import as an accelerator where the data exists.*
