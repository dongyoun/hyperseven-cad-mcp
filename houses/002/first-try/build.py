"""House 002, read from one floor plan printed in 1921 (plan-1921.jpg). Writes house.json.
Run: python3 build.py && supercad run house.json -o house.sdz -o house.ifc

Walls follow the sizes printed on the plan. Doors and windows have no printed size, so their
places are read from the picture in pixels. Plan coordinates below are inches from the front left
outside corner, x to the right, y to the back. The file itself is in metres."""
import json

IN = 0.0254
T = 14 / 3          # wall: 22'-0" minus the two printed room widths leaves 14" for three walls
C = T / 2
W, D = 264, 348     # 22'-0" x 29'-0"
XM = W - T - 122 - C            # wall between living room and bedrooms   (bedroom 10'-2" wide)
YK = T + 182 + C                # wall between living room and kitchen    (living room 15'-2" deep)
XP = T + 103 + C                # wall between kitchen and pantry         (kitchen 8'-7" wide)
XH = W - T - 80 - C             # wall between hall and bathroom          (bathroom 6'-8" wide)
Y1 = T + 128 + C                # front bedroom, back wall                (10'-8" deep)
Y3 = D - T - 115 - C            # back bedroom, front wall                (9'-7" deep)
Y2 = Y3 - C - 61 - C            # bathroom, front wall                    (5'-1" deep)
CEIL = 98           # 8'-2", from the catalogue text


def px(x, y):
    """Picture pixel to plan inches. The scan is turned about 0.6 degrees, so both sides are measured."""
    t = (y - 234) / 1423
    left, right = 5 + 16 * t, 1077 + 12 * t
    u = (x - left) / (right - left)
    top, bottom = 234 - 7 * u, 1657 - 4 * u
    return u * W, (bottom - y) / (bottom - top) * D


YS = px(300, 317)[1]            # little wall in front of the back stairs
XS = px(255, 280)[0]            # its left side
XL = px(179.5, 150)[0]          # closet / back landing
YE = px(300, 53)[1] - C         # back wall of the landing
XB = XM                         # right wall of the landing, in line with the wall below it
YP = px(495, 538.5)[1]          # pantry shelves / bedroom closet
YC = px(495, 803.5)[1]          # bedroom closet / chimney

ops = []


def add(op, **k):
    ops.append({"op": op, **k})
    return f"${len(ops) - 1}"


def m(*v):
    r = [round(i * IN, 4) for i in v]
    return r if len(r) > 1 else r[0]


def mat(name, color, **k):
    add("core.material.create", name=name, color=[*color, 1], **k)


mat("siding", [0.80, 0.83, 0.76], roughness=0.8)
mat("plaster", [0.95, 0.94, 0.91], roughness=0.9)
mat("roof", [0.33, 0.17, 0.14], roughness=0.8)
mat("pine", [0.74, 0.56, 0.34], roughness=0.6)
mat("concrete", [0.66, 0.65, 0.62], roughness=0.95)
mat("brick", [0.48, 0.22, 0.17], roughness=0.9)
mat("white paint", [0.95, 0.95, 0.93], roughness=0.6)
mat("iron", [0.12, 0.12, 0.13], roughness=0.5, metallic=0.6)
mat("lawn", [0.40, 0.53, 0.26], roughness=1.0)
mat("tile", [0.80, 0.84, 0.84], roughness=0.4)

R = 22 / 3          # three steps down to the back landing, 22" in all
LAND, PORCH, GRADE = -22, -6, -30
add("project.set", name="House 002, from a 1921 floor plan", units={"length": "ft_in", "area": "ft2"})
add("arch.level.create", name="Ground", z=m(GRADE))
add("arch.level.create", name="Landing", z=m(LAND))
add("arch.level.create", name="1F", z=0.0)
add("arch.level.create", name="Roof", z=m(CEIL))


def slab(outline, level, material, thick, base=0, **k):
    return add("arch.slab.create", outline=[m(*p) for p in outline], level=level, material=material, thickness=m(thick), base_offset=m(base), **k)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def wall(a, b, level="1F", h=CEIL, material="plaster", t=T):
    return {"id": add("arch.wall.create", axis=[m(*a), m(*b)], level=level, height=m(h), thickness=m(t), material=material), "a": a, "b": b, "level": level}


def at(w, p0, p1):
    """Offset and width along a wall for an opening between two plan points."""
    (ax, ay), (bx, by) = w["a"], w["b"]
    i = 0 if abs(bx - ax) > abs(by - ay) else 1
    s, e = sorted(abs(p[i] - w["a"][i]) for p in (p0, p1))
    return {"host": w["id"], "offset": m(s), "width": m(e - s)}


def door(w, p0, p1, **k):
    add("arch.door.place", **at(w, px(*p0), px(*p1)), **{"height": m(80), "material": "pine", **k})


def cased(w, p0, p1, h=80):
    add("arch.opening.place", **at(w, px(*p0), px(*p1)), sill=0, height=m(h))


def window(w, p0, p1, sill=28, h=52):
    add("arch.window.place", **at(w, px(*p0), px(*p1)), sill=m(sill), height=m(h), kind="hung")


# ground, foundation, floors
slab(rect(-260, -330, 540, 640), "Ground", "lawn", 6)
f = dict(level="Ground", h=-GRADE - 8, material="concrete", t=8)
E = C + 1.5
for a, b in [((E, E), (W - E, E)), ((W - E, E), (W - E, D - E)), ((W - E, D - E), (XB, D - E)), ((XB, D - E), (XB, YE)), ((XB, YE), (E, YE)), ((E, YE), (E, E))]:
    wall(a, b, **f)
slab([(0, 0), (W, 0), (W, D), (XP - C, D), (XP - C, YS), (XS, YS), (XS, D), (XL, D), (XL, YE + C), (0, YE + C)], "1F", "pine", 8)
slab(rect(XL + C, D, XB - C, YE - C), "Landing", "pine", 6)

# outside walls, counterclockwise from the front
front = wall((C, C), (W - C, C), material="siding")
right = wall((W - C, C), (W - C, D - C), material="siding")
back = wall((W - C, D - C), (C, D - C), material="siding")
left = wall((C, D - C), (C, C), material="siding")
wall((C, D - C), (C, YE), material="siding")
wall((C, YE), (XL, YE), material="siding")
low = dict(level="Landing", h=CEIL - LAND, material="siding")
land_n = wall((XL, YE), (XB, YE), **low)
wall((XB, YE), (XB, D), **low)
wall((XL, YE - C), (XL, D), level="Landing", h=CEIL - LAND)

# inside walls
mid = wall((XM, C), (XM, D - C))
kitchen_s = wall((C, YK), (XM, YK))
pantry = wall((XP, YK), (XP, D - C))
hall_e = wall((XH, Y1), (XH, Y3))
bed1_n = wall((XM, Y1), (W - C, Y1))
bath_s = wall((XH, Y2), (W - C, Y2))
bed2_s = wall((XM, Y3), (W - C, Y3))
wall((XP, YP), (XM, YP))
wall((XP, YC), (XM, YC))
stair_s = wall((XS, YS), (XP, YS))
wall((XS, YS), (XS, D - C))

# nine windows
window(front, (145, 1640), (269, 1640))
window(front, (821, 1640), (948, 1640))
window(left, (30, 971), (30, 1104))
window(left, (15, 564), (15, 679), 36, 44)
window(left, (15, 434), (15, 539), 36, 44)
window(right, (1075, 1165), (1075, 1284))
window(right, (1070, 823), (1070, 936), 42, 38)
window(right, (1066, 535), (1066, 655))
window(back, (575, 240), (701, 240))

# ten doors; which way they open is not on the plan
door(front, (373, 1640), (517, 1640), hinge="right")
door(land_n, (282, 63), (411, 63), hinge="right")
door(kitchen_s, (145, 882), (269, 882), swing="in")
door(back, (35, 240), (165, 240), swing="out")
door(stair_s, (282, 317), (415, 317), swing="in")
door(mid, (545, 570), (545, 671), swing="out")
door(bed2_s, (570, 735), (695, 735), swing="in")
door(hall_e, (720, 865), (720, 980), swing="in")
door(bed1_n, (575, 1100), (697, 1100), swing="out")
door(bed1_n, (859, 1100), (957, 1100), swing="out")

# three openings without a door: "C.O." twice, and the way down to the landing
cased(mid, (545, 915), (545, 1067))
cased(pantry, (450, 343), (450, 440))
cased(back, (266, 240), (443, 240), 88)

# three steps down to the back landing
for i, y in enumerate((302, 269)):
    y0, y1 = px(300, y)[1], px(300, (269, 235)[i])[1]
    z = -R * (i + 1)
    add("geom.box", min=[*m(XS + C, y0), m(z - R)], size=[*m(XP - C - XS - C, y1 - y0), m(R)], material="pine", name=f"Step {i + 1}")

# chimney
add("geom.box", min=m(XP + C, YK + C, 0), size=m(XM - XP - T, YC - YK - T, 220), material="brick", name="Chimney")

# porch: 16'-0" x 7'-0", three piers, chains between them, round steps on the right
slab(rect(0, -84, 192, 0), "1F", "concrete", 24, PORCH, name="Porch floor")
STEP = (PORCH - GRADE) / 4


def arc(r, n=14):
    import math
    return [(192 + r * math.cos(-math.pi / 2 * i / n), -51 + r * math.sin(-math.pi / 2 * i / n)) for i in range(n + 1)]


for i, r in enumerate((13, 25, 37)):
    slab([(192, 0), (192 + r, 0), *arc(r)], "1F", "concrete", PORCH - STEP * (i + 1) - GRADE, PORCH - STEP * (i + 1), name=f"Porch step {i + 1}")
PIERS = [(1, 17.5), (84.5, 101.7), (172, 190)]
for x0, x1 in PIERS:
    add("geom.box", min=m(x0, -83.6, PORCH), size=m(x1 - x0, 17, CEIL - PORCH), material="white paint", name="Porch pier")


def chain(a, b, z=30, sag=6, n=16):
    pts = [m(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, z - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    add("geom.pipe", path=pts, radius=0.014, segments=8, material="iron", name="Chain")


chain((17.5, -75), (84.5, -75))
chain((101.7, -75), (172, -75))
chain((9, 0), (9, -66.6))

# roofs. The plan does not show them: this is a guess.
roof = add("arch.roof.create", outline=[m(*p) for p in rect(-18, -18, W + 18, D + 18)], kind="gable", slope_deg=30, thickness=m(7), level="Roof", material="roof")
add("arch.roof.create", outline=[m(*p) for p in rect(-14, -100, 206, -18)], kind="shed", slope_deg=12, thickness=m(6), level="Roof", material="roof")
add("arch.roof.create", outline=[m(*p) for p in rect(-12, D + 18, XB + 14, YE + 14)], kind="shed", slope_deg=12, thickness=m(6), level="Roof", material="roof")
add("arch.wall.attach", ids=[front["id"], back["id"]], roof=roof)

for x, y, name in [(70, 90, "Living room"), (55, 260, "Kitchen"), (200, 70, "Front bedroom"), (200, 290, "Back bedroom"), (225, 190, "Bathroom"),
                   (156, 180, "Hall"), (220, 147, "Closet"), (122, 240, "Closet"), (122, 310, "Pantry shelves")]:
    add("arch.room.auto", level="1F", at=m(x, y), name=name)


def put(item, x, y, rot=0, size=None, level="1F", **values):
    """x, y is the front left corner at rotation 0, back to the north. 90 turns the back west, 180 south, 270 east."""
    k = {"type": size} if size else {}
    if values:
        k["values"] = values
    add("library.place", item=item, at=m(x, y), rotation_deg=rot, level=level, **k)


# furniture where the plan prints "space for"
fur = [
    ("침대", px(575, 1617)[0], px(575, 1617)[1], 0, "더블 1400×2000"),
    ("침대", px(1040, 262)[0], px(1040, 262)[1], 270, "더블 1400×2000"),
]
for f in fur:
    put(*f)

with open("house.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(" " + json.dumps(o, ensure_ascii=False) for o in ops) + "\n]\n")
if __name__ == "__main__":
    for n in ("XM", "YK", "XP", "XH", "Y1", "Y2", "Y3", "YS", "XS", "XL", "YE", "XB", "YP", "YC"):
        print(n, round(globals()[n], 1), end="  ")
    print()
