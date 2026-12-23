"""Finds things that run into each other in an IFC file: a bed through a wall, a stair through a floor.
Independent of HyperSeven CAD:

    uv run --with "ifcopenshell<0.9" python clash.py 001/first-try/house.ifc 001/house.ifc

The first file is the first try of house 001. It must report clashes; if it reports none, the check itself is broken.
IfcOpenShell 0.9 dropped this kind of test from its default backend, hence the version."""
import sys
import ifcopenshell
import ifcopenshell.geom

DEEP = 0.03  # metres; anything less is a joint, not a mistake


def pick(m, *types):
    return [e for t in types for e in m.by_type(t) if e.Representation]


def clashes(path):
    m = ifcopenshell.open(path)
    st = ifcopenshell.geom.settings()
    st.set("use-world-coords", True)
    it = ifcopenshell.geom.iterator(st, m, 4)
    tree = ifcopenshell.geom.tree()
    count = 0
    if it.initialize():
        while True:
            tree.add_element(it.get())
            count += 1
            if not it.next():
                break
    fixed = pick(m, "IfcWall", "IfcDoor", "IfcWindow")
    stairs = pick(m, "IfcStair", "IfcStairFlight")
    slabs = pick(m, "IfcSlab")
    pieces = pick(m, "IfcFurnishingElement", "IfcFlowTerminal", "IfcElectricAppliance")
    found = {}
    for a, b in ((pieces, fixed), (pieces, stairs), (pieces, pieces), (stairs, fixed), (stairs, slabs)):
        if a and b:
            for c in tree.clash_intersection_many(a, b, tolerance=DEEP, check_all=False):
                p, q = m.by_guid(c.a.get_argument(0)), m.by_guid(c.b.get_argument(0))
                if p != q:
                    found[tuple(sorted((p.id(), q.id())))] = (p, q, tuple(round(x, 2) for x in c.p1))
    print(f"{path}: {count} shapes, {len(pieces)} pieces of furniture, {len(stairs)} stairs, {len(found)} clashes")
    for p, q, at in found.values():
        print(f"  {p.is_a()[3:]} {p.Name} x {q.is_a()[3:]} {q.Name} at {at}")
    return len(found)


results = [clashes(p) for p in sys.argv[1:]]
