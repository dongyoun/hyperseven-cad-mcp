"""House 003, a 6-pyeong (19.8 m²) studio flat, with and without the clothes drying rack.
Run: uv run --with shapely python build.py && supercad run house.json -o house.sdz -o house.ifc

Writes house.json (rack folded away), house-rack.json (rack beside the bed), house-best.json (rack where
search.py put it) and, for the pictures, the same three with low walls and the floor painted where a
person 50 cm wide can walk in from the door.
Metres. x to the right, y from the front door to the window. (0, 0) is the inside corner."""
import json
from shapely.geometry import Point, box as B
from shapely.ops import unary_union

W, D, H = 3.2, 6.2, 2.4          # inside: 3.2 x 6.2 = 19.84 m² = 6.0 pyeong
T, P = 0.2, 0.1                  # outer walls, bathroom walls
BX, BY = 1.3, 2.0                # bathroom, inside
BODY = 0.5                       # width of a person walking
PY = 3.305785                    # m² in one pyeong

# item, x, y, turn, width, depth, height: x, y is the lower left corner of the space it takes on the plan.
# turn: 0 back to the window, 90 back to the left wall, 180 back to the door, 270 back to the right wall
THINGS = [
    ("shoe_cabinet", W - 0.35, 0.03, 270, 0.6, 0.35, 1.1),
    ("kitchen_sink", W - 0.63, 0.75, 270, 1.2, 0.6, None),
    ("washer", W - 0.65, 2.0, 270, 0.6, 0.6, None),
    ("fridge", W - 0.68, 2.65, 270, 0.6, 0.65, 1.7),
    ("wardrobe", 0.02, 2.12, 90, 0.9, 0.6, 2.0),
    ("bed", 0.02, D - 2.02, 0, 1.1, 2.0, None),
    ("desk", W - 0.62, D - 1.25, 270, 1.2, 0.6, None),
    ("chair", W - 1.1, D - 0.9, 90, 0.45, 0.45, None),
    ("table", 0.02, 3.2, 90, 0.6, 0.6, None),
    ("chair", 0.65, 3.28, 270, 0.42, 0.42, None),
]
RACK = (1.3, 3.75, 0.55, 1.5)    # an open drying rack beside the bed: x, y, and its size along x and y
BEST = (1.7, 3.8, 1.5, 0.55)     # the place search.py found: one end against the right wall


def footprint(t):
    _, x, y, rot, w, d, _ = t
    a, b = (w, d) if rot in (0, 180) else (d, w)
    return B(x, y, x + a, y + b)


def walkable(rack):
    """The floor a person BODY wide can cover, coming in at the door."""
    used = [footprint(t) for t in THINGS] + [B(0, 0, BX + P, BY + P)]
    if rack:
        used.append(B(rack[0], rack[1], rack[0] + rack[2], rack[1] + rack[3]))
    free = B(0, 0, W, D).difference(unary_union(used))
    core = free.buffer(-BODY / 2, join_style=2)
    parts = list(getattr(core, "geoms", [core]))
    door = Point(2.2, 0.4)
    part = min(parts, key=lambda g: g.distance(door))
    return free, part.buffer(BODY / 2, join_style=2).intersection(free)


def build(rack, picture=False):
    ops = []

    def add(op, **k):
        ops.append({"op": op, **k})
        return f"${len(ops) - 1}"

    def solid(x0, y0, z0, x1, y1, z1, material, name):
        add("geom.box", min=[round(v, 4) for v in (x0, y0, z0)], size=[round(v, 4) for v in (x1 - x0, y1 - y0, z1 - z0)], material=material, name=name)

    h = 1.35 if picture else H
    add("project.set", name="6-pyeong studio", number="003")
    for n, c in (("oak floor", (0.84, 0.79, 0.72)), ("walk", (0.1, 0.55, 0.32)), ("steel", (0.75, 0.76, 0.78)), ("towel white", (0.95, 0.95, 0.93)),
                 ("towel blue", (0.36, 0.5, 0.68)), ("towel red", (0.78, 0.33, 0.28)), ("tile", (0.82, 0.86, 0.88))):
        add("core.material.create", name=n, color=[*c, 1])
    add("arch.level.create", name="1F", z=0)
    add("arch.level.create", name="Paint" if picture else "Ceiling", z=0.012 if picture else H + 0.15)
    add("arch.slab.create", level="1F", outline=[[-T, -T], [W + T, -T], [W + T, D + T], [-T, D + T]], thickness=0.2, material="oak floor")
    r = add("arch.walls.rect", level="1F", min=[-T / 2, -T / 2], max=[W + T / 2, D + T / 2], height=h, thickness=T)
    south, east, north, west = (f"{r}.ids.{i}" for i in range(4))
    b1 = add("arch.wall.create", level="1F", axis=[[BX + P / 2, -T / 2], [BX + P / 2, BY + P / 2]], height=h, thickness=P)
    add("arch.wall.create", level="1F", axis=[[BX + P / 2, BY + P / 2], [-T / 2, BY + P / 2]], height=h, thickness=P)
    dh = min(2.1, h - 0.05)
    add("arch.door.place", host=south, offset=1.6 + T / 2, width=0.9, height=dh, swing="out")
    add("arch.door.place", host=b1, offset=1.15 + T / 2, width=0.7, height=dh, swing="in")
    add("arch.window.place", host=north, offset=0.7 + T / 2, width=1.8, sill=0.9, height=min(1.2, h - 0.95), kind="sliding")
    for item, x, y, rot, w, d, ht in THINGS:
        v = {"A": round(w * 1000), "B": round(d * 1000), **({"ZZYZX": round(ht * 1000)} if ht else {})}
        add("library.place", item=item, corner=[round(x, 3), round(y, 3)], rotation_deg=rot, level="1F", values=v)
    add("library.place", item="toilet", corner=[0.1, 0.05], rotation_deg=180, level="1F")
    add("library.place", item="basin", corner=[0.02, 1.0], rotation_deg=90, level="1F")
    if rack:
        x, y, w, l = rack
        turned = w > l                       # drawn along y, then turned when it stands across the room
        if turned:
            w, l = l, w

        def part(a0, b0, z0, a1, b1, z1, material, name):
            if turned:
                a0, b0, a1, b1 = b0, a0, b1, a1
            solid(x + a0, y + b0, z0, x + a1, y + b1, z1, material, name)

        for a in (0.02, w - 0.04):
            part(a, 0, 0.9, a + 0.02, l, 0.92, "steel", "Drying rack rail")
            for b in (0.05, l - 0.07):
                part(a, b, 0, a + 0.02, b + 0.02, 0.9, "steel", "Drying rack leg")
        for i, m in enumerate(("towel white", "towel blue", "towel white", "towel red", "towel white", "towel blue", "towel white")):
            b = 0.12 + i * 0.2
            part(0.04, b, 0.9, w - 0.04, b + 0.01, 0.91, "steel", "Drying rack bar")
            part(0.07, b - 0.012, 0.42 + 0.06 * (i % 3), w - 0.07, b, 0.93, m, "Washing")
    if picture:
        ring = lambda c: [[round(a, 3), round(b, 3)] for a, b in c.coords[:-1]]
        g = walkable(rack)[1]
        for q in getattr(g, "geoms", [g]):
            q = q.simplify(0.005)
            add("arch.slab.create", level="Paint", outline=ring(q.exterior), thickness=0.01, material="walk", holes=[ring(i) for i in q.interiors])
    else:
        add("arch.slab.create", level="Ceiling", outline=[[-T, -T], [W + T, -T], [W + T, D + T], [-T, D + T]], thickness=0.15, name="Ceiling slab")
        add("arch.room.auto", level="1F", at=[2.0, 4.0], name="Room")
        add("arch.room.auto", level="1F", at=[0.9, 1.4], name="Bathroom")
    return ops


if __name__ == "__main__":
    for name, args in (("house", (None,)), ("house-rack", (RACK,)), ("house-best", (BEST,)), ("pic", (None, True)), ("pic-rack", (RACK, True)), ("pic-best", (BEST, True))):
        with open(f"{name}.json", "w", encoding="utf-8") as f:
            f.write("[\n" + ",\n".join(" " + json.dumps(o, ensure_ascii=False) for o in build(*args)) + "\n]\n")
    print(f"inside {W * D:.2f} m² = {W * D / PY:.2f} pyeong")
    for name, rack in (("rack folded", None), ("beside the bed", RACK), ("best place", BEST)):
        free, walk = walkable(rack)
        print(f"{name}: free floor {free.area:.2f} m² ({free.area / PY:.2f}), walkable {walk.area:.2f} m² ({walk.area / PY:.2f})")
