#!/usr/bin/env python3
"""TCaddy — Validator for the course data model (§2 of mappatura-campi-scalabile.md).

Distinguishes ERRORS (inconsistent data, contribution to be fixed) from
WARNINGS (incomplete data expected in a draft: official distances or stroke
index still to be entered from the scorecard). Exits with code 1 only if
there are errors.

Usage:  python3 validate_course.py <course.json> [--strict]
With --strict, warnings also fail validation (for courses ready to publish).
"""

import json
import math
import sys


def haversine_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def line_length_m(line):
    return sum(
        haversine_m(line[i][1], line[i][0], line[i + 1][1], line[i + 1][0])
        for i in range(len(line) - 1)
    )


def path_length_from_tee(line, tee):
    """Path length tee -> (projection onto the line) -> green.

    The playing line is anchored at the yellow tee; for the other tees the
    expected distance is computed from their join point on the line, not
    from the total line length.
    """
    total = line_length_m(line)
    acc = 0.0
    best = None
    for i in range(len(line) - 1):
        seg = haversine_m(line[i][1], line[i][0], line[i + 1][1], line[i + 1][0])
        if total and acc / total > 0.3:
            break
        acc += seg
        ax, ay = line[i][0], line[i][1]
        bx, by = line[i + 1][0], line[i + 1][1]
        kx = 111320.0 * math.cos(math.radians(ay))
        ky = 111320.0
        bxm, bym = (bx - ax) * kx, (by - ay) * ky
        pxm, pym = (tee["lon"] - ax) * kx, (tee["lat"] - ay) * ky
        seg2 = bxm * bxm + bym * bym
        t = 0.0 if seg2 == 0 else max(0.0, min(1.0, (pxm * bxm + pym * bym) / seg2))
        qx, qy = ax + t * (bx - ax), ay + t * (by - ay)
        d = haversine_m(tee["lat"], tee["lon"], qy, qx)
        if best is None or d < best[0]:
            # path: tee->projection + rest of the line from the projection
            rest = haversine_m(qy, qx, by, bx) + line_length_m(line[i + 1:])
            best = (d, d + rest)
    return best[1] if best else line_length_m(line)


def validate(data):
    errors, warnings = [], []
    course = data.get("course", {})
    holes = data.get("holes", [])
    n = len(holes)

    if n not in (9, 18):
        (warnings if course.get("draft") else errors).append(
            f"course: {n} holes (expected 9 or 18)"
        )

    numbers = [h.get("number") for h in holes]
    if len(set(numbers)) != len(numbers):
        errors.append("course: duplicate hole numbers")
    if sorted(numbers) != list(range(1, n + 1)):
        (warnings if course.get("draft") else errors).append(
            f"course: hole numbers {sorted(numbers)} are not 1..{n}"
        )

    sis = [h.get("stroke_index") for h in holes]
    if all(s is not None for s in sis):
        if sorted(sis) != list(range(1, n + 1)):
            errors.append(f"course: stroke index {sorted(sis)} is not a permutation of 1..{n}")
    elif any(s is not None for s in sis):
        warnings.append("course: stroke index present on only some holes")
    else:
        warnings.append("course: stroke index missing (to be entered from the scorecard)")

    # Course center for the coordinate plausibility check.
    pts = []
    for h in holes:
        for t in (h.get("tees") or {}).values():
            pts.append((t["lat"], t["lon"]))
        gc = h.get("green_center") or {}
        if gc:
            pts.append((gc["lat"], gc["lon"]))
    center = None
    if pts:
        center = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

    for h in holes:
        num = h.get("number", "?")
        par = h.get("par")
        if par is None or not (3 <= par <= 6):
            errors.append(f"hole {num}: par {par} outside range 3..6")
            par = par or 4

        expected_landings = 0 if par <= 3 else (1 if par == 4 else 2)
        got = len(h.get("landing_areas") or [])
        if got != expected_landings:
            warnings.append(
                f"hole {num}: {got} landing areas for a par {par} (expected {expected_landings}; manual choice allowed)"
            )

        line = h.get("playing_line") or []
        if len(line) < 2:
            errors.append(f"hole {num}: playing line with fewer than 2 points")
            continue
        length = line_length_m(line)

        tees = h.get("tees") or {}
        for color in ("white", "yellow", "red"):
            if color not in tees:
                warnings.append(f"hole {num}: tee {color} missing")
        for color, t in tees.items():
            dist = t.get("official_distance_m")
            if dist is None:
                warnings.append(f"hole {num}: official distance for tee {color} to be entered")
            else:
                expected = path_length_from_tee(line, t)
                dev = abs(dist - expected) / expected if expected else 0
                if dev > 0.08:
                    warnings.append(
                        f"hole {num}: official distance {color} {dist} m vs path from tee "
                        f"{expected:.0f} m (deviation {dev:.0%}, over 8%: check geometry)"
                    )

        gc = h.get("green_center") or {}
        if gc:
            d_end = haversine_m(gc["lat"], gc["lon"], line[-1][1], line[-1][0])
            if d_end > 60:
                warnings.append(
                    f"hole {num}: green center {d_end:.0f} m from the end of the playing line"
                )
            if center and haversine_m(gc["lat"], gc["lon"], center[0], center[1]) > 5000:
                errors.append(f"hole {num}: implausible green coordinates (>5 km from course center)")

        for la in h.get("landing_areas") or []:
            # The landing must be near the line: check against the nearest point.
            d_min = min(
                haversine_m(la["lat"], la["lon"], p[1], p[0]) for p in line
            )
            if d_min > 120:
                warnings.append(
                    f"hole {num}: landing area {d_min:.0f} m from the playing line"
                )

    return errors, warnings


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    strict = "--strict" in sys.argv
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    errors, warnings = validate(data)
    name = data.get("course", {}).get("name", sys.argv[1])
    print(f"Validation {name}: {len(errors)} errors, {len(warnings)} warnings")
    for e in errors:
        print(f"  ERROR  {e}")
    for w in warnings:
        print(f"  warning  {w}")
    if errors or (strict and warnings):
        print("Result: INVALID" + (" (strict mode)" if strict and not errors else ""))
        return 1
    print("Result: valid" + (" as a draft (warnings to be completed)" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
