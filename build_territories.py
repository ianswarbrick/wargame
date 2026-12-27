#!/usr/bin/env python3
"""Rebuild territories.json (only needed if you want to regroup countries).

Needs:  pip install shapely
Data (public domain, Natural Earth):
  https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces_lakes.geojson
Usage:  python build_territories.py <that file> territories.json
"""
import json
import math
import sys

import shapely
from shapely.geometry import shape

# node number: (name, countries / "CC-XX" provinces). A province beats its country.
TERRITORIES = {
    0: ("Alaska", "US-AK"),
    1: ("Northwest Territory", "CA-YT CA-NT CA-NU"),
    2: ("Greenland", "GRL"),
    3: ("Alberta", "CA-BC CA-AB CA-SK"),
    4: ("Ontario", "CA-MB CA-ON"),
    5: ("Quebec", "CAN"),
    6: ("Western US", "US-WA US-OR US-CA US-NV US-ID US-MT US-WY US-UT US-CO US-AZ "
                      "US-NM US-ND US-SD US-NE US-KS US-OK US-HI"),
    7: ("Eastern US", "USA"),
    8: ("Central America", "MEX GTM BLZ HND SLV NIC CRI PAN CUB JAM HTI DOM PRI BHS"),
    9: ("Venezuela", "VEN COL GUY SUR FR-GF TTO"),
    10: ("Peru", "PER BOL ECU"),
    11: ("Brazil", "BRA"),
    12: ("Argentina", "ARG CHL URY PRY FLK"),
    13: ("Iceland", "ISL"),
    14: ("Scandinavia", "NOR SWE FIN DNK ALD"),
    15: ("Great Britain", "GBR IRL IMN"),
    16: ("Northern Europe", "DEU POL NLD BEL LUX CZE SVK AUT CHE LIE HUN"),
    17: ("Ukraine", "UKR BLR MDA EST LVA LTU GEO ARM AZE RUS"),
    18: ("Western Europe", "FRA ESP PRT AND MCO"),
    19: ("Southern Europe", "ITA SVN HRV BIH SRB MNE KOS MKD ALB GRC BGR ROU SMR VAT MLT"),
    20: ("North Africa", "MAR SAH DZA TUN MRT MLI NER NGA SEN GMB GNB GIN SLE LBR CIV "
                         "GHA TGO BEN BFA TCD"),
    21: ("Egypt", "EGY LBY"),
    22: ("Congo", "COD COG GAB GNQ CAF CMR"),
    23: ("East Africa", "SDN SDS ETH ERI DJI SOM SOL KEN UGA TZA RWA BDI"),
    24: ("South Africa", "ZAF NAM BWA ZWE ZMB AGO MOZ MWI LSO SWZ"),
    25: ("Madagascar", "MDG"),
    26: ("Ural", "RU-ORE RU-BA RU-CHE RU-SVE RU-PER RU-KGN RU-TYU RU-KHM RU-YAN RU-OMS"),
    27: ("Siberia", "RU-KYA RU-NVS RU-TOM RU-KEM RU-ALT RU-AL RU-KK RU-TY"),
    28: ("Yakutsk", "RU-SA"),
    29: ("Kamchatka", "RU-CHU RU-KAM RU-MAG RU-KHA RU-AMU RU-YEV RU-PRI RU-SAK"),
    30: ("Afghanistan", "KAZ KAB UZB TKM KGZ TJK AFG"),
    31: ("Irkutsk", "RU-IRK RU-BU RU-ZAB"),
    32: ("Middle East", "TUR SYR LBN ISR PSX JOR IRQ IRN SAU KWT BHR QAT ARE OMN YEM CYP CYN"),
    33: ("China", "CHN HKG MAC TWN PRK KOR"),
    34: ("Mongolia", "MNG"),
    35: ("Japan", "JPN"),
    36: ("India", "IND PAK BGD NPL BTN LKA KAS"),
    37: ("Siam", "MMR THA LAO KHM VNM MYS"),
    38: ("Indonesia", "IDN PHL BRN SGP TLS MY-12 MY-13 MY-15"),
    39: ("New Guinea", "PNG ID-PA ID-PB SLB"),
    40: ("Western Australia", "AU-WA AU-NT AU-SA"),
    41: ("Eastern Australia", "AUS NZL"),
}

# Hand-placed circles (lon, lat) where the automatic centre is poor.
CIRCLES = {}

WIDTH = 3600                       # units across the whole map
WEST = -169.5                      # left edge, in the Bering Strait
NORTH, SOUTH = 83.7, -56.0


def miller(lat):
    return 1.25 * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(lat)))


K = WIDTH / (2 * math.pi)
HEIGHT = round((miller(NORTH) - miller(SOUTH)) * K)


def project(lon, lat):
    if lon < WEST:
        lon += 360
    return math.radians(lon - WEST) * K, (miller(NORTH) - miller(lat)) * K


def main(src, dst):
    lookup = {c: n for n, (_, codes) in TERRITORIES.items() for c in codes.split()}
    groups = {n: [] for n in TERRITORIES}
    seen, skipped = set(), set()
    for f in json.load(open(src, encoding="utf-8"))["features"]:
        p = f["properties"]
        if not f["geometry"]:
            continue
        code = p["iso_3166_2"] if p["iso_3166_2"] in lookup else p["adm0_a3"]
        if code not in lookup:
            skipped.add(p["admin"])
            continue
        seen.add(code)
        for part in shapely.get_parts(shape(f["geometry"])):
            c = part.centroid
            if not SOUTH < c.y < NORTH:
                continue
            if code == "FRA" and not (-6 < c.x < 10 and c.y > 41):
                continue                    # overseas departments
            if p["adm0_a3"] == "USA" and (c.x > 0 or c.x < WEST):
                continue                    # outer Aleutians cross the map edge
            west = c.x < WEST               # move whole pieces, never single points
            part = shapely.transform(part, lambda a: [
                project(x + 360 if west else max(x, WEST), min(max(y, SOUTH), NORTH))
                for x, y in a])
            groups[lookup[code]].append(shapely.make_valid(part))
    print("codes not in data:", sorted(set(lookup) - seen))
    print("left out:", sorted(skipped))

    order = sorted(groups)
    merged = [shapely.union_all(groups[n], grid_size=0.05) for n in order]
    merged = [shapely.MultiPolygon([g for g in shapely.get_parts(m)
                                    if g.geom_type == "Polygon"]) for m in merged]
    merged = shapely.coverage_simplify(merged, 1.6)

    out = []
    for n, geom in zip(order, merged):
        polys = [g for g in shapely.get_parts(geom)
                 if g.geom_type == "Polygon" and g.area > 12]
        polys.sort(key=lambda g: -g.area)
        if n in CIRCLES:
            cx, cy = project(*CIRCLES[n])
        else:
            c = shapely.maximum_inscribed_circle(polys[0], tolerance=1).coords[0]
            cx, cy = c
        ring = lambda r: [[round(x, 1), round(y, 1)] for x, y in r.coords[:-1]]
        out.append({
            "num": n, "name": TERRITORIES[n][0], "circle": [round(cx), round(cy)],
            "polygons": [{"outer": ring(g.exterior),
                          "holes": [ring(h) for h in g.interiors
                                    if shapely.Polygon(h).area > 40]} for g in polys]})
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump({"width": WIDTH, "height": HEIGHT, "territories": out}, fh,
                  separators=(",", ":"))
    print("size", WIDTH, HEIGHT)
    return order, merged


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
