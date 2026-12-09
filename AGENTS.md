# AGENTS.md — contract for AI coding agents authoring WELSIM plugins

You are an AI agent writing a WELSIM plugin. This file is the whole contract.
Read `PLUGIN-AUTHORING.md` when you need detail; `api.json` is the machine-readable
ground truth for every name.

## Ground rules

1. **The API is exactly what `api.json` lists.** Never invent `welsim.*` names;
   never use names from other products or older drafts. If unsure, grep api.json.
2. **Copy the closest sample.** `samples/index.json` maps task phrases to sample
   folders. Each sample runs as-is — one canonical way per task; do not improvise
   alternatives.
3. **Python only, plus optional `plugin.xml`/`plugin.json` manifest.** There is no
   C++ SDK, no Qt/PySide, no build step. If a task seems to need them, it doesn't.
4. **One file is a complete plugin** (Tier 1). Add a manifest only for metadata or
   declarative UI.
5. Properties are addressed by **visible label** (`o.write("Length", 5)`), never by
   numeric cell paths or internal attribute names.
6. Commands are the real WELSIM command names (`"Shape_Box"`, `"Fem_MeshGenerate"`,
   `"Std_ViewFitAll"`). Look up unknown ones with `welsim.commands(filter=...)`.

## Before you finish — always, in this order

1. `welsim plugin validate <your-plugin>` → must exit 0. Fix every W-code
   (`api.json → errors`); `did_you_mean` is in the envelope, use it.
2. Install: copy the file/folder into the plugins folder (Windows `%APPDATA%\WELSIM\plugins\`, Linux `~/.config/WELSIM/plugins/`).
3. Live-test over MCP (WELSIM must be running):
   - `command_list {filter:"<your command text>"}` → your action must appear with
     `module=<plugin id>` — that it's there proves the load succeeded.
   - `command_run {name:"<command>"}` → executes it like a user click.
   - `report {tail:50}` → read plugin log lines and any error envelopes (JSON).
4. If any step fails: fix the code, re-validate, re-run. Do not hand back
   a plugin that failed step 1.

## The five failure modes agents actually make

| # | Mistake | Fix |
|---|---|---|
| 1 | Calling `welsim.get_object(...)` / `welsim.get("...")` — doesn't exist | `welsim.objects(name=...)` or `project.find(name)` |
| 2 | Numeric property paths (`"7.1"`) or guessed internal names | visible label via `o.read/write("Label text", v)`; probe with `o.menu(prop, "???")` which returns `{items}` |
| 3 | Doing I/O or solving on the GUI thread inside a tight loop without yielding | use `welsim.coupling.loop(...)` / `welsim.sweep(...)` — they pump events and keep the app (and its MCP port) responsive |
| 4 | Blocking the one RPC pipe | never open a raw socket to the WELSIM port from a plugin; use the façade — it shares the session |
| 5 | Swallowing errors (`except: pass`) | let them surface — errors are structured (W-codes, did_you_mean) and that's how you and the user debug |

## Non-negotiables inherited from WELSIM core

- MCP/RPC protocol is frozen (4 JSONL verbs, port-file). Your plugin is *data*
  visible through it (`command_list`, `api_describe`) — never a protocol change.
- A plugin must never crash the host: long work goes through provided runners
  (they catch, log, and show Plugin Issues); a raised error is fine (it's caught
  and reported); `os._exit`, `sys.exit`, threads at interpreter exit are not.
- Saved projects must round-trip without your plugin installed: custom objects
  persist automatically as namespaced nodes; do not stash data outside
  `welsim.plugin_dir()` or object properties.

## Quick sanity plugin (validate this shape first if you are new)

```python
import welsim

@welsim.menu("Agent Smoke Test", group="Tools")
def smoke():
    p = welsim.current_project()
    welsim.log(f"smoke: project={p.name} objects={len(p.objects())}")

@welsim.on("solved")
def on_solved(ctx):
    welsim.log(f"solved stage={ctx.stage} in {ctx.duration_s:.1f}s")
```

If this validates and its `command_list` entry appears over MCP, anything you
write from here is the same pattern, repeated.
