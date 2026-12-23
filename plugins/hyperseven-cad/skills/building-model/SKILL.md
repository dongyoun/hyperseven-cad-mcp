---
name: building-model
description: Models buildings with HyperSeven CAD on macOS or Windows. Covers walls, slabs, doors, windows, stairs, roofs and rooms, and output as IFC, DWG, PDF drawing sets and rendered images. Useful when a request asks for a floor plan, a house or building model, BIM or IFC output, or room areas.
---

# Building models with HyperSeven CAD

There are two ways to work. Both use the same ops.

- **MCP tools** (`supercad_run`, `supercad_info`, `supercad_plan_view`, `supercad_render`, `supercad_export`): when the app window is open, changes appear in that window as proposals that the person accepts or rejects.
- **Command line** (`supercad run`): builds a file from JSON without a window. Good for a batch job or when the MCP server is not loaded yet.

The command line is at `/Applications/HyperSeven CAD.app/Contents/MacOS/supercad` on macOS and `%LOCALAPPDATA%\Programs\HyperSeven CAD\supercad.com` on Windows. If neither exists, tell the person the app is not installed and where to get it: https://hypersevenlabs.com/en/cad

## Build a two-storey house

Units are metres and degrees. Plan north is +y. `$3` is the id made by op number 3, counting from 0. `$3.ids.0` is the first id when an op makes several. Walls from `arch.walls.rect` come in the order south, east, north, west, and each wall starts at its counterclockwise corner, so a door `offset` counts from there. `arch.wall.attach` carries walls up to the underside of a pitched roof; without it a gable end stays open. The whole file is applied together: if one op fails, nothing is saved, the exit code is 1, and the message names the op.

Save this as `house.json`:

```json
[
 {"op":"arch.level.create","name":"1F","z":0.0},
 {"op":"arch.level.create","name":"2F","z":3.0},
 {"op":"arch.level.create","name":"RF","z":6.0},

 {"op":"arch.slab.create","outline":[[0,0],[10,0],[10,8],[0,8]],"level":"1F"},
 {"op":"arch.walls.rect","min":[0,0],"max":[10,8],"level":"1F","height":3.0,"thickness":0.2},
 {"op":"arch.wall.create","axis":[[6,0],[6,8]],"level":"1F","height":3.0,"thickness":0.15},
 {"op":"arch.door.place","host":"$4.ids.0","offset":2.0,"width":1.0},
 {"op":"arch.door.place","host":"$5","offset":3.0,"width":0.9},
 {"op":"arch.window.place","host":"$4.ids.1","offset":3.0,"width":1.8,"sill":0.9},
 {"op":"arch.window.place","host":"$4.ids.2","offset":6.0,"width":1.8,"sill":0.9},
 {"op":"arch.stair.create","at":[1.0,2.0],"dir_deg":90,"rise":3.0,"width":1.0,"kind":"straight","level":"1F"},

 {"op":"arch.slab.create","outline":[[0,0],[10,0],[10,8],[0,8]],"holes":[[[0.4,1.8],[1.6,1.8],[1.6,7.0],[0.4,7.0]]],"level":"2F"},
 {"op":"arch.walls.rect","min":[0,0],"max":[10,8],"level":"2F","height":3.0,"thickness":0.2},
 {"op":"arch.wall.create","axis":[[5,0],[5,8]],"level":"2F","height":3.0,"thickness":0.15},
 {"op":"arch.door.place","host":"$13","offset":4.0,"width":0.9},
 {"op":"arch.window.place","host":"$12.ids.0","offset":1.5,"width":1.8,"sill":0.9},
 {"op":"arch.window.place","host":"$12.ids.1","offset":3.0,"width":1.8,"sill":0.9},

 {"op":"arch.roof.create","outline":[[-0.5,-0.5],[10.5,-0.5],[10.5,8.5],[-0.5,8.5]],"kind":"gable","level":"RF"},
 {"op":"arch.wall.attach","ids":["$12.ids.1","$12.ids.3","$13"],"roof":"$17"},

 {"op":"arch.room.auto","level":"1F","at":[4,4],"name":"Living room"},
 {"op":"arch.room.auto","level":"1F","at":[8,4],"name":"Kitchen"},
 {"op":"arch.room.auto","level":"2F","at":[3,4],"name":"Bedroom 1"},
 {"op":"arch.room.auto","level":"2F","at":[8,4],"name":"Bedroom 2"}
]
```

Then run:

```bash
CAD="/Applications/HyperSeven CAD.app/Contents/MacOS/supercad"
"$CAD" run house.json -o house.sdz -o house.ifc -o house.dwg
"$CAD" sheets house.sdz -o house-drawings.pdf
"$CAD" render house.sdz -o house.png
"$CAD" info house.ifc
```

`house.sdz` is the editable source. The person can open it in the app. Change the numbers in `house.json` and run it again to change the house. To add to an existing file, use `--base house.sdz`.

Look at `house.png` and the drawing set before you say the work is done. Read `checks` in the output of `run`: an empty list means the built-in model checks found nothing.

## Find other commands

There are over 300 ops. Common prefixes are `arch.` (walls, stairs, curtain walls, railings, ceilings), `draft.` (2D drawing), `geom.` (solids and surfaces), `element.` (move, copy, set, delete) and `struct.`. This prints the parameters for one prefix:

```bash
CAD="/Applications/HyperSeven CAD.app/Contents/MacOS/supercad"
printf '%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"agent","version":"1"}}}' \
 '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
 '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"supercad_ops_help","arguments":{"prefix":"arch.railing"}}}' \
 | "$CAD" mcp | tail -1
```

Some descriptions and messages are in Korean. The op names, parameter names and error codes are in English.

## Limits to tell the person

- DWG export writes 3D elements as meshes. BIM meaning is kept in IFC and SDZ, not in DWG.
- RVT and RFA files can be opened but not saved.
- Checks report facts about the model. They are not a building code approval.
