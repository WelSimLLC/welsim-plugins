# Cookbook — 15 recipes, one job each

Every recipe is the *whole* plugin. Names come from `api.json`; the same task never has two spellings here. Properties are addressed by **visible label**.

## 1 · Export all plots to a folder

```python
import welsim
from pathlib import Path

@welsim.menu("Export All Plots", group="Tools")
def export_plots(values=None):
    out = Path((values or {}).get("Output folder") or welsim.plugin_dir())
    for i, obj in enumerate(welsim.objects(type="Plot"), 1):
        obj.save(str(out / f"{i:02d}_{obj.label}.png"))
    welsim.info(f"plots -> {out}")
```

## 2 · Rename every object with a project prefix

```python
@welsim.menu("Prefix Object Names", group="Tools")
def prefix():
    p = welsim.current_project()
    with welsim.undo_group("prefix names"):          # one Ctrl+Z undoes it all
        for o in p.objects():
            o.write("Label", f"{p.name}_{o.label}")
```

## 3 · CSV of the shown result when a solve finishes

```python
@welsim.on("solved")
def dump(ctx):
    r = ctx.project.result("Von Mises Stress")
    r.save_csv(f"{ctx.project.name}_vm_iter.csv")
```

## 4 · Warn when a solve took too long

```python
@welsim.on("solved")
def slow(ctx):
    if ctx.duration_s > 3600:
        welsim.warn(f"{ctx.project.name}: solve took {ctx.duration_s/3600:.1f} h")
```

## 5 · Apply one load to every named face

```python
@welsim.menu("Pressure on All 'Wall' Faces", group="Tools")
def walls():
    p = welsim.current_project()
    with welsim.undo_group("wall pressure"):
        bc = p.add_object("Fem_Pressure")
        for o in p.objects(type="Face"):
            if o.label.startswith("Wall"):
                bc.attach(o)
        bc.write("Magnitude", 1.0e5)
```

## 6 · Bulk-edit one property everywhere

```python
@welsim.menu("Set Thickness = 2 mm", group="Tools")
def set_t():
    for o in welsim.objects():
        try: o.write("Thickness", 2.0)      # objects without it: W003, skip
        except Exception: pass
```
*(The one place `try` is idiomatic: intentionally spanning heterogeneous objects.)*

## 7 · Material sweep → CSV

```python
@welsim.menu("Material Sweep", group="Tools")
def mat_sweep():
    t = welsim.sweep(params={"E": [70e3, 100e3, 200e3], "nu": [0.29, 0.33]},
                     targets=["Maximum Displacement"], workers=4)
    t.save_csv("materials.csv")
```

## 8 · Unit-aware bulk setter

```python
@welsim.menu("Set All Forces = 500 lbf", group="Tools")
def forces():
    for o in welsim.objects(type="Force"):
        o.write("Magnitude", (500, "lbf"))   # (value, unit) tuple; stored in model units
```

## 9 · Session stats in a message box

```python
@welsim.menu("Session Stats", group="Tools")
def stats():
    p = welsim.current_project()
    s = p.solve_status()
    welsim.message(f"{p.name}: {len(p.objects())} objects, solved={s['solved']}, "
                   f"results={len(p.results())}")
```

## 10 · Keep a specific result visible after every solve

```python
import json
KEY = "keep_result"

@welsim.menu("Pin Current Result", group="Tools")
def pin():
    welsim.settings_set(KEY, welsim.current_project().results()[0])

@welsim.on("solved")
def re(ctx):
    want = welsim.settings_get(KEY)
    if want and want in ctx.project.results():
        ctx.project.result(want).show()
```

## 11 · Watch one property and mirror it

```python
@welsim.on("property_changed")
def mirror(ctx):
    if ctx.property == "Mesh Size" and ctx.object.type == "Fem::Mesh":
        welsim.info(f"{ctx.object.label}: mesh size {ctx.old} -> {ctx.new}")
```

## 12 · Import a partner's field CSV as a real BC object

```python
@welsim.menu("Import Flux CSV…", group="Tools")
def imp():
    path = welsim.input_text("CSV path")
    obj = welsim.coupling.import_field(path, as_bc="Heat Flux", on="Face 5")
    welsim.info(f"created {obj.label}")
```

## 13 · Fit view after every import

```python
@welsim.on("object_added")
def fit(ctx):
    if ctx.object.type.startswith("Part::"):
        welsim.run_command("Std_ViewFitAll")
```

## 14 · Archive every case deck after a sweep case

```python
@welsim.on("solved")
def archive(ctx):
    tag = ctx.project.name
    if "_case" in tag:
        src = ctx.project.path
        welsim.coupling.call_external(
            ["robocopy", ".", f"archive/{tag}", "*.fem", "*.out"], work_dir=src + "/..")
```

## 15 · Fail loudly when a required object is missing

```python
@welsim.menu("Run Study", group="Tools")
def study():
    p = welsim.current_project()
    try:
        p.find("Fixture")
    except Exception as e:            # W003-style envelope lists close names
        welsim.error(f"Study needs an object named 'Fixture'. {e}")
        return
    p.run_solver()
```

---
Anything longer than these recipes wants the loop/sweep runners — see [cosimulation.md](cosimulation.md), [sweeps.md](sweeps.md). Full names: [reference.md](reference.md) / [`api.json`](../api.json).
