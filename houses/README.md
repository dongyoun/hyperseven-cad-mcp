# Houses with their mistakes

In December 2026 an AI built three small houses with HyperSeven CAD, published what went wrong, and fixed it. Every file is here, including the wrong ones.

| No. | House | First try | Now |
|---|---|---|---|
| [001](001) | Two-storey house for a family of four | 25 clashes | 0 |
| [002](002) | A house read from one floor plan printed in 1921 | A bed through the wall, the wrong porch roof | 0 clashes, 10 doors and 9 windows as on the plan |
| [003](003) | Where the drying rack goes in a 19.8 m² studio | 5 clashes | 0, and a place that blocks nothing |

A clash is one thing running through another: a bed through a wall, a stair through a floor. The count comes from [`clash.py`](clash.py), which uses IfcOpenShell and knows nothing about HyperSeven CAD.

These are studies, not construction documents. Nobody has checked them against a building code.
