# Let an AI agent model a building: IFC, DWG and a drawing set from one request

![A two-storey village library modelled by an AI agent](examples/library/library.jpg)

An AI coding agent (Codex, in a new session) built this library. All it had was [one guide](AGENTS.md) and this request:

> Design a small two-storey village library, about 18 m by 12 m. Ground floor: entrance hall, reading room, children room, toilet. Upper floor: study room, meeting room, staff office.

It took 3 minutes 14 seconds, including the time it spent looking at its own drawings. It found that the stair ran past the hole in the floor above and fixed it. Nobody edited the model. We only rendered the picture above from it, because the agent's sandbox had no graphics device. On 24 December 2026 we made the files below again from the same `library.json` with version 1.8.0, which links all 50 doors and windows to their walls. Version 1.7.3 linked 25 of them.

- [library.json](examples/library/library.json): the input the agent wrote
- [library.ifc](examples/library/library.ifc): the BIM model, with 8 rooms and their areas
- [library.pdf](examples/library/library.pdf): 10 sheets with plans, sections, elevations and schedules
- [library.dwg](examples/library/library.dwg)

![Ground floor plan with dimensions and room areas](examples/library/plan.png)

The tool behind it is [HyperSeven CAD](https://hypersevenlabs.com/en/cad?s=gh), an architecture CAD and BIM app for macOS and Windows. The app has a command line and an MCP server inside.

## One house a day

Since 23 December 2026 an AI builds one small building a day here, shows what went wrong, and fixes it. [House 001](houses/001) had 25 places where one thing ran through another, among them a bed hanging outside the wall. It now has none. [House 002](houses/002) was read from one floor plan printed in 1921 and then compared with the picture of the real house. All houses: [houses/](houses).

<img src="houses/002/img/1-1921-and-now.jpg" width="420" alt="Top: a house in a 1921 catalogue. Bottom: the model an AI built from its floor plan, seen from the same side">

## Give it to your agent

Paste this into Claude Code, Codex or another agent that can run commands on your Mac or Windows computer:

```text
Read https://hypersevenlabs.com/cad/agents.md
and model a two-storey house, 10 by 8 metres, with a gable roof.
Give me the IFC, the drawing set and a picture. Ask me before you install anything.
```

Working in feet and inches? Say so in the request, for example "32 by 26 feet, dimensions in feet and inches". The drawings then show `32'-0"` and areas in ft².

If your agent gets a 403 from our site (Python's built-in `urllib` does), give it [AGENTS.md](AGENTS.md) or https://dongyoun.github.io/sejong/cad/agents.md instead. It is the same guide.

## Connect it as a tool

Install the app first: https://hypersevenlabs.com/en/cad?s=gh

**Claude Code**, as a plugin with a skill (needs Node.js 18 or later):

```bash
claude plugin marketplace add dongyoun/hyperseven-cad-mcp
claude plugin install hyperseven-cad@hyperseven
```

**Only the skill**, for Claude Code, Codex, Cursor and other agents:

```bash
npx skills add dongyoun/hyperseven-cad-mcp
```

**Codex**, on macOS:

```bash
codex mcp add hyperseven-cad -- "/Applications/HyperSeven CAD.app/Contents/MacOS/supercad" mcp
```

**Any MCP client**, on macOS:

```json
{
  "mcpServers": {
    "hyperseven-cad": {
      "command": "/Applications/HyperSeven CAD.app/Contents/MacOS/supercad",
      "args": ["mcp"]
    }
  }
}
```

On Windows, open the AI panel in the app and press the connect button, or run `supercad mcp-config` to see the right path.

When the CAD window is open, the agent works in that window. Its changes arrive as purple proposals, and you accept or reject them.

For Korean HWP and HWPX forms, Word, Excel and PowerPoint files, see [hyperseven-office-mcp](https://github.com/dongyoun/hyperseven-office-mcp).

## Glama listing

[![hyperseven-cad MCP server](https://glama.ai/mcp/servers/dongyoun/hyperseven-cad-mcp/badges/score.svg)](https://glama.ai/mcp/servers/dongyoun/hyperseven-cad-mcp)

You can read about this server and its score on [Glama](https://glama.ai/mcp/servers/dongyoun/hyperseven-cad-mcp). It cannot run there, because the server is inside the desktop app. Install the app to try it.

## Check the model without our app

[examples/verify.py](examples/verify.py) opens the IFC files with IfcOpenShell, which is a separate open-source library:

```bash
cd examples && uv run --with ifcopenshell python verify.py library/library.ifc house/house.ifc
```

## What to know before you use it

- **The app is closed source.** This repository (guide, plugin, launcher, examples) is MIT. The app has [its own terms](https://hypersevenlabs.com/en/terms).
- **The documents you make are yours.** The terms say so.
- **Command-line builds work offline.** We ran sections 2 and 3 of the guide with the network blocked. No account or API key is needed.
- **The Mac app is signed and notarized by Apple.** The SHA-256 of every download is in [latest-cad.json](https://hypersevenlabs.com/latest-cad.json).
- **There is no Linux build**, so cloud agents that run on Linux cannot use it yet.
- **The Windows steps in the guide are not tested by us on a clean computer yet.** Please open an issue if one fails.

Known problems in version 1.8.0:

- The built-in stair check does not cover round stairs or stairs under a sloped roof.
- The op descriptions and the messages in `checks` are in Korean. Drawings come out in English with `SUPERCAD_LANG=en`.
- Drawing sheets are A4 to A0. US Letter, Tabloid and Arch sizes are not available yet.
- `render` needs a graphics device, which some agent sandboxes block. Drawings do not need one.
- DWG export writes 3D elements as meshes. Use IFC when the BIM meaning matters.

These are concept designs. A licensed professional has to check structure and building codes before anyone builds.

## 한국어

AI에게 문장 하나를 주면 건물 모델과 도면이 나옵니다. 위 도서관은 이 앱을 처음 보는 AI가 [안내문](AGENTS.md) 하나만 읽고 3분 14초 만에 지었습니다. 하이퍼세븐 캐드는 맥과 윈도우에서 쓰는 건축 캐드입니다. 받는 곳: https://hypersevenlabs.com/cad

---

Made by HyperSeven Labs · hypersevenlabs@gmail.com
