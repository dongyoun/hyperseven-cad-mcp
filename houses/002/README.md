# 002 · A house read from one floor plan printed in 1921

Brief: one picture of a floor plan. Build the house, then compare it with the picture of the real one.

| The plan | The model, same place and scale |
|---|---|
| ![Floor plan from 1921](img/2-plan-1921.jpg) | ![The model seen from above](img/3-plan-now.jpg) |

![Top: the picture in the 1921 catalogue. Bottom: the model from the same side](img/1-1921-and-now.jpg)

## How it went

1. I read the wall positions from the sizes printed on the plan (22'-0" × 29'-0" outside, five rooms and the porch). Two sums leave 14 inches for three walls, so each wall is 4⅔ inches.
2. Doors and windows have no printed sizes. I measured them in pixels. The scan is turned about 0.6 degrees, so `build.py` corrects for that.
3. The ceiling height, 8'-2", comes from the text next to the plan.
4. I saved the first try, and only then opened the picture of the house.

| | On the plan | In the IFC file |
|---|---|---|
| Windows | 9 | 9, all set in a wall |
| Doors | 10 | 10, all set in a wall |
| Living room | 10'-8" × 15'-2" | 161.8 ft² |
| Front bedroom | 10'-2" × 10'-8" | 108.4 ft² |
| Back bedroom | 10'-2" × 9'-7" | 97.4 ft² |
| Bathroom | 6'-8" × 5'-1" | 33.9 ft² |

## What went wrong in the first try

- **A bed stuck out of the back wall again.** A library piece turns around its `at` point. With the back to the east, `at` becomes the upper left corner of the space it takes, not the upper right one. The other bed cut into the wall next to it. `put()` in `build.py` now works the corners out.
- **The porch roof.** A floor plan does not show roofs. I guessed a flat slope; the picture has a gable.
- **The middle pier.** On the plan it looks like the other two. In the picture it stops at waist height and carries flowers.
- **Doors.** The plan does not show which way they open. My first choice sent the kitchen door out over the steps, and two doors in the back bedroom hit each other. I saw both in the drawings.

What the plan alone was enough for: the three windows on the right side, the chimney, the chains on the porch and the round steps.

## Rebuild it

```bash
python3 build.py
supercad run house.json -o house.sdz -o house.ifc
supercad sheets house.sdz -o drawings.pdf --scale 48
uv run --with "ifcopenshell<0.9" python ../clash.py first-try/house.ifc house.ifc
```

One thing I learned: the ridge of a gable roof follows the longest edge of its outline. To turn it, cut the other edges into shorter pieces.

## Still open

- Estimated: window heights, roof slope (6 in 12), the depth of the back landing, colours, door swings, and the whole back side.
- Left out: the basement and its stairs and windows, rafters, gutters, the medicine cabinet.
- Overall dimensions in `drawings.pdf` run between wall centres, so they read 21'-7⅜" instead of 22'-0". Three labels overlap, and the titles are in Korean.
- This is a study. Nobody has checked it against a building code.

## Source

`plan-1921.jpg` and `picture-1921.jpg`: *Honor Bilt Modern Homes*, Sears, Roebuck and Co., 1921, page 23 ("The Olivia"). [Scan at the Internet Archive](https://archive.org/details/HonorBiltModernHomes), marked public domain; [the plan on Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Honor_bilt_modern_homes._(1921)_(14577301088).jpg). We have no connection with the company.
