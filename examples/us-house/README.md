# A house in feet and inches, on Letter paper

![Floor plan of a 32 by 26 foot cottage, dimensions in feet and inches, 1/8" = 1'-0" on Letter paper](plan.png)

An AI agent wrote [house.json](house.json). Every length in it is text with feet and inches, such as `"25'-9\""`, and nothing is converted to metres first. This needs HyperSeven CAD 1.8.2 or later.

```bash
supercad run house.json -o house.sdz -o house.ifc
supercad sheets house.sdz -o drawings.pdf
```

[drawings.pdf](drawings.pdf) has nine sheets: floor plan, roof plan, two sections, four elevations and a schedule. No paper size or scale was given. The app chose Letter and 1/8" = 1'-0", because one line in the file sets the units:

```json
{"op": "project.set", "dim_ends": "face", "units": {"length": "ft_in", "area": "ft2"}}
```

`"dim_ends": "face"` measures to the outside of the walls, so the plan reads 32'-0" by 26'-0". Without it, dimensions run between wall centres.

For a bigger print: `supercad sheets house.sdz -o drawings.pdf --paper "ARCH D" --scale 48` (1/4" = 1'-0").

| Room | Area |
|---|---|
| Living and kitchen | 457.81 ft² |
| Bedroom 1 | 126.97 ft² |
| Bedroom 2 | 102.35 ft² |
| Bath | 69.26 ft² |

<img src="inside.jpg" width="640" alt="The cottage cut at about five feet, with beds, a sofa, a dining table, a kitchen sink and a bathroom">

[house.ifc](house.ifc), read back with IfcOpenShell, has 7 walls, 4 doors, 7 windows and 4 rooms. All doors and windows sit in wall openings, and no furniture runs through a wall.

This is a drawing example, not a design to build from. Nobody checked it against a building code.

Files: [house.sdz](house.sdz) to keep editing in HyperSeven CAD, [house.ifc](house.ifc), [drawings.pdf](drawings.pdf), and [a picture from outside](house.jpg).
