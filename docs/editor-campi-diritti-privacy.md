# TCaddy course editor — Rights, privacy and liability

Goal: let golfers contribute to course mapping **without exposing Stefano to disputes** from clubs, federations or database owners, and without violating anyone's privacy. This document is an operational guide for designing the safeguards; before the public launch of crowdsourcing, it should be reviewed by a lawyer.

## 1. What the real risks are

### Facts are not protected works, but databases are
Coordinates of tees and greens, par, stroke index and hole lengths are **facts**: in themselves, they are not protected by copyright. In Europe, however, there is the **sui generis database right** (Directive 96/9/EC, implemented in Italy by Law 633/1941): anyone who has made a substantial investment in creating a database may prohibit the extraction of substantial parts of it. The concrete risk: copying data wholesale from a commercial database (Garmin, Golfshot, 18Birdies) or from federation/club collections without permission.

### Source terms matter
- **Google Maps:** content is subject to Google's terms; building a derived database by tracing on Google Maps and then opening it up or using it commercially is exposed to disputes. For open data, use free sources: OpenStreetMap, free satellite imagery, GPS points collected on the course.
- **OpenStreetMap (ODbL):** free reuse with an attribution obligation; if a derived database is created and distributed, it must be offered under the same licence. "Products" (the app that shows distances) are allowed with attribution.
- **Club scorecards:** transcribing the numbers (distances, par, stroke index) is transcribing facts, a low risk; reproducing scorecard graphics, logos or text is another matter. In this first phase: numbers only, no logos or photos.

### Privacy concerns people, not courses
The coordinates of a course are not personal data. The following are:
- **players' GPS tracks** (shot positions and times): personal data, requiring consent, minimisation and limited retention; aggregate statistics (e.g. real landing areas) must be anonymised;
- **contributors' identity:** name published only with consent; pseudonym by default.

### Liability of whoever hosts contributions
In the EU (Digital Services Act and the Italian regime), whoever hosts third-party content is not automatically liable for what users upload, **if** they have no actual knowledge of it and, once notified, remove it promptly. The practical safeguards are therefore procedural: clear terms, review, a reporting channel, rapid removal, and a record of who uploaded what.

## 2. Safeguards to build into the editor (before opening to the public)

### A. Contribution terms (to be accepted on first submission)
Essential clauses, in plain language:
1. "I contribute only data I collected myself (GPS on the course), OpenStreetMap data, or numbers transcribed from public scorecards. I do not upload extracts from commercial databases or content copied from Google Maps or other services."
2. "I declare the source of every course I submit."
3. "I grant TCaddy a free, perpetual licence over the facts contributed, with the right to publish them under an open licence (CC0 for facts collected first-hand; ODbL for OSM derivatives)."
4. "TCaddy may modify, correct or remove my contributions; I remain responsible for what I declare."

### B. Mandatory source declaration
Every submission requires the source, per hole or per course: *personal GPS / OpenStreetMap / official club scorecard / public scorecard*. Without a source, the submission does not go through. The source stays recorded and visible on the course page.

### C. Review before publication
- Contributions from a new mapper remain an **unpublished draft** until validated: by a TCaddy reviewer, by a second independent player, or by the club.
- **Official distances** are published as "official" only with a club/Italian Golf Federation (FIG) source or two consistent independent confirmations; otherwise they are shown as "measured", with the source indicated.
- The automatic validation already present in the editor (geometry/distance consistency) as a first filter.

### D. Channel for clubs and rights holders
- Public page "Are you a club?": claim your course, correct the data, request removal or rectification, get the "data validated by the club" badge.
- Reporting procedure (notice-and-takedown): dedicated contact, removal or obscuring within a few working days of a well-founded report, a register of reports.
- Policy for repeat-offender contributors: suspension after repeated violations.

### E. Traceability and versioning
Every change records author, date, source and previous values; every course can be restored to a previous version. If a piece of data is disputed, exactly where it came from is known, and only that piece can be removed.

### F. Privacy of players and contributors
- GPS shot tracks: explicit consent in the bot, limited retention, anonymous aggregate use to improve courses (real landing areas) only with aggregated data from multiple players.
- Mappers' names: pseudonym by default; real name only by explicit choice.
- Update TCaddy's privacy notice and terms with the sections on contributions and location data before opening.

### G. Simple prohibitions for the first phase
No user-uploaded photos, no club logos, no bulk imports from commercial services. Course names are used descriptively ("Conero Golf Club") without graphic trademarks.

## 3. Source hierarchy (from the cleanest)

1. **GPS collected on the course** by the contributor: an unassailable source.
2. **OpenStreetMap:** free, with attribution and ODbL obligations on derivatives.
3. **Official scorecard provided by the club** (or club confirmation): ideal for official distances, turns risk into partnership.
4. **Numbers transcribed from public scorecards:** facts, low risk, with declared source.
5. **To avoid:** tracing on Google Maps intended for an open database; extractions from commercial databases; bulk Italian Golf Federation (FIG) data without an agreement.

## 4. Recommended order of work

1. Editor in private use (Stefano and a few trusted people): no public risk, the tool is refined.
2. Contribution terms + source declaration + pre-publication review implemented in the editor.
3. Legal review of the terms and the privacy notice (one-off, before opening).
4. Gradual opening: first "friendly" clubs as official validators, then the community.
5. Open course repository only with data from free sources (GPS/OSM), separate from TCaddy's internal data.

With these safeguards, the residual risk is the ordinary one of any platform with user contributions: manageable with prompt removal and a complete record, without Stefano being "caught in the middle" for data uploaded by others in violation of the declared rules.
