# Contributing to course mapping

Thank you for wanting to map a course.
These rules protect you, the project and the clubs:
read them before your first submission.

## The rules in brief

0. **Compatible countries.**
   Courses are accepted only in countries
   compatible with the Rules of Golf
   TCaddy is built on
   (R&A/USGA Rules and the WHS handicap system).
   Courses in countries with incompatible rules
   or handicap systems are not published
   until TCaddy supports them.
1. **Declare your source.**
   Every submitted course states
   where the data comes from:
   GPS you collected yourself on the course,
   OpenStreetMap, the club's official scorecard,
   or numbers transcribed from a public scorecard.
   Without a declared source,
   the contribution is not published.
2. **Only data you have the right to contribute.**
   Do not upload extracts
   from commercial databases
   (Garmin, Golfshot, 18Birdies and similar),
   or content copied from Google Maps
   or other services with restrictive terms.
   Coordinates traced on free satellite imagery,
   or collected with your own GPS, are welcome.
3. **Facts only, no protected material.**
   White, yellow and red tee distances,
   where the course has them,
   numbers, coordinates, par and stroke index: yes.
   Photos, plans, logos,
   scorecard graphics or text: no.
4. **Licence.**
   By contributing, you grant the facts
   you collected yourself under a CC0 licence.
   OpenStreetMap derivatives remain under ODbL,
   with attribution.
   TCaddy may modify, correct
   or remove contributions.
5. **Review before publication.**
   A new mapper's contributions remain a draft
   until they are validated
   (by a reviewer, a second independent player,
   or the club).
   Distances are marked "official" only
   with a club/federation source,
   or two consistent independent confirmations.
6. **Privacy.**
   Do not include other people's personal data.
   Your mapper name is a pseudonym,
   unless you explicitly choose otherwise.

## How to submit a course

1. Open the editor (`index.html`),
   map the course,
   and use "Export course JSON".
2. Validate the file:
   `python3 tools/validate_course.py <file>.json`
   — zero errors required.
3. Open a pull request adding the file
   in `courses/`, stating in the message
   the source of the data
   and how you verified the positions.

## Why numbers only

A distance, a par, a stroke index are facts.
Nobody owns the fact
that a hole is 365 metres long.
European database law (Directive 96/9/EC)
protects the investment in collecting
existing data, not the creation of the data
(Court of Justice, C-203/02,
British Horseracing Board v William Hill).
That is why this project collects numbers
from declared sources, one course at a time,
and never extracts in bulk
from commercial or federation databases.
The playing line and the landing areas
are built here, not copied.

## Clubs and rights holders

Are you a club, and do you want to correct,
claim or have your course data removed?
Open an issue with the subject
"Club: <course name>",
or write to info@tcaddy.com.
Well-founded reports are handled
with prompt removal or correction.

## Violations

Contributions that break these rules are removed.
Repeated violations lead to suspension
from the project.
