# Floor plan image to BIM model, IFC and drawings

![The model an AI built, standing on the floor plan it was read from](standing.jpg)

A coding agent (Codex, in a new session) got [plan.png](plan.png), [the guide](../../AGENTS.md) and this request:

> plan.png in this folder is a floor plan with one dimension written on it, in millimetres. Build this single-storey house in 3D at its real size: walls 2.7 m high, all doors and windows where the plan shows them, the rooms with their names, a floor slab and a flat roof slab.

It finished in 2 minutes 18 seconds with HyperSeven CAD 1.8.1. Nobody edited the result.

| | In the plan | In the model |
|---|---|---|
| Doors | 4 | 4 |
| Windows | 7 | 7 |
| Wall axes | – | same as the original, to the millimetre |
| Position and width of doors and windows | – | same as the original |

"The original" is [original.json](original.json), a house we drew for this test. The plan is a picture of it. The agent did not see it. Compare it with [house.json](house.json), which the agent wrote. The origin of the agent's file is the outer corner of the house instead of the wall axis, so every coordinate is 0.1 m larger.

## What the picture could not tell

- **The original has eight windows.** The eighth is a small one, 1.5 m above the bathroom floor. A plan is cut at about 1.2 m, so this window is not in the picture, and the agent could not know about it.
- The agent made every window 1.2 m high with a sill at 0.9 m, and said so. In the original, the large living-room window is 1.9 m high with a sill at 0.4 m.

So ask the person about window heights and high windows.

## How far this test goes

The plan is a clean drawing made by our own app, with walls on round numbers. A phone photo of a paper plan is harder. We have not measured that yet.

In the picture above we took the roof off, cut the walls at 2.4 m and laid the plan under them.

Files: [house.sdz](house.sdz) to keep editing in HyperSeven CAD, [house.ifc](house.ifc), and [drawings.pdf](drawings.pdf) with 9 sheets. On 25 December 2026 we made them again from the same [house.json](house.json) with version 1.8.1. The drawings are dimensioned to wall centres, so they show 11,400 mm where the plan shows 11,600 mm from outside to outside.
