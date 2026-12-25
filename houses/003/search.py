"""Tries every place for an open drying rack (0.55 x 1.5 m) on a 5 cm grid, both ways round,
and keeps the ones where a person 50 cm wide still gets to everything.
Run: uv run --with shapely python search.py"""
from shapely.geometry import box as B, Point
from shapely.ops import unary_union
from shapely.prepared import prep
import build as b

used = unary_union([b.footprint(t) for t in b.THINGS] + [B(0, 0, b.BX + b.P, b.BY + b.P)])
room = B(0, 0, b.W, b.D).difference(used)
# strips in front of the things you have to reach (0.1 m deep), and how much of the strip must be reachable
t = {n: b.footprint(next(x for x in b.THINGS if x[0] == n)).bounds for n in ("kitchen_sink", "washer", "fridge", "wardrobe", "bed", "desk")}
GOALS = {
    "sink": (B(t["kitchen_sink"][0] - 0.1, t["kitchen_sink"][1], t["kitchen_sink"][0], t["kitchen_sink"][3]), 0.9),
    "washer": (B(t["washer"][0] - 0.1, t["washer"][1], t["washer"][0], t["washer"][3]), 0.9),
    "fridge": (B(t["fridge"][0] - 0.1, t["fridge"][1], t["fridge"][0], t["fridge"][3]), 0.9),
    "wardrobe": (B(t["wardrobe"][2], t["wardrobe"][1], t["wardrobe"][2] + 0.1, t["wardrobe"][3]), 0.9),
    "chair at the desk": (B(b.W - 1.1, b.D - 1.0, b.W - 0.68, b.D - 0.9), 0.9),
    "window": (B(1.2, b.D - 0.1, 2.0, b.D), 0.9),
}


def walk(free):
    core = free.buffer(-b.BODY / 2, join_style=2)
    parts = list(getattr(core, "geoms", [core]))
    door = Point(2.2, 0.4)
    return min(parts, key=lambda g: g.distance(door)).buffer(b.BODY / 2, join_style=2).intersection(free)


# the bed counts as reached from its long side (0.6 m of it) or from its foot (half of it)
SIDE = B(t["bed"][2], t["bed"][1], t["bed"][2] + 0.1, t["bed"][3])
FOOT = B(t["bed"][0], t["bed"][1] - 0.1, t["bed"][2], t["bed"][1])


def missed(w):
    out = [n for n, (g, share) in GOALS.items() if w.intersection(g).area < share * g.area]
    if w.intersection(SIDE).area < 0.06 and w.intersection(FOOT).area < 0.5 * FOOT.area:
        out.append("bed")
    return out


full = walk(room)
print("folded", round(full.area, 2), missed(full))
for n, r in (("beside the bed", b.RACK), ("best", b.BEST)):
    w = walk(room.difference(B(r[0], r[1], r[0] + r[2], r[1] + r[3])))
    print(n, round(w.area, 2), "cut off:", missed(w))
inside = prep(room.buffer(1e-6))
rows = []
for w, l in ((0.55, 1.5), (1.5, 0.55)):
    y = 0.0
    while y + l <= b.D + 1e-9:
        x = 0.0
        while x + w <= b.W + 1e-9:
            r = B(x, y, x + w, y + l)
            if inside.contains(r):
                a = walk(room.difference(r))
                rows.append((round(a.area, 2), missed(a), round(x, 2), round(y, 2), w, l))
            x += 0.05
        y += 0.05
ok = sorted((r for r in rows if not r[1]), reverse=True)
print(len(rows), "places fit,", len(ok), "of them leave every way open")
for r in ok[:6]:
    print(r)
cut = {}
for r in rows:
    for n in r[1]:
        cut[n] = cut.get(n, 0) + 1
print("how often a thing is cut off:", cut)
