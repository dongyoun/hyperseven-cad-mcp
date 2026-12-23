# 001 · A two-storey house for a family of four

Brief: "a two-storey house for a family of four." 9.25 × 7.45 m outside, gable roof, garden to the south, street to the north.

| First try | Fixed |
|---|---|
| ![A bed hanging outside the wall](img/1-first-try-bed.jpg) | ![The finished house](img/5-fixed.jpg) |
| ![A sink, a bathtub and a washing machine outside the back wall](img/2-first-try-back.jpg) | ![The upper floor with the roof removed](img/4-upper-floor.jpg) |

## What went wrong

- **Furniture outside the walls.** I took the insertion point of a library piece for its centre. It is the front left corner. A bed, a bathtub, a washing machine and the kitchen sink went through the outside wall.
- **The stair ran through the toilet.** A `"u"` stair turns left. I started it on the wrong side of the hole, so the upper flight went up inside the toilet and into the floor above.
- **The stair landing came out of the north wall** by 5 cm. I moved the upper hall 30 cm to make room.

`supercad run` reported no problems for the first try. Its checks do not cover these cases yet. I saw the bed in a render, the stair in the floor plan, and counted the rest with [`clash.py`](../clash.py): 25 before, 0 after.

## Rebuild it

```bash
python3 build.py
supercad run house.json -o house.sdz -o house.ifc
supercad sheets house.sdz -o drawings.pdf
uv run --with "ifcopenshell<0.9" python ../clash.py first-try/house.ifc house.ifc
```

Files: `house.sdz` (HyperSeven CAD), `house.ifc` (IFC4), `drawings.pdf`, `house.json` (the commands), `build.py` (writes the commands), `first-try/` (the wrong one).

## Still open

- The ground slab stops at the middle of the outside walls, so the walls overhang it by 12.5 cm. It sits 2 cm above the lawn, and the deck floats 12 cm above it.
- The drawing titles are in Korean.
- Upper walls are attached to the roof. In the IFC their doors and windows have geometry but no link to the wall.
