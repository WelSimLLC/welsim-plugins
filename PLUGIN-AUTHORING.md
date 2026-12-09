# WELSIM Plugin Authoring — the complete spec in one file

*If you read exactly one document, read this. Machine-readable twin: [`api.json`](api.json). Longer walkthroughs: [`docs/`](docs).*

---

## 1. What a plugin is

A plugin is **a `.py` file or a folder placed in a plugins folder**. There are two roots, same design on Windows and Linux: **your plugins folder** (writable — where every plugin you install goes; Windows `%APPDATA%\WELSIM\plugins\`, Linux `~/.config/WELSIM/plugins/`) and `<install>/plugins/` (shipped with WELSIM, read-only — first-party adapters such as openEMS; on Linux that directory also holds Qt's own platform plugins, and any folder without a manifest is simply not a plugin). A plugin with the same id in your folder **overrides** the built-in one, so forking a first-party adapter locally is supported. One plugins folder serves every WELSIM version — install once, upgrade freely (Help → Plugin Folder opens the right one on your platform). That's the entire installation mechanism — there is no build, no registration command, no admin rights, no restart required in `plugin dev` mode.

| Tier | Contents | Can do |
|---|---|---|
| 0 | `plugin.xml` **or** `plugin.json` only | menus, toolbar buttons, dock panels (forms), custom object types, template external solvers, import filters — zero code |
| 1 | one `.py` file | everything below: commands, events, computation, sweeps, co-simulation, panels |
| 2 | folder = code + manifest | distribution: name, icon, version, declarative + imperative combined |

Decorators and manifest elements are exact twins (`@welsim.menu` ⇄ `<menu>`), so Python ↔ declarative conversion is mechanical.

## 2. The whole API at a glance

**3 decorators:** `@welsim.menu(text, group=None, toolbar=None, icon=None, shortcut=None)` · `@welsim.on(event)` · `@welsim.object(name, group=None)` (class, with `Property` descriptors + optional `generate()` / `on_changed(prop)`)

**Helpers:** `current_project()` `projects()` `new_project(name)` `open_project(path)` `objects(name?, type?)` `selection()` `run_command(name)` `commands(filter?)` `run_solver(stage?, wait=True)` `result(name)` `message(text, kind='info'|'warn'|'error')` `ask(text, buttons)` `input_text(prompt)` `settings_get/set` `plugin_dir()` `log/info/warn/error(text)` `undo_group(label)` `block_signals()`

**2 big apps:** `welsim.sweep(...)` (§6) · `welsim.coupling.*` (§7)

**Handles** (plain objects, no lifecycle management): `Project` — `name path save() close() objects() find() add_object() import_files() mesh() run_solver() solve_status() result() results() report()` · `Object` — `name label type read() write() menu() children() show() hide() delete()` · `Result` — `name unit values save_csv() as_table() max() min() average() show()` · `SweepTable` — `rows columns save_csv() plot() filter() to_dataframe()`

Everything above is exactly `api.json`; when this prose and `api.json` disagree, `api.json` wins.

## 3. Commands

```python
import welsim

@welsim.menu("Export Report PDF", group="Tools", shortcut="Ctrl+Alt+P")
def export_report():
    p = welsim.current_project()
    ...
```

- The action appears in **Help → Plugins → <your plugin>** and in `group` menus; appears to MCP as a command with `module=<plugin id>` — agents can list and run it.
- Run *existing* WELSIM commands by their real name: `welsim.run_command("Std_ViewFitAll")`. Don't guess names: `welsim.commands(filter="mesh")`.

## 4. Events

```python
@welsim.on("solved")
def export_on_solve(ctx):                 # ctx.project, ctx.stage, ctx.duration_s
    ctx.project.result("Von Mises Stress").save_csv("C:/out/vm.csv")
```

Topics and `ctx` fields: see `api.json → events` (10 topics: `project_opened` `project_closed` `object_added` `object_removed` `property_changed` `solve_started` `solved` `solve_failed` `result_shown` `selection_changed`). Handlers must be quick: heavy work → off via `welsim.coupling.loop`/`welsim.sweep` or a `menu` command the user starts. A raised exception inside a handler is caught, logged as an error envelope, and never stops the app or other handlers.

## 5. Custom objects and panels

```python
@welsim.object("Coating Thickness", group="Custom")
class Coating:
    region    = welsim.GeometryProperty(scope="Face")
    thickness = welsim.NumberProperty(default=0.25, unit="Length")
    material  = welsim.ChoiceProperty(options=["Ni", "Cu", "Au"], default="Ni")

    def generate(self):                 # auto Run button
        mass = estimate_mass(self.region, self.thickness, self.material)
        self.result("Coating Mass", mass)

    def on_changed(self, prop_name):    # optional live reaction
        if prop_name == "thickness": ...
```

- Users add it from the tree's *Add Object* menu; every `Property` gets a Properties-View editor, undo, and `.fem` persistence for free.
- Persistence guarantee: nodes round-trip untouched; with the plugin uninstalled the object is shown inert as *"(plugin not installed)"* — never deleted.

Panels are forms; WELSIM renders them — plugins never write widget code:

```python
welsim.panel("Batch Tools", fields=[
    welsim.Button("Export all plots", on_click=export_all),
    welsim.FilePicker("Output folder", key="out_dir"),
    welsim.Chart("Trend", source="last_sweep")])
# callbacks receive dict(values) of current field values, keyed by `key` or label
```

Field kinds: `Button Text Number Choice FilePicker Table Chart` — closed set, deliberately.

## 6. Parametric sweeps (massive data generation)

```python
table = welsim.sweep(
    params  = {"thickness": [1, 2, 3, 4, 5, 6],        # property LABEL on the
               "E":         [70e3, 100e3, 200e3]},     # selection or base= object
    targets = ["Maximum Displacement", "First Frequency"],
    workers = 4,            # headless off-screen engines (same pool as the webUI)
    save_models = False)    # keep a .fem per case?
table.save_csv("sweep.csv")
table.plot(x="thickness", y="Maximum Displacement", hue="E")
```

- Cases run **parallel headless**; the GUI stays interactive; a failed case is an `error` column on that row — the sweep continues.
- Custom pipelines: decorate any `fn(case) -> dict` with `@welsim.sweep(params=..., targets=..., workers=...)` — you modify/solve/harvest inside `fn`; the decorator runs the matrix.
- Param keys: a bare property **label** (applied to `base=` object or current selection) or dotted `"Object Label.Property"`.
- The interactive session's MCP pipe is never touched by workers — one RPC pipe per machine, always.

## 7. Coupling with in-house code (co-simulation)

Three channels, easiest first:

1. **Files** (default): `coupling.export_field(result, path, on="Face 5")` / `export_mesh` / `import_field(path, as_bc="Heat Flux", on="Face 5")` — CSV/VTK by extension.
2. **Your code drives WELSIM live**: any language speaks the JSONL RPC port-file protocol (`%LOCALAPPDATA%\Programs\WELSIM\port\welsim-rpc-<pid>.port`) — already true today; zero plugin code required on your side beyond reading what we export.
3. **Pipe** (experimental, P3): JSON-lines over a child's stdin/stdout for step-synced exchange.

Orchestration — `coupling.loop` is the iteration skeleton (progress dock, cancel, convergence, under-relaxation):

```python
from welsim import coupling

@welsim.menu("Thermo-Mech Co-Sim", group="Tools")
def co_sim():
    p = welsim.current_project()
    def exchange(it):
        coupling.export_field(p.result("Temperature"), "iter/T.csv", on="Face 5")
        r = coupling.call_external([r"C:\inhouse\map.exe", "T.csv", "flux.csv"],
                                   work_dir="iter", timeout=600)
        if r.rc != 0: raise RuntimeError(f"map.exe rc={r.rc}: {r.stderr[:300]}")
        coupling.import_field("iter/flux.csv", as_bc="Heat Flux", on="Face 5")
        p.run_solver(stage="structural")
    res = coupling.loop(exchange, until=coupling.converged("iter/T.csv", tol=1e-4),
                        max_iter=15, under_relax=0.7)
    welsim.message(f"{res.iterations} iterations, converged={res.converged}")
```

`call_external` accepts an exe or `[exe, *args]`, streams stdout/stderr into the log, returns `{rc, stdout, stderr, timed_out}`. Between iterations the host pumps events — the UI, RPC port, and your Cancel button stay alive.

## 8. Declarative plugins (Tier 0)

`plugin.xml` (or the identical `plugin.json`) — every element is the twin of a decorator:

```xml
<welsim_plugin id="mytools" name="My Tools" version="1.0.0" author="Jane" api_min="1">
  <menu text="Do the Thing" group="Tools" command="do_thing"/>
  <command id="do_thing" handler="main.run_it"/>          <!-- python module.func -->

  <dockpanel title="Batch Tools">
    <field kind="file_picker" label="Output folder" key="out_dir"/>
    <field kind="button" label="Run" command="do_thing"/>
  </dockpanel>

  <object_type name="Coating Thickness" group="Custom">
    <property name="Region"    kind="geometry" scope="Face"/>
    <property name="Thickness" kind="number" default="0.25" unit="Length"/>
  </object_type>

  <solver_adapter name="InHouse Thermo" executable="C:/inhouse/solver.exe"
                  deck_template="template.inp" result_format="csv">
    <mapping result="Temperature" column="T_K" quantity="Temperature"/>
  </solver_adapter>

  <event topic="solved" handler="main.on_solved"/>
</welsim_plugin>
```

JSON twin: same tree as nested objects (`{"welsim_plugin": {"menus": [...]}}`). Unknown keys warn (W006), never fail. The `<solver_adapter>` flavor needs *no code at all*: fill a token deck template from object properties, run the exe, map result columns to quantities.

## 9. Validate, debug, ship

```
welsim plugin validate <path>          # offline: schema, names, events, units → W-codes
welsim plugin dev <path>               # hot reload: save → re-run → seconds
welsim plugin new mytool               # starter folder (= template/)
welsim plugin package mytool           # zip for sharing
```

Errors always arrive as an envelope — `code message file line did_you_mean[] docs` — in the **Plugin Issues** panel and in the automation log (so `report` over MCP shows them). Recovery: **Help → Safe Mode** (all plugins off); repeated crashers auto-disable with a visible entry.

Ship by zipping the folder, or open a pull request adding an entry to `registry/index.json`.

## 10. Dos and don'ts

| Do | Don't |
|---|---|
| Address properties by visible label | numeric cell paths, invented internal names |
| Use `coupling.loop` / `sweep` for anything long | block the GUI thread with your own `while` + `subprocess` |
| Let errors raise (they're caught, structured, reported) | `except: pass` |
| Keep state in object properties or `welsim.plugin_dir()` | temp files in random places, registry, env |
| Look names up (`commands(filter=…)`, api.json, `menu()` items echo) | memorize or guess |
| Keep one obvious way per task | two plugins doing the same job differently |

## 11. Error codes (full list in api.json)

`W001` load failed · `W002` unknown `welsim.*` name · `W003` unknown property label · `W004` unknown event · `W005` manifest invalid · `W006` unknown manifest key (warn) · `W007` solver exe missing · `W008` external timeout · `W009` sweep case failed (continues) · `W010` optional dep missing · `W011` needs newer `api_min`.

## 12. What plugins can never do (by design)

Crash the host · block MCP/RPC · corrupt projects when uninstalled · require compilation · change the automation protocol. These aren't policy; they're architecture — which is exactly why plugins written today keep working on future WELSIM versions.
