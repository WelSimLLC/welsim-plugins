# Reference

The complete surface lives in machine-readable form — start there, not here:

| Question | Answer |
|---|---|
| Every function, decorator, handle method, field kind, event, manifest element, error code | [`../api.json`](../api.json) (generated from the live registry once the host ships; the frozen draft until then) |
| Prose spec with examples, dos/don'ts, error table | [`../PLUGIN-AUTHORING.md`](../PLUGIN-AUTHORING.md) |
| In-app lookup | Python console: `help(welsim)`; unknown command names: `welsim.commands(filter="mesh")`; unknown combo items: `obj.menu(prop, "???")` echoes `{items}` |
| WELSIM command / object-type names (same names MCP uses) | MCP `command_list` / `api_describe`, or the console calls above |
| RPC port-file protocol your external code can speak directly | WELSIM `mcp/API.md` §2.7 (frozen: 4 JSONL verbs, `api.do("…")` in-process façade) |

## Naming cheat-sheet (the handful that trips people up)

| Thing | Form | Example |
|---|---|---|
| Property access | **visible label** | `o.write("Maximum Step", 0.01)` |
| Combo item pick | visible item text | `o.menu("Scheme", "Curved")` |
| Built-in command | real registry name | `welsim.run_command("Fem_MeshGenerate")` |
| Custom object type id | `<plugin id>::<Type>` | `mytools::Coating Thickness` |
| Plugin data folder | API call, never hardcode | `welsim.plugin_dir()` |
| Result quantity | WELSIM quantity name | `p.result("Von Mises Stress")` |

## Error codes

Defined once in [`../api.json → errors`](../api.json) with `did_you_mean` and doc anchors; surfaced in **Help → Plugin Issues** and in the automation log (MCP `report`).

## Guarantees (what the platform promises your plugin)

1. API surface changes only by **addition**; removed names raise `W002` with the replacement; breaking WELSIM majors require a plugin migration RFC.
2. A plugin cannot crash the host (load/run isolation + auto-disable) or block MCP/RPC (every long-running API pumps events).
3. Projects round-trip without plugins installed; plugin data is namespaced and never silently deleted.
4. Decorators ⇄ manifest remain exact twins.
5. `api.json` stays the single generated source of truth — samples and docs are CI-checked against it.
