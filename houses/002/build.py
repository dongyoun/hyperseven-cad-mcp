"""House 002, read from one floor plan printed in 1921 (plan-1921.jpg). Writes house.json.
The porch roof, the piers and the trim were corrected after looking at the picture of the house (picture-1921.jpg).
Run: python3 build.py && supercad run house.json -o house.sdz -o house.ifc

Walls follow the sizes printed on the plan. Doors and windows have no printed size, so their
places are read from the picture in pixels. Plan coordinates below are inches from the front left
outside corner, x to the right, y to the back. The file itself is in metres."""
import json
import math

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
SLOPE = 0.5         # roof, 6 in 12
EAVE = CEIL - 18 * SLOPE        # the roof meets the wall top at its outside face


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


mat("siding", [0.80, 0.80, 0.80], roughness=0.8, texture_file="siding.png", texture_size=m(18))
mat("plaster", [0.95, 0.94, 0.91], roughness=0.9)
mat("roof", [0.80, 0.80, 0.80], roughness=0.9, texture_file="shingle.png", texture_size=m(40))
mat("pine", [0.74, 0.56, 0.34], roughness=0.6)
mat("concrete", [0.62, 0.60, 0.56], roughness=0.95)
mat("stucco", [0.72, 0.69, 0.62], roughness=1.0)
mat("walnut", [0.27, 0.16, 0.10], roughness=0.5)
mat("terracotta", [0.55, 0.29, 0.19], roughness=0.8)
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
add("arch.level.create", name="Eaves", z=m(EAVE))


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


def box(x0, y0, z0, x1, y1, z1, material, name):
    x0, x1, y0, y1, z0, z1 = *sorted((x0, x1)), *sorted((y0, y1)), *sorted((z0, z1))
    return add("geom.box", min=m(x0, y0, z0), size=m(x1 - x0, y1 - y0, z1 - z0), material=material, name=name)


def window(w, p0, p1, sill=28, h=52):
    a, b = px(*p0), px(*p1)
    add("arch.window.place", **at(w, a, b), sill=m(sill), height=m(h), kind="hung")
    # white casing on the outside face
    side = 0 if w in (front, back) else 1
    lo, hi = sorted((a[side], b[side]))
    face, out = {id(front): (0, -1), id(back): (D, 1), id(left): (0, -1), id(right): (W, 1)}[id(w)]
    for u0, u1, z0, z1 in ((lo - 4, lo, sill, sill + h), (hi, hi + 4, sill, sill + h), (lo - 5, hi + 5, sill + h, sill + h + 5), (lo - 6, hi + 6, sill - 2.5, sill)):
        if side == 0:
            box(u0, face, z0, u1, face + out, z1, "white paint", "Window casing")
        else:
            box(face, u0, z0, face + out, u1, z1, "white paint", "Window casing")


# ground, foundation, floors
slab(rect(-200, -200, 470, 560), "Ground", "lawn", 6)
f = dict(level="Ground", h=-GRADE - 8, material="stucco", t=8)
E = 4
for a, b in [((E, E), (W - E, E)), ((W - E, E), (W - E, D - E)), ((W - E, D - E), (XB, D - E)), ((XB, D - E), (XB, YE)), ((XB, YE), (E, YE)), ((E, YE), (E, E))]:
    wall(a, b, **f)
I = 1.2             # the floor stops just inside the wall face, behind a white base board
slab([(I, I), (W - I, I), (W - I, D - I), (XP - C, D - I), (XP - C, YS), (XS, YS), (XS, D - I), (XL, D - I), (XL, YE + C - I), (I, YE + C - I)], "1F", "pine", 8)
for q in ((-1, -1, W + 1, I), (W - I, I, W + 1, D + 1), (XM + C, D - I, W - I, D + 1), (-1, I, I, YE + C + 1), (I, YE + C - I, XL, YE + C + 1)):
    box(q[0], q[1], -8, q[2], q[3], 0, "white paint", "Base board")
slab(rect(XL + C, D, XB - C, YE - C), "Landing", "pine", 6)

# outside walls, counterclockwise from the front
front = wall((C, C), (W - C, C), material="siding")
right = wall((W - C, C), (W - C, D - C), material="siding")
back = wall((W - C, D - C), (C, D - C), material="siding")
left = wall((C, D - C), (C, C), material="siding")
ext_w = wall((C, D - C), (C, YE), material="siding")
ext_n = wall((C, YE), (XL, YE), material="siding")
low = dict(level="Landing", h=CEIL - LAND, material="siding")
land_n = wall((XL, YE), (XB, YE), **low)
land_e = wall((XB, YE), (XB, D), **low)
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

# ten doors. Which way they open is not on the plan. At first the back door opened over the steps
# and the two doors in the back bedroom hit each other.
door(front, (373, 1640), (517, 1640), hinge="right")
door(land_n, (282, 63), (411, 63), hinge="right")
door(kitchen_s, (145, 882), (269, 882), swing="in")
door(back, (35, 240), (165, 240), swing="out")
door(stair_s, (282, 317), (415, 317), swing="out")
door(mid, (545, 570), (545, 671), swing="out", hinge="right")
door(bed2_s, (570, 735), (695, 735), swing="in", hinge="right")
door(hall_e, (720, 865), (720, 980), swing="out")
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
TOP = 34            # top of the tapered piers


def taper(x0, y0, x1, y1, z0, z1, grow, material, name):
    a = [m(x0 - grow, y0 - grow, z0), m(x1 + grow, y0 - grow, z0), m(x1 + grow, y1 + grow, z0), m(x0 - grow, y1 + grow, z0)]
    b = [m(x0, y0, z1), m(x1, y0, z1), m(x1, y1, z1), m(x0, y1, z1)]
    add("geom.loft", sections=[a, b], material=material, name=name)


PIERS = [(1, 17.5), (84.5, 101.7), (172, 190)]
for n, (x0, x1) in enumerate(PIERS):
    taper(x0, -83.6, x1, -66.6, GRADE, TOP, 6, "stucco", "Porch pier")
    box(x0 - 2, -85.6, TOP, x1 + 2, -64.6, TOP + 3, "white paint", "Pier cap")
    if n != 1:      # the pier in the middle carries flowers, not the roof
        box(x0 + 2, -81.6, TOP + 3, x1 - 2, -68.6, 84, "white paint", "Porch post")
xc = sum(PIERS[1]) / 2
taper(xc - 8, -83, xc + 8, -67, TOP + 3, TOP + 14, -2.5, "terracotta", "Flower pot")
box(0, -80, 84, 191, -70, 93, "white paint", "Porch beam")
for x in (5, 177):
    box(x, -70, 84, x + 8, 0, 93, "white paint", "Porch beam")


def chain(a, b, z=30, sag=6, n=16):
    pts = [m(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, z - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    add("geom.pipe", path=pts, radius=0.014, segments=8, material="iron", name="Chain")


chain((17.5, -75), (84.5, -75))
chain((101.7, -75), (172, -75))
chain((9, 0), (9, -66.6))

# roofs. The plan does not show them. The first try guessed a shed roof over the porch;
# the picture of the house shows a gable. The ridge follows the longest edge of the outline,
# so the front and back edges are cut in three to turn it front to back.
def gable(x0, y0, x1, y1, thick):
    a, b = x0 + (x1 - x0) / 3, x1 - (x1 - x0) / 3
    return add("arch.roof.create", outline=[m(*p) for p in ((x0, y0), (a, y0), (b, y0), (x1, y0), (x1, y1), (b, y1), (a, y1), (x0, y1))],
            kind="gable", slope_deg=round(math.degrees(math.atan(SLOPE)), 3), thickness=m(thick), level="Eaves", material="roof")


def rake(x0, x1, y, z, tall=9):
    """White boards along the front edge of a gable."""
    mid_x = (x0 + x1) / 2
    top = z + (x1 - x0) / 2 * SLOPE
    for a, za, b, zb in ((x0, z, mid_x, top), (mid_x, top, x1, z)):
        add("geom.loft", sections=[[m(x, y, q - 1), m(x, y - 1.5, q - 1), m(x, y - 1.5, q + tall), m(x, y, q + tall)] for x, q in ((a, za), (b, zb))], material="white paint", name="Bargeboard")


roof = gable(-18, -18, W + 18, D + 18, 7)
porch_roof = gable(-18, -110, 209, -0.5, 6)
back_roof = gable(-18, D + 0.5, XM + C + 16, YE + 18, 6)
rake(-18, W + 18, -18, EAVE)
rake(-18, 209, -110, EAVE)
box(W + 18, -18, EAVE - 1, W + 19, D + 18, EAVE + 6, "white paint", "Fascia")
box(209, -110, EAVE - 1, 210, -18, EAVE + 5, "white paint", "Fascia")
# shingled triangle above the porch beam
xa, xb = 0, 191
k = [(xa, 93), (xb, 93), (xb, EAVE + (209 - xb) * SLOPE), (95.5, EAVE + 113.5 * SLOPE - 1), (xa, EAVE + (xa + 18) * SLOPE)]
add("geom.loft", sections=[[m(x, y, z) for x, z in k] for y in (-77, -73)], material="siding", name="Porch gable")
for x in (30, 64, 95.5, 127, 161):
    box(x - 1.5, -78.5, 93, x + 1.5, -77, EAVE + (113.5 - abs(x - 95.5)) * SLOPE - 1, "white paint", "Gable batten")
add("arch.wall.attach", ids=[w["id"] for w in (front, back, left, right)], roof=roof)
add("arch.wall.attach", ids=[w["id"] for w in (ext_w, ext_n, land_n, land_e)], roof=back_roof)
slab(rect(I, I, W - I, D - I), "1F", "plaster", 1, CEIL + 1, name="Ceiling")

for x, y, name in [(70, 90, "Living room"), (55, 260, "Kitchen"), (200, 70, "Front bedroom"), (200, 290, "Back bedroom"), (225, 190, "Bathroom"),
                   (156, 180, "Hall"), (220, 147, "Closet"), (122, 240, "Closet"), (122, 310, "Pantry shelves")]:
    add("arch.room.auto", level="1F", at=m(x, y), name=name)


def put(item, x0, y0, w, d, rot=0, h=None, level="1F", name=None):
    """x0, y0 is the lower left corner of the space the piece takes on the plan; w is its width, d its depth.
    0 has the back to the north, 90 west, 180 south, 270 east. `at` turns with the piece, so it moves:
    the first try forgot that, and a bed ended up outside the house."""
    ax, ay = {0: (x0, y0), 90: (x0 + d, y0), 180: (x0 + w, y0 + d), 270: (x0, y0 + w)}[rot]
    v = {"A": round(w * 25.4), "B": round(d * 25.4), **({"ZZYZX": round(h * 25.4)} if h else {})}      # millimetres
    add("library.place", item=item, at=m(ax, ay), rotation_deg=rot, level=level, values=v)


# furniture where the plan prints "space for"
put("침대", 138.5, 5.5, 50, 79, 180)                       # front bedroom
put("서랍장", 239, 22, 45, 19, 270)
put("의자", 180, 115, 17, 17, 0)
put("침대", 259 - 79, 343 - 50, 50, 79, 270)                # back bedroom
put("서랍장", 194, 229, 45, 19, 180)
put("의자", 241, 262, 17, 17, 270)
put("소파", 5.5, 65, 64, 31, 90)                            # living room
put("식탁", 25, 6, 42, 26, 0)
put("의자", 91, 168, 17, 17, 0)
box(110, 67, 0, 132, 125, 50, "walnut", "Piano")
box(100, 69, 23, 110, 123, 30, "walnut", "Piano keyboard")
box(80, 80, 16, 92, 112, 19, "walnut", "Piano bench")
for x, y in ((81, 81), (89, 81), (81, 109), (89, 109)):
    box(x, y, 0, x + 2, y + 2, 16, "walnut", "Piano bench leg")
put("식탁", 6, 251, 25, 37, 0)                              # kitchen
put("의자", 6, 290, 17, 17, 180)
put("싱크대", 86, 194, 46, 21, 270)
box(74, 251, 0, 104, 290, 32, "iron", "Range")
box(100, 251, 32, 104, 290, 52, "iron", "Range back")
box(5, 195, 0, 26, 237, 34, "white paint", "Kitchen cabinet")
box(5, 195, 52, 18, 237, 88, "white paint", "Kitchen cabinet")
for i in range(5):
    box(118, YP + C, 14 + 15 * i, XM - C, D - T, 15 + 15 * i, "pine", "Pantry shelf")
box(108, 354, LAND, 128, 379, LAND + 48, "pine", "Ice box")
put("양변기", 183, 196, 15, 27, 0)                          # bathroom
put("세면대", 205, 204, 20, 19, 0)
put("욕조", 229, 163.2, 60, 30, 90)

with open("house.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(" " + json.dumps(o, ensure_ascii=False) for o in ops) + "\n]\n")
if __name__ == "__main__":
    for n in ("XM", "YK", "XP", "XH", "Y1", "Y2", "Y3", "YS", "XS", "XL", "YE", "XB", "YP", "YC"):
        print(n, round(globals()[n], 1), end="  ")
    print()
