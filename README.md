# WELSIM Plugins

Write your own WELSIM features — a menu command, a dock panel, a custom simulation object, an external solver, a co-simulation with your in-house code, a 600-case parameter sweep. **One `.py` file dropped in a folder is a complete plugin.** No build step, no classes you must inherit, nothing to compile.

> **AI agents:** read [`AGENTS.md`](AGENTS.md) — the whole contract in 60 lines. The machine-readable API is [`api.json`](api.json); the single-file authoring spec is [`PLUGIN-AUTHORING.md`](PLUGIN-AUTHORING.md). WELSIM's [MCP server](https://welsim.github.io) drives the live app, so you can write → `validate` → install → run → read errors → fix, entirely on your own.

## Your first plugin in 5 minutes

1. Open the plugins folder: **Help → Plugin Folder** (or `%APPDATA%\WELSIM\<version>\plugins\`).
2. Create `hello.py` inside it:

   ```python
   import welsim

   @welsim.menu("My First Command", group="Tools")
   def hello():
       p = welsim.current_project()
       welsim.message(f"Hello from {p.name} — {len(p.objects())} objects!")
   ```

3. Restart WELSIM (or run `welsim plugin dev` for hot reload). Your command appears under **Tools**. Click it. Done — you wrote a WELSIM plugin.

4. Check any plugin before shipping:

   ```
   welsim plugin validate "%APPDATA%\WELSIM\<version>\plugins\hello.py"
   ```

## Choose your tier

| You want to… | Tier | You need |
|---|---|---|
| Add menus, panels, custom objects, or wrap an external solver | **Tier 0** | only `plugin.xml` **or** `plugin.json` — zero code → [docs/declarative-plugin.md](docs/declarative-plugin.md) |
| Write logic: commands, events, computations, sweeps, co-simulation | **Tier 1** | one `.py` file → [docs/first-plugin.md](docs/first-plugin.md) |
| Share it with colleagues / publish | **Tier 2** | the same folder + manifest → [`template/`](template) |

That's the whole platform. There is **no C++ SDK and no Qt requirement** — by design: nothing to compile means nothing to break between WELSIM versions. Your in-house native code integrates through [files or the MCP/RPC protocol](docs/cosimulation.md), not by linking against us.

## What people actually build

- **Couple WELSIM with in-house code** (multiphysics co-simulation from a menu button) → [docs/cosimulation.md](docs/cosimulation.md), samples [07](samples/07_cosim_thermo_struct), [08](samples/08_cosim_external_stub)
- **Generate massive data from parameter changes** (parallel headless sweeps → CSV + chart) → [docs/sweeps.md](docs/sweeps.md), sample [09](samples/09_parametric_sweep)
- **Everyday automation** — batch export, bulk edits, custom loads, material sweeps → [docs/cookbook.md](docs/cookbook.md), samples [01–06, 10](samples)

## Repo map

```
AGENTS.md              contract for AI coding agents — read first if you are one
PLUGIN-AUTHORING.md    the complete authoring spec in one file (~300 lines)
api.json               machine-readable API: every function, event, element, error
docs/                  first-plugin · declarative-plugin · cosimulation · sweeps · cookbook · reference
samples/               10 runnable plugins (each folder = README + code); index: samples/index.json
template/              starter folder copied by `welsim plugin new mytool`
registry/index.json    community plugin index — add yours by pull request
```

## The plugin folder

| What | Where |
|---|---|
| Your plugins | `%APPDATA%\WELSIM\<version>\plugins\` — one `.py` file or one folder each. `<version>` is the running WELSIM version (e.g. `v34`): each version keeps its own plugins, so an outdated or broken addon can never follow you into a new version — after an upgrade, copy the folders over (or reinstall from the registry) |
| Built-in (first-party) | `<install>\plugins\` — shipped with WELSIM, read-only (e.g. the openEMS adapter). A same-id plugin in *your* folder overrides it |
| Plugin data | `welsim.plugin_dir()` — private writable folder per plugin |
| Broken plugin? | **Help → Safe Mode** starts WELSIM with all plugins off; **Help → Plugin Issues** shows every error with file, line, and a suggested fix |

Plugins load *after* the app, RPC server, and MCP are already up — a broken plugin can never prevent WELSIM from starting, and removing one never deletes its objects from saved projects (they come back inert, labeled *"plugin not installed"*).

## For AI coding agents (Claude Code, Codex, Copilot…)

WELSIM ships an MCP server; the same automation API backs the GUI, headless runs, and plugins. Give your agent this repo plus MCP access and it can author, validate, and live-test plugins autonomously — the loop is documented in [AGENTS.md](AGENTS.md). Config:

```json
{"mcpServers": {"welsim": {"command": "python", "args": ["<welsim-install>/mcp/welsim_mcp_server.py"]}}}
```

## Status & license

The plugin host lands with WELSIM v34+ (phases P0–P3 in the [architecture plan](https://welsim.github.io)). Samples here are written against the frozen draft contract in [`api.json`](api.json) — that file *is* the spec until it switches to being generated from the live registry. MIT © WELSIM.
