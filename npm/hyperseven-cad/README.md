# hyperseven-cad

The command line and MCP server of [HyperSeven CAD](https://hypersevenlabs.com/en/cad), an architecture CAD and BIM app. An AI agent can build a house from a JSON file or from a picture of a floor plan, and save IFC, DWG and a PDF drawing set.

## Linux

```bash
npx -y hyperseven-cad run house.json -o house.sdz -o house.ifc
npx -y hyperseven-cad sheets house.sdz -o house.pdf
```

There is no install step. npm brings the app for your processor (x64 or arm64, about 50 MB) as a package of its own, so it also works on machines that can reach the npm registry and nothing else. It needs glibc 2.28 or later. There is no app window on Linux.

`npx -y hyperseven-cad install` puts the app into `~/.local/opt/hyperseven-cad`, for scripts and MCP clients that need a fixed path.

## macOS and Windows

Install the app first: https://hypersevenlabs.com/en/cad . On Windows, both the installer from that page and the Microsoft Store version (1.8.2 or later) work. This package then finds the app, and the commands above work the same way. If PowerShell answers `running scripts is disabled on this system`, write `npx.cmd` in place of `npx`.

## Connect it to an AI app

```bash
claude mcp add hyperseven-cad "--" npx -y hyperseven-cad mcp
codex mcp add hyperseven-cad "--" npx -y hyperseven-cad mcp
```

Keep the quotes around `--`. PowerShell can drop it otherwise. For other MCP clients:

```json
{ "mcpServers": { "hyperseven-cad": { "command": "npx", "args": ["-y", "hyperseven-cad", "mcp"] } } }
```

## More

- Guide for agents, with a complete example: https://hypersevenlabs.com/cad/agents.md
- `npx -y hyperseven-cad where` prints the path of the app it found.
- Contact: hypersevenlabs@gmail.com

The launcher downloads nothing by itself. Only `install` can, from hypersevenlabs.com and GitHub, and only when npm left the Linux package out. The launcher and HyperSeven CAD are under the Apache License 2.0. One part of the app, supercad-skp, is a separate program under GPL-3.0. Its source is published with each release, and the licence files come with the app. The models are concept designs: a licensed professional has to check structure and building codes.
