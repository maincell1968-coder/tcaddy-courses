#!/usr/bin/env python3
"""TCaddy — Validatore del modello dati campo (§2 di mappatura-campi-scalabile.md).

Distingue ERRORI (dati incoerenti, contributo da correggere) da AVVISI
(dati incompleti ma attesi in una bozza: distanze ufficiali o stroke index
ancora da inserire da scorecard). Esce con codice 1 solo se ci sono errori.

Uso:  python3 validate_course.py <campo.json> [--strict]
Con --strict anche gli avvisi fanno fallire la validazione (per i campi
pronti alla pubblicazione).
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
    """Lunghezza del percorso tee -> (proiezione sulla linea) -> green.

    La playing line è ancorata al tee giallo; per gli altri tee la distanza
    attesa si calcola dal loro punto di innesto sulla linea, non dalla
    lunghezza totale della linea.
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
            # percorso: tee->proiezione + resto della linea dalla proiezione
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
            f"campo: {n} buche (attese 9 o 18)"
        )

    numbers = [h.get("number") for h in holes]
    if len(set(numbers)) != len(numbers):
        errors.append("campo: numeri di buca duplicati")
    if sorted(numbers) != list(range(1, n + 1)):
        (warnings if course.get("draft") else errors).append(
            f"campo: numeri buca {sorted(numbers)} non sono 1..{n}"
        )

    sis = [h.get("stroke_index") for h in holes]
    if all(s is not None for s in sis):
        if sorted(sis) != list(range(1, n + 1)):
            errors.append(f"campo: stroke index {sorted(sis)} non è una permutazione di 1..{n}")
    elif any(s is not None for s in sis):
        warnings.append("campo: stroke index presente solo su alcune buche")
    else:
        warnings.append("campo: stroke index assente (da inserire da scorecard)")

    # Centro campo per il controllo di plausibilità delle coordinate.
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
            errors.append(f"buca {num}: par {par} fuori intervallo 3..6")
            par = par or 4

        expected_landings = 0 if par <= 3 else (1 if par == 4 else 2)
        got = len(h.get("landing_areas") or [])
        if got != expected_landings:
            warnings.append(
                f"buca {num}: {got} landing area per un par {par} (attese {expected_landings}; scelta manuale ammessa)"
            )

        line = h.get("playing_line") or []
        if len(line) < 2:
            errors.append(f"buca {num}: playing line con meno di 2 punti")
            continue
        length = line_length_m(line)

        tees = h.get("tees") or {}
        for color in ("white", "yellow", "red"):
            if color not in tees:
                warnings.append(f"buca {num}: tee {color} assente")
        for color, t in tees.items():
            dist = t.get("official_distance_m")
            if dist is None:
                warnings.append(f"buca {num}: distanza ufficiale tee {color} da inserire")
            else:
                expected = path_length_from_tee(line, t)
                dev = abs(dist - expected) / expected if expected else 0
                if dev > 0.08:
                    warnings.append(
                        f"buca {num}: distanza ufficiale {color} {dist} m vs percorso dal tee "
                        f"{expected:.0f} m (scarto {dev:.0%}, oltre l'8%: controllare geometria)"
                    )

        gc = h.get("green_center") or {}
        if gc:
            d_end = haversine_m(gc["lat"], gc["lon"], line[-1][1], line[-1][0])
            if d_end > 60:
                warnings.append(
                    f"buca {num}: centro green a {d_end:.0f} m dalla fine della playing line"
                )
            if center and haversine_m(gc["lat"], gc["lon"], center[0], center[1]) > 5000:
                errors.append(f"buca {num}: coordinate green implausibili (>5 km dal centro campo)")

        for la in h.get("landing_areas") or []:
            # La landing deve stare vicino alla linea: controllo sul punto più prossimo.
            d_min = min(
                haversine_m(la["lat"], la["lon"], p[1], p[0]) for p in line
            )
            if d_min > 120:
                warnings.append(
                    f"buca {num}: landing area a {d_min:.0f} m dalla playing line"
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
    print(f"Validazione {name}: {len(errors)} errori, {len(warnings)} avvisi")
    for e in errors:
        print(f"  ERRORE  {e}")
    for w in warnings:
        print(f"  avviso  {w}")
    if errors or (strict and warnings):
        print("Esito: NON VALIDO" + (" (modalità strict)" if strict and not errors else ""))
        return 1
    print("Esito: valido" + (" come bozza (avvisi da completare)" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
