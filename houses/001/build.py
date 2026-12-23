"""House 001. Writes house.json. Run: python3 build.py && supercad run house.json -o house.sdz -o house.ifc
Metres, north is +y. Garden to the south, street to the north."""
import json

W, D, H1, H2 = 9.0, 7.2, 2.9, 2.7
ops = []


def add(op, **k):
    ops.append({"op": op, **k})
    return f"${len(ops) - 1}"


def mat(name, color, **k):
    add("core.material.create", name=name, color=[*color, 1], **k)


mat("plaster", [0.93, 0.91, 0.87], roughness=0.9)
mat("inner wall", [0.95, 0.94, 0.92], roughness=0.9)
mat("roof", [0.17, 0.18, 0.20], roughness=0.6)
mat("oak", [0.72, 0.56, 0.38], roughness=0.6)
mat("deck", [0.52, 0.38, 0.26], roughness=0.8)
mat("bath tile", [0.72, 0.78, 0.78], roughness=0.4)
mat("lawn", [0.42, 0.55, 0.27], roughness=1.0)
mat("paving", [0.72, 0.70, 0.66], roughness=0.95)

add("arch.level.create", name="1F", z=0.0)
add("arch.level.create", name="2F", z=H1)
add("arch.level.create", name="RF", z=H1 + H2)


def slab(x0, y0, x1, y1, level, material, **k):
    return add("arch.slab.create", outline=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], level=level, material=material, **k)


# ground
slab(-7, -9, 16, 12.5, "1F", "lawn", thickness=0.3, base_offset=-0.32, name="Garden")
slab(6.6, 7.35, 9.3, 12.5, "1F", "paving", thickness=0.1, base_offset=-0.22, name="Path")
slab(-0.2, -2.6, 9.2, -0.15, "1F", "deck", thickness=0.15, base_offset=-0.05, name="Deck")

# floors; the hole is for the stair
hole = [[4.72, 4.1], [6.78, 4.1], [6.78, 7.05], [4.72, 7.05]]
slab(0, 0, W, D, "1F", "oak", thickness=0.3, name="Ground floor")
T2 = 0.25
slab(0.12, 0.12, W - 0.12, D - 0.12, "2F", "oak", thickness=T2, holes=[hole], name="Upper floor")


def shell(level, h):
    return add("arch.walls.rect", min=[0, 0], max=[W, D], level=level, height=h, thickness=0.25, material="plaster")


def wall(a, b, level, h, t=0.12):
    return add("arch.wall.create", axis=[a, b], level=level, height=h, thickness=t, material="inner wall")


class Side:
    """Places openings by plan coordinate. The walls run counterclockwise from the south."""

    def __init__(self, shell_ref):
        self.s = shell_ref

    def _host(self, side, at, width):
        i = "SENW".index(side)
        off = {"S": at, "E": at, "N": W - at - width, "W": D - at - width}[side]
        return f"{self.s}.ids.{i}", round(off, 3)

    def window(self, side, at, width, height, sill, kind="sliding"):
        h, o = self._host(side, at, width)
        add("arch.window.place", host=h, offset=o, width=width, height=height, sill=sill, kind=kind)

    def door(self, side, at, width, **k):
        h, o = self._host(side, at, width)
        add("arch.door.place", host=h, offset=o, width=width, **k)


# ground floor
g = Side(shell("1F", H1))
g.window("S", 0.9, 2.7, 2.3, 0.05)
g.window("S", 5.0, 2.7, 2.3, 0.05)
g.window("W", 5.2, 1.4, 1.0, 1.05)
g.window("W", 1.2, 1.2, 1.4, 0.9)
g.window("E", 1.4, 1.6, 1.4, 0.9)
g.window("N", 3.4, 0.6, 0.6, 1.5, "awning")
g.door("N", 7.5, 1.0, height=2.2, material="deck")
toilet_w = wall([2.8, D], [2.8, 4.9], "1F", H1 - T2)
toilet_s = wall([2.8, 4.9], [4.6, 4.9], "1F", H1 - T2)
stair_w = wall([4.6, D], [4.6, 4.9], "1F", H1 - T2)
stair_e = wall([6.9, D], [6.9, 4.5], "1F", H1 - T2)
porch_s = wall([6.9, 4.5], [W, 4.5], "1F", H1 - T2)
add("arch.door.place", host=toilet_s, offset=0.5, width=0.8, swing="in")
add("arch.door.place", host=porch_s, offset=0.4, width=1.4, kind="linked3")

# a "u" stair turns left, so it starts on the east side of the hole.
# The first try started on the west side, and the upper flight ran through the toilet.
add("arch.stair.create", at=[6.27, 4.1], dir_deg=90, kind="u", rise=H1, width=0.98, tread=0.25, riser=0.181, landing=0.95, gap=0.08, level="1F", material="oak")

# upper floor
u = Side(shell("2F", H2))
u.window("S", 0.9, 1.8, 1.4, 0.8)
u.window("S", 4.2, 1.5, 1.4, 0.8)
u.window("S", 6.9, 1.5, 1.4, 0.8)
u.window("W", 1.2, 1.2, 1.2, 0.9)
u.window("E", 1.2, 1.2, 1.2, 0.9)
u.window("N", 0.9, 0.8, 0.6, 1.5, "awning")
u.window("N", 5.2, 1.1, 1.2, 0.9, "fixed")
u.window("N", 7.5, 1.0, 1.2, 0.9)
hall = wall([0, 3.1], [W, 3.1], "2F", H2)
k1 = wall([3.7, 0], [3.7, 3.1], "2F", H2)
k2 = wall([6.35, 0], [6.35, 3.1], "2F", H2)
north = wall([0, 4.2], [4.6, 4.2], "2F", H2)
bath_e = wall([2.6, D], [2.6, 4.2], "2F", H2)
st_w = wall([4.6, D], [4.6, 4.2], "2F", H2)
st_e = wall([6.9, D], [6.9, 4.2], "2F", H2)
study = wall([6.9, 4.2], [W, 4.2], "2F", H2)
add("arch.door.place", host=hall, offset=2.6, width=0.85, swing="in")
add("arch.door.place", host=hall, offset=3.9, width=0.8, swing="in")
add("arch.door.place", host=hall, offset=6.6, width=0.8, swing="in")
add("arch.door.place", host=north, offset=1.5, width=0.8, swing="in")
add("arch.door.place", host=north, offset=3.1, width=0.8, swing="in")
add("arch.door.place", host=study, offset=0.3, width=0.8, swing="in")
# guards the open side of the stair
add("arch.railing.create", path=[[5.76, 4.15], [6.84, 4.15]], level="2F", height=1.1, post_spacing=0.5)

roof = add("arch.roof.create", outline=[[-0.6, -0.6], [W + 0.6, -0.6], [W + 0.6, D + 0.6], [-0.6, D + 0.6]], kind="gable", slope_deg=32, thickness=0.22, level="RF", material="roof")
add("arch.wall.attach", ids=[f"{u.s}.ids.{i}" for i in range(4)] + [hall, k1, k2, north, bath_e, st_w, st_e, study], roof=roof)

for level, x, y, name in [
    ("1F", 4.5, 2.2, "Living, dining, kitchen"), ("1F", 3.7, 6.0, "Toilet"), ("1F", 8.0, 5.8, "Entrance"),
    ("2F", 1.8, 1.7, "Main bedroom"), ("2F", 5.0, 1.7, "Bedroom 1"), ("2F", 7.7, 1.7, "Bedroom 2"),
    ("2F", 1.3, 5.8, "Bathroom"), ("2F", 3.6, 5.8, "Laundry"), ("2F", 8.0, 5.8, "Study"), ("2F", 2.0, 3.65, "Landing"),
]:
    add("arch.room.auto", level=level, at=[x, y], name=name)

# `at` is the front left corner of the piece when rotation is 0, and its back faces north.
# 90 turns the back to the west, 180 to the south, 270 to the east.
# The first try took `at` for the centre, and a bed and a bathtub went through the outside wall.
FURNITURE = [
    # item, x, y, rotation, level
    ("ㄱ자 싱크대", 0.14, 5.26, 0, "1F"), ("냉장고", 1.0, 4.2, 90, "1F"), ("식탁 세트", 2.0, 2.0, 0, "1F"), ("소파", 7.9, 3.7, 270, "1F"),
    ("양변기", 2.98, 6.33, 0, "1F"), ("세면대", 3.8, 6.55, 0, "1F"), ("신발장", 7.34, 4.95, 90, "1F"),
    ("침대", 1.2, 1.02, 0, "2F"), ("책상", 5.25, 0.86, 180, "2F"), ("침대:슈퍼싱글 1100×2000", 5.17, 1.02, 0, "2F"), ("침대:슈퍼싱글 1100×2000", 7.75, 1.02, 0, "2F"), ("책상", 7.85, 0.86, 180, "2F"),
    ("욕조", 0.9, 5.3, 90, "2F"), ("세면대", 1.2, 6.55, 0, "2F"), ("양변기", 2.0, 6.33, 0, "2F"), ("세탁기", 2.75, 6.25, 0, "2F"), ("건조기", 3.55, 6.25, 0, "2F"),
    ("책상", 7.25, 6.35, 0, "2F"), ("책장", 7.3, 5.3, 90, "2F"),
    ("나무", 13.2, 1.5, 40, "1F"), ("나무", -4.6, 8.8, 0, "1F"), ("나무", 13.0, 9.0, 80, "1F"),
]
for item, x, y, rot, level in FURNITURE:
    item, _, size = item.partition(":")
    add("library.place", item=item, at=[x, y], rotation_deg=rot, level=level, **({"type": size} if size else {}))

with open("house.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(" " + json.dumps(o, ensure_ascii=False) for o in ops) + "\n]\n")
