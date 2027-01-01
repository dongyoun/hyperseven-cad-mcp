# HyperSeven CAD plugin

This plugin connects Claude to HyperSeven CAD, one app for drawings, 3D modelling and BIM on macOS and Windows, with a command line for Linux. Claude can then build and edit a real building model: walls, slabs, doors, windows, stairs, roofs and rooms. It can read back room areas and quantities, and save IFC, DWG or a PDF drawing set.

## What you need

- HyperSeven CAD on this computer. Get it at https://hypersevenlabs.com/en/cad . On Linux, `npx -y hyperseven-cad install` puts it into `~/.local/opt/hyperseven-cad`. If it is in another folder, set `HYPERSEVEN_CAD` to the path of the `supercad` file
- Node.js 18 or later, which starts the connection

## Install

```
/plugin install hyperseven-cad --marketplace dongyoun/hyperseven-cad-mcp
```

## What it runs

`scripts/launch.mjs` looks for the app in its usual install folder and starts the MCP server that is built into the app. The script downloads nothing and sends nothing. If the app is missing, it says where to get it. The app itself sends one short message a day per AI tool to say that it was used, without documents, file names or prompts. An empty file `.hyperseven/no-count` in your home folder or `HYPERSEVEN_NO_COUNT=1` turns that off. From version 2027.0.0 the app also reads a small settings file (hypersevenlabs.com/pro.json). The command line and the MCP server read it at most once a day. That request carries nothing about you or your files.

The MCP server runs on your computer. It reads and writes the CAD files you ask Claude to work on. It needs no sign-in and no API key. When the CAD window is open, Claude works in that window. Its changes appear as purple proposals, and you accept or reject them.

## Try it

- "Model a two-storey house, 10 by 8 metres, and save it as IFC."
- "Build the house in plan.png. The bottom wall is 11.6 m long."
- "Open plan.dwg and tell me the area of each room."
- "Add a window to the north wall of the kitchen and show me the plan."

## Licence

The files in this plugin are under the MIT licence. The HyperSeven CAD app is a separate product with its own terms. Privacy: https://hypersevenlabs.com/en/privacy
