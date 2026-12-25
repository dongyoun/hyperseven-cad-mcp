# 003 · Where does the drying rack go in a 19.8 m² studio?

Brief: a one-room flat of 6 pyeong (3.2 × 6.2 m inside) for one person. Put in everything a person needs, open a clothes drying rack, and see where you can still walk.

| Rack beside the bed | Rack in the best place |
|---|---|
| ![The green floor stops at the rack; bed and window are cut off](img/1-rack-beside-the-bed.jpg) | ![The green floor reaches the bed, the desk and the window](img/2-rack-best-place.jpg) |

Green is the floor a person 50 cm wide can reach from the front door.

| | Floor you can walk on | Cut off |
|---|---|---|
| Rack folded away | 9.86 m² | nothing |
| Rack beside the bed | 7.82 m² | the bed and the window |
| Rack in the best place | 9.03 m² | nothing |

The rack covers 0.83 m². Beside the bed it costs 2.04 m² of walking floor.

## How it went

1. `build.py` puts the walls, ten pieces of furniture and the bathroom in place and works out the green floor.
2. `search.py` tries the open rack (0.55 × 1.5 m) at every spot on a 5 cm grid, both ways round. It fits in 1,775 places. In 256 of them you can still get to the sink, washer, fridge, wardrobe, bed, desk and window. In 1,056 you can no longer get to the bed.
3. The best places have one short end against the right wall, across the room, between the fridge and the desk. That leaves 58 cm between the rack and the bed.

## What went wrong in the first try

`first-try/` has 5 clashes. The sink, washer and fridge each stood 1 to 3 cm inside the wall, the washer touched the sink, and the chair touched the desk. The library pieces have taps, hoses and handles that reach past the size you give them. Now there are 0.

The first count also said the bed was reached only from its long side. That was unfair to small rooms, so the foot of the bed counts too.

## How far this goes

This is one room with one set of furniture. In your room the best place will be somewhere else. Change `W`, `D`, `THINGS` and `RACK` in `build.py` and run `search.py` again. Doors of the fridge and the wardrobe are not swung open in the test.

## Rebuild it

```bash
uv run --with shapely python build.py
uv run --with shapely python search.py
supercad run house-best.json -o house-best.sdz -o house-best.ifc
supercad sheets house-best.sdz -o drawings.pdf
uv run --with "ifcopenshell<0.9" python ../clash.py ../001/first-try/house.ifc house-best.ifc
```

`house` has the rack folded away, `house-rack` has it beside the bed, `house-best` has it in the best place. The files starting with `pic` have low walls and the painted floor, for the pictures. Needs HyperSeven CAD 1.8.2 or later (`corner` in `library.place`).

This is a study. Nobody has checked it against a building code.
