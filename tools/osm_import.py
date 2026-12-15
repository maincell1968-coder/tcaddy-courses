#!/usr/bin/env python3
"""TCaddy — Import OpenStreetMap di un campo da golf.

Scarica da Overpass gli elementi golf (hole/tee/green) intorno a un punto e
genera la bozza del campo nel modello dati TCaddy (vedi
../mappatura-campi-scalabile.md §2):

- playing line = geometria della way OSM `golf=hole` (in OSM è già la linea
  centrale tee -> green);
- centro green = centroide del poligono `golf=green` più vicino alla fine
  della linea (o fine linea se manca);
- tee bianchi/gialli/rossi = elementi `golf=tee` vicini all'inizio della
  linea, assegnati per distanza dal green (bianco = più lontano);
- landing area generate a distanze standard lungo la linea (par 4: una a
  ~220 m; par 5: due, a ~220 m e a ~110 m dal green);
- distanze ufficiali e stroke index restano da completare da scorecard
  (lo stroke index viene preso dal tag `handicap` di OSM se presente).

Uso:
    python3 osm_import.py --name "Marco Simone" --lat 41.95773 --lon 12.63291 \
        --radius 3000 --out marco-simone-draft.json

I dati OSM sono © OpenStreetMap contributors, licenza ODbL (attribuzione
richiesta). Questo script produce una BOZZA da validare nell'editor.
"""

import argparse
import json
import math
import sys
import urllib.parse
import urllib.request

OVERPASS = "https://overpass-api.de/api/interpreter"


def haversine_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def centroid(geom):
    lat = sum(p["lat"] for p in geom) / len(geom)
    lon = sum(p["lon"] for p in geom) / len(geom)
    return lat, lon


def line_length_m(line):
    return sum(
        haversine_m(line[i][1], line[i][0], line[i + 1][1], line[i + 1][0])
        for i in range(len(line) - 1)
    )


def point_along_line(line, target_m):
    """Punto a `target_m` metri dall'inizio della linea (interpolato)."""
    acc = 0.0
    for i in range(len(line) - 1):
        seg = haversine_m(line[i][1], line[i][0], line[i + 1][1], line[i + 1][0])
        if acc + seg >= target_m:
            frac = 0.0 if seg == 0 else (target_m - acc) / seg
            lon = line[i][0] + frac * (line[i + 1][0] - line[i][0])
            lat = line[i][1] + frac * (line[i + 1][1] - line[i][1])
            return {"lat": round(lat, 6), "lon": round(lon, 6), "radius_m": 25}
        acc += seg
    return {"lat": line[-1][1], "lon": line[-1][0], "radius_m": 25}


def project_on_line(line, lat, lon, max_frac=1.0):
    """Proiezione di un punto sulla linea: (indice segmento, punto proiettato,
    distanza dal punto alla linea in metri). Approssimazione piana locale.
    `max_frac` limita la ricerca ai primi segmenti (per i tee: la partenza
    della buca, non un tratto successivo della linea)."""
    total = line_length_m(line)
    acc = 0.0
    best = None
    for i in range(len(line) - 1):
        seg = haversine_m(line[i][1], line[i][0], line[i + 1][1], line[i + 1][0])
        if total and acc / total > max_frac:
            break
        acc += seg
        ax, ay = line[i][0], line[i][1]
        bx, by = line[i + 1][0], line[i + 1][1]
        # coordinate locali in metri rispetto ad A
        kx = 111320.0 * math.cos(math.radians(ay))
        ky = 111320.0
        bxm, bym = (bx - ax) * kx, (by - ay) * ky
        pxm, pym = (lon - ax) * kx, (lat - ay) * ky
        seg2 = bxm * bxm + bym * bym
        t = 0.0 if seg2 == 0 else max(0.0, min(1.0, (pxm * bxm + pym * bym) / seg2))
        qx, qy = ax + t * (bx - ax), ay + t * (by - ay)
        d = haversine_m(lat, lon, qy, qx)
        if best is None or d < best[2]:
            best = (i, [round(qx, 6), round(qy, 6)], d)
    return best


def anchor_line_at_tee(line, tee, green_center):
    """Rianchora la playing line al tee giallo (convenzione del modello §2):
    la linea OSM parte spesso dai tee più arretrati; qui la si taglia alla
    proiezione del tee giallo e la si chiude sul centro green."""
    i, proj, d = project_on_line(line, tee["lat"], tee["lon"], max_frac=0.3)
    rest = line[i + 1:]
    new_line = [[tee["lon"], tee["lat"]]]
    if proj != new_line[0] and d <= 40:
        new_line.append(proj)
    new_line.extend(rest)
    end = [green_center["lon"], green_center["lat"]]
    if new_line[-1] != end:
        new_line.append(end)
    return new_line


def landing_areas(line, par):
    total = line_length_m(line)
    if par <= 3:
        return []
    if par == 4:
        return [point_along_line(line, min(220.0, total * 0.55))]
    # par 5+
    first = min(220.0, total * 0.4)
    second = max(first + 80.0, total - 110.0)
    return [point_along_line(line, first), point_along_line(line, second)]


def fetch_osm(lat, lon, radius):
    query = f"""
[out:json][timeout:90];
(
  way["golf"="hole"](around:{radius},{lat},{lon});
  way["golf"="tee"](around:{radius},{lat},{lon});
  node["golf"="tee"](around:{radius},{lat},{lon});
  way["golf"="green"](around:{radius},{lat},{lon});
  node["golf"="green"](around:{radius},{lat},{lon});
);
out geom;
"""
    data = urllib.parse.urlencode({"data": query}).encode()
    req = urllib.request.Request(
        OVERPASS, data=data, headers={"User-Agent": "TCaddy course importer (prototype)"}
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def split_hole_groups(osm):
    """Raggruppa le way golf=hole per percorso.

    Molte strutture hanno più percorsi (es. Marco Simone: Championship 18 +
    Resort 9): i numeri di buca si ripetono. Se i tag `name` distinguono i
    percorsi ("Ryder Cup 8", "Resort 2"), il prefisso senza numero finale è
    la chiave del gruppo; altrimenti un unico gruppo.
    """
    groups = {}
    for el in osm.get("elements", []):
        if el["type"] == "way" and el.get("tags", {}).get("golf") == "hole":
            name = el["tags"].get("name", "").strip()
            prefix = name.rsplit(" ", 1)[0] if name and name.rsplit(" ", 1)[-1].isdigit() else ""
            groups.setdefault(prefix, []).append(el)
    # Se un gruppo ha numeri duplicati, il prefisso non basta: si tiene un
    # unico gruppo e il validatore segnalerà i duplicati da risolvere a mano.
    return groups


def build_course(osm, name, course_id, city, hole_elements=None):
    holes_ways, tees, greens = [], [], []
    for el in osm.get("elements", []):
        tags = el.get("tags", {})
        kind = tags.get("golf")
        if el["type"] == "way" and kind == "hole":
            if hole_elements is None or el["id"] in {e["id"] for e in hole_elements}:
                holes_ways.append(el)
        elif kind == "tee":
            if el["type"] == "node":
                tees.append((el["lat"], el["lon"]))
            elif el.get("geometry"):
                tees.append(centroid(el["geometry"]))
        elif kind == "green":
            if el["type"] == "node":
                greens.append((el["lat"], el["lon"]))
            elif el.get("geometry"):
                greens.append(centroid(el["geometry"]))

    holes, notes = [], []
    for el in holes_ways:
        tags = el.get("tags", {})
        geom = el.get("geometry") or []
        if len(geom) < 2:
            continue
        line = [[round(p["lon"], 6), round(p["lat"], 6)] for p in geom]
        start = (line[0][1], line[0][0])
        end = (line[-1][1], line[-1][0])

        # Centro green: green OSM più vicino alla fine della linea.
        green_center, green_src = None, "fine playing line"
        if greens:
            g = min(greens, key=lambda g: haversine_m(end[0], end[1], g[0], g[1]))
            if haversine_m(end[0], end[1], g[0], g[1]) <= 80:
                green_center = {"lat": round(g[0], 6), "lon": round(g[1], 6)}
                green_src = "poligono OSM golf=green"
        if green_center is None:
            green_center = {"lat": end[0], "lon": end[1]}

        # Tee: elementi nella zona di partenza (vicini all'inizio linea e con
        # proiezione sul primo tratto), assegnati per distanza dal green.
        # I poligoni OSM non portano il colore: l'assegnazione bianco/giallo/
        # rosso è provvisoria e va confermata a vista nell'editor.
        near = []
        for t in tees:
            if haversine_m(start[0], start[1], t[0], t[1]) > 90:
                continue
            _, _, d_proj = project_on_line(line, t[0], t[1], max_frac=0.3)
            if d_proj <= 30:
                near.append(t)
        # Ordina per lunghezza del percorso dal tee (non in linea d'aria).
        def _path(t):
            i, proj, d = project_on_line(line, t[0], t[1], max_frac=0.3)
            return d + haversine_m(proj[1], proj[0], line[i + 1][1], line[i + 1][0]) \
                + line_length_m(line[i + 1:])
        near.sort(key=_path, reverse=True)
        colors = ["white", "yellow", "red"]
        hole_tees = {}
        if near:
            # Con 4+ tee box, il più arretrato è di norma il nero/campionato,
            # fuori dal modello TCaddy (bianche/gialle/rosse): si scarta.
            picked = near[1:4] if len(near) >= 4 else near[:3]
            labels = colors if len(picked) == 3 else (["yellow"] if len(picked) == 1 else ["white", "red"])
            for label, t in zip(labels, picked):
                hole_tees[label] = {
                    "lat": round(t[0], 6),
                    "lon": round(t[1], 6),
                    "official_distance_m": None,
                }
        if "yellow" not in hole_tees:
            hole_tees["yellow"] = {"lat": start[0], "lon": start[1], "official_distance_m": None}

        try:
            number = int(tags.get("ref", "0"))
        except ValueError:
            number = 0
        try:
            par = int(tags.get("par", "0")) or None
        except ValueError:
            par = None
        si = tags.get("handicap") or tags.get("stroke_index")
        try:
            si = int(si) if si else None
        except ValueError:
            si = None

        # Ancoraggio al tee giallo: la linea OSM parte spesso dai tee
        # arretrati (neri); il modello TCaddy la definisce dal giallo.
        line = anchor_line_at_tee(line, hole_tees["yellow"], green_center)
        length = line_length_m(line)
        if par is None:  # stima prudente dalla lunghezza, da confermare
            par = 3 if length < 230 else (4 if length < 430 else 5)
            notes.append(f"buca {number}: par stimato dalla lunghezza ({length:.0f} m)")

        holes.append(
            {
                "number": number,
                "par": par,
                "stroke_index": si,
                "tees": hole_tees,
                "green_center": green_center,
                "playing_line": line,
                "playing_line_length_m": round(length),
                "landing_areas": landing_areas(line, par),
                "_green_source": green_src,
            }
        )

    holes.sort(key=lambda h: h["number"])
    return {
        "course": {
            "id": course_id,
            "name": name,
            "city": city,
            "country": "IT",
            "holes_count": len(holes),
            "source": "osm-import-draft (© OpenStreetMap contributors, ODbL)",
            "version": 1,
            "mapped_by": ["osm-import"],
            "validated": False,
            "draft": True,
        },
        "holes": holes,
        "_import_notes": notes
        + [
            "Distanze ufficiali da inserire da scorecard (official_distance_m).",
            "Stroke index da confermare da scorecard se assente o incoerente.",
            "Tee bianchi/gialli/rossi da verificare a vista nell'editor.",
        ],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--city", default="")
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--radius", type=int, default=3000)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    osm = fetch_osm(args.lat, args.lon, args.radius)
    groups = split_hole_groups(osm)
    if len(groups) > 1:
        print(f"Struttura multi-percorso: {len(groups)} percorsi rilevati dai nomi OSM")
        for prefix, els in sorted(groups.items()):
            slug = prefix.lower().replace(" ", "-") or "percorso"
            course = build_course(
                osm, f"{args.name} — {prefix}".strip(" —"), f"{args.id}-{slug}",
                args.city, hole_elements=els,
            )
            out = args.out.replace(".json", f"-{slug}.json")
            with open(out, "w", encoding="utf-8") as f:
                json.dump(course, f, ensure_ascii=False, indent=2)
            print(f"  {prefix or '(senza nome)'}: {len(course['holes'])} buche -> {out}")
        return 0

    course = build_course(osm, args.name, args.id, args.city)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(course, f, ensure_ascii=False, indent=2)

    holes = course["holes"]
    print(f"{args.name}: {len(holes)} buche importate da OSM -> {args.out}")
    for h in holes:
        missing = []
        if h["stroke_index"] is None:
            missing.append("stroke index")
        if len(h["tees"]) < 3:
            missing.append(f"tee ({len(h['tees'])}/3)")
        print(
            f"  buca {h['number']:>2}  par {h['par']}  linea {h['playing_line_length_m']:>3} m"
            f"  landing {len(h['landing_areas'])}  green: {h['_green_source']}"
            + (f"  | manca: {', '.join(missing)}" if missing else "")
        )
    if not holes:
        print("Nessuna buca OSM trovata: serve l'editor manuale.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
