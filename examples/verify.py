"""Reads an IFC file with IfcOpenShell and prints what is in it.
Independent of HyperSeven CAD:  uv run --with ifcopenshell python verify.py library/library.ifc"""
import sys
import ifcopenshell
import ifcopenshell.util.element as el

for path in sys.argv[1:]:
    m = ifcopenshell.open(path)
    n = {t: len(m.by_type(t)) for t in ("IfcBuildingStorey", "IfcWall", "IfcSlab", "IfcDoor", "IfcWindow", "IfcStair", "IfcRoof", "IfcSpace")}
    hosted = [e for t in ("IfcDoor", "IfcWindow") for e in m.by_type(t) if e.FillsVoids]
    loose = n["IfcDoor"] + n["IfcWindow"] - len(hosted)
    print(path, m.schema, n)
    print("  doors and windows set in a wall opening:", len(hosted), "not set:", loose)
    for s in m.by_type("IfcSpace"):
        q = el.get_psets(s, qtos_only=True)
        area = next((v for p in q.values() for k, v in p.items() if "Area" in k), None)
        print("  room:", s.LongName or s.Name, round(area, 2) if area else "no area in the file")
