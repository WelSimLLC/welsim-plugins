# Your first plugin — the full walkthrough

Goal: by the end you have a menu command, an automatic CSV export on every solve, and the habit of validating. Total time: ~20 minutes. Only prerequisite: basic Python (functions, indentation, f-strings).

> **What runs today (P0).** The current WELSIM plugin host executes: single-file
> `<name>.py` or folder plugins (`plugin.json` + `main.py`), the decorators
> `@welsim.menu(text)` and `@welsim.on("startup")`, and `ctx.call(method, args)` —
> one round-trip into the live GUI per call (every method in the
> [API reference](reference.md) section 2 table). Handlers take a `ctx` argument.
> The rest of this walkthrough (`welsim.current_project()`, `welsim.message`,
> `welsim plugin validate`) is the frozen P1 contract and not live yet.
> The smallest plugin that works **right now** — save as `hello.py` in the folder
> below, it appears under **Plugins** and its `print()` output is readable via
> the `plugin_status` verb's `log_tail`:
>
> ```python
> from welsim import menu
>
> @menu("My First Command")
> def hello(ctx):
>     info = ctx.call("describe_api", {})
>     print("WELSIM answered with", info.get("method_count"), "methods")
> ```

## 0 · Find your plugin folder

**Plugins → Plugin Folder** opens the plugins folder — Windows: `%APPDATA%\WELSIM\plugins\` in Explorer; Linux: `~/.config/WELSIM/plugins/` in your file manager. Everything below happens in there. (Prefer the CLI? `cd %APPDATA%\WELSIM\plugins` on Windows, `cd ~/.config/WELSIM/plugins` on Linux.)

## 1 · One file, one command

Create `hello.py`:

```python
import welsim

@welsim.menu("My First Command", group="Tools")
def hello():
    p = welsim.current_project()
    welsim.message(f"Hello from {p.name} — {len(p.objects())} objects!")
```

Restart WELSIM once (new plugins load at start; later, `welsim plugin dev` removes even this restart). Open **Tools** — *My First Command* is there. Click → a message box. That worked because `@welsim.menu` registered the function with the same command registry every toolbar button and the MCP server use — your command is now *a WELSIM command*.

## 2 · React to events

Create `auto_csv.py`:

```python
import welsim

@welsim.on("solved")
def export(ctx):
    r = ctx.project.result("Maximum Displacement")
    r.save_csv(ctx.project.path + ".maxdisp.csv")
    welsim.info(f"CSV written: {r.max():.4g} {r.unit}")
```

Solve any project. Every `solved` fires your function with a `ctx` whose `.project` is a live handle — no setup, no registration, no config file. If the quantity name is wrong you'll get `W003 unknown property` with *did-you-mean candidates* in Plugin Issues — the error teaches you the right name instead of stack-tracing.

## 3 · Validate before you call it done

```
welsim plugin validate "%APPDATA%\WELSIM\plugins\auto_csv.py"
# Linux: welsim plugin validate ~/.config/WELSIM/plugins/auto_csv.py
```

Checks names against `api.json`, parses your file, checks event topics — offline, in a blink. Exit 0 means humans *and* AI reviewers can trust it. (Agents: the same command is your compiler — see [../AGENTS.md](../AGENTS.md).)

## 4 · Develop at full speed

```
welsim plugin dev "%APPDATA%\WELSIM\plugins\mytool.py"
# Linux: welsim plugin dev ~/.config/WELSIM/plugins/mytool.py
```

File-watch hot reload: edit → save → click the menu again. No restart, no build (there was never one).

## 5 · What's next

- A panel with buttons/pickers, no UI code → [declarative-plugin.md](declarative-plugin.md) or `welsim.panel(...)`
- Data on every parameter combo → [sweeps.md](sweeps.md)
- Your in-house solver in the loop → [cosimulation.md](cosimulation.md)
- 15 paste-ready recipes → [cookbook.md](cookbook.md)

## Troubleshooting

| Symptom | Fix |
|---|---|
| Command not in menu | `welsim plugin validate` the file; check **Help → Plugin Issues**; did WELSIM reload it (`plugin dev`)? |
| WELSIM misbehaves since a plugin | **Help → Safe Mode**, re-enable plugins one by one from Preferences |
| Forgot an API name | `help(welsim)` in the Python console, or `api.json`, or [reference.md](reference.md) |
