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

The tool behind it is [HyperSeven CAD](https://hypersevenlabs.com/en/cad?s=gh), one app for drawings, 3D modelling and BIM, for macOS and Windows. The app has a command line and an MCP server inside. For Linux there is a build with only those two, without a window.

## Floor plan image to BIM model and IFC

<img src="examples/plan/standing.jpg" width="560" alt="A model with walls, doors and windows standing on the floor plan it was read from">

We drew a test house and gave an agent a picture of its floor plan with one dimension on it, plus the wall height. It built the house at real size in 2 minutes 18 seconds, with all four doors and seven windows where the plan shows them. It could not know about one high window, because the plan does not show it. [What it got, what it wrote, and what it missed](examples/plan).

## One house a day

Since 23 December 2026 an AI builds one small building a day here, shows what went wrong, and fixes it. [House 001](houses/001) had 25 places where one thing ran through another, among them a bed hanging outside the wall. It now has none. [House 002](houses/002) was read from one floor plan printed in 1921 and then compared with the picture of the real house. [House 003](houses/003) is a 19.8 m² studio where the AI tried a clothes drying rack in 1,775 places to see which ones leave you a way to the bed. All houses: [houses/](houses).

<img src="houses/002/img/1-1921-and-now.jpg" width="420" alt="Top: a house in a 1921 catalogue. Bottom: the model an AI built from its floor plan, seen from the same side">

## Give it to your agent

Paste this into Claude Code, Codex or another agent that can run commands on a Mac, Windows or Linux computer:

```text
Read https://hypersevenlabs.com/cad/agents.md first. If it does not open,
read https://dongyoun.github.io/sejong/cad/agents.md instead.
Then model a two-storey house, 10 by 8 metres, with a gable roof.
Give me the IFC, the drawing set and a picture. Ask me before you install anything.
```

Have a floor plan as a picture? Put it in the folder and name one length you know, such as a dimension written on the plan. The app scales the whole picture from that one length.

Working in feet and inches? Say so in the request, for example "32 by 26 feet, dimensions in feet and inches". The drawings then show `32'-0"` and areas in ft². The sheets are on US paper, from Letter to ARCH E, at a scale such as 1/8" = 1'-0". [A 32 by 26 foot cottage](examples/us-house) shows the file and the sheets.

If your agent gets a 403 from our site (Python's built-in `urllib` does), give it [AGENTS.md](AGENTS.md) or https://dongyoun.github.io/sejong/cad/agents.md instead. It is the same guide. Files on our site open at the same path on that copy, for example https://dongyoun.github.io/sejong/examples/cad/plan/plan.png.

## Connect it as a tool

Install the app first: https://hypersevenlabs.com/en/cad?s=gh . On Linux with Node.js 18 or later there is nothing to install: `npx -y hyperseven-cad run house.json -o house.ifc` brings the app from npm and runs it. The lines without Node.js are in [section 1 of the guide](AGENTS.md#1-install).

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

On Linux, use `npx` as the command and `["-y", "hyperseven-cad", "mcp"]` as the arguments, or the path of the unpacked file, for example `/home/you/.local/opt/hyperseven-cad/supercad`. The plugin needs that unpacked file. `npx -y hyperseven-cad install` puts it there, and the plugin finds it by itself.

You can also connect without a terminal: in the app, open the Tools menu and choose **Connect Claude or Codex…**. On Windows, `supercad mcp-config` prints the right path for the lines above.

When the CAD window is open, the agent works in that window. Its changes arrive as purple proposals, and you accept or reject them.

For Korean HWP and HWPX forms, Word, Excel and PowerPoint files, see [hyperseven-office-mcp](https://github.com/dongyoun/hyperseven-office-mcp).

## Glama listing

[![hyperseven-cad MCP server](https://glama.ai/mcp/servers/dongyoun/hyperseven-cad-mcp/badges/score.svg)](https://glama.ai/mcp/servers/dongyoun/hyperseven-cad-mcp)

You can read about this server and its score on [Glama](https://glama.ai/mcp/servers/dongyoun/hyperseven-cad-mcp). It cannot run there, because the server comes with the app and is not part of this repository. Install the app to try it.

## Check the model without our app

[examples/verify.py](examples/verify.py) opens the IFC files with IfcOpenShell, which is a separate open-source library:

```bash
cd examples && uv run --with ifcopenshell python verify.py library/library.ifc house/house.ifc
```

## What to know before you use it

- **The app is closed source.** This repository (guide, plugin, launcher, examples) is MIT. The app has [its own terms](https://hypersevenlabs.com/en/terms).
- **The documents you make are yours.** The terms say so.
- **Building and drawing work offline.** We ran sections 2 and 3 of the guide with the network blocked. No account or API key is needed.
- **What the app sends.** On a day when an AI tool or the command line uses the app, it sends one message per tool: version, operating system, where the app came from, how it was used, the name of the AI tool from a fixed list, and whether it is the first use of that day, week or month. It does not send documents, file names or prompts. To turn this off, create an empty file `.hyperseven/no-count` in the home folder, or set `HYPERSEVEN_NO_COUNT=1`. From version 2027.0.0 the app also reads a small settings file (hypersevenlabs.com/pro.json). The command line and the MCP server read it at most once a day. That request carries nothing about you or your files. Details: https://hypersevenlabs.com/en/privacy
- **The Mac app is signed and notarized by Apple.** The SHA-256 of every download is in [latest-cad.json](https://hypersevenlabs.com/latest-cad.json).
- **On Linux there is no window.** The command line and the MCP server need glibc 2.28 or later. `render` needs a graphics driver, and the guide says which package to install when there is no graphics card.
- **The steps in the guide are run by a machine.** [A workflow](.github/workflows/guide.yml) takes the commands out of the guide and runs them with the published app on Debian 12, Ubuntu 24.04, Rocky Linux 9, macOS and Windows.

Known problems in version 2027.0.0:

- The built-in stair check does not cover round stairs or stairs under a sloped roof.
- `render` needs a graphics device, which some agent sandboxes block. Drawings do not need one.
- DWG export writes 3D elements as meshes. Use IFC when the BIM meaning matters.
- A round hole widened by a cone, or one that breaks through an edge, cannot be changed by value yet.
- In version 1.9.0 and older, areas and volumes measured from IGES files could be wrong. Check any value you used.

These are concept designs. A licensed professional has to check structure and building codes before anyone builds.

## 日本語：間取り図や文章からBIMモデルと図面をつくる

間取り図の画像と寸法を1つ渡すか、建てたい建物を文章で伝えると、AIがBIMモデルをつくり、IFC・DWG・PDFの図面で保存します。上の図書館は、このアプリを初めて使うAIが[ガイド](AGENTS.md)だけを読んで、3分14秒でつくりました。

Claude CodeやCodexに、次の文をそのまま貼り付けてください。

```text
https://hypersevenlabs.com/cad/agents.md を読んでください。開けないときは
https://dongyoun.github.io/sejong/cad/agents.md を読んでください。
間口10メートル、奥行き8メートルの2階建て住宅を切妻屋根でつくってください。
IFCファイルと図面のPDF、画像を1枚ください。インストールする前に、必ず私に確認してください。
```

HyperSeven CADは、図面・3Dモデリング・BIMを1つのアプリで行うCADです。macOSとWindowsで使え、画面は日本語でも表示できます。Linuxでは、画面のないコマンドラインとAI連携だけが使えます。ダウンロード：https://hypersevenlabs.com/ja/cad

## 한국어: 평면도 그림이나 글 한 줄로 BIM 모델과 도면 만들기

평면도 그림 한 장과 치수 하나를 주거나 짓고 싶은 집을 글로 적으면, AI가 BIM 모델을 세우고 IFC, DWG, PDF 도면으로 저장합니다. 위 도서관은 이 앱을 처음 보는 AI가 [안내문](AGENTS.md) 하나만 읽고 3분 14초 만에 지었습니다.

Claude Code나 Codex에 이 글을 붙여 넣으세요.

```text
https://hypersevenlabs.com/cad/agents.md 를 읽어 줘. 안 열리면
https://dongyoun.github.io/sejong/cad/agents.md 를 읽어 줘.
가로 10미터, 세로 8미터인 2층 주택을 박공지붕으로 만들어 줘.
IFC 파일과 도면 PDF, 그림 한 장을 줘. 설치하기 전에는 나에게 먼저 물어봐 줘.
```

평면도로 해 보려면 [평면도 예제](https://hypersevenlabs.com/agents#plan)를 보세요. AI에게 준 그림과 나온 파일을 받을 수 있습니다.

하이퍼세븐 캐드는 도면, 3D 모델링, BIM을 한 앱에서 하는 캐드입니다. 맥과 윈도우에서 씁니다. 리눅스에서는 창 없이 명령줄과 AI 연결만 됩니다. 받는 곳: https://hypersevenlabs.com/cad

---

Made by HyperSeven Labs · hypersevenlabs@gmail.com
