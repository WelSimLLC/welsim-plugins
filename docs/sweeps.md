# Sweeps — massive data from parameter changes

*"Run the model for every thickness from 1–6 mm at three moduli and give me the displacement curves."* With one manifest `<menu>` or a five-line function, WELSIM runs that matrix on a pool of headless engines, writes a CSV, and plots it — while you keep working in the GUI. Live example: sample [09](../samples/09_parametric_sweep); everyday variant: sample [10](../samples/10_material_sweep).

## 90 % of sweeps

```python
import welsim

@welsim.menu("Thickness Study", group="Tools")
def thickness_study():
    table = welsim.sweep(
        params  = {"thickness": [1, 2, 3, 4, 5, 6],       # property LABEL
                   "E":         [70e3, 100e3, 200e3]},    # on selection or base=
        targets = ["Maximum Displacement", "First Frequency"],
        workers = 4,
        save_models = False)
    table.save_csv("thickness_study.csv")
    table.plot(x="thickness", y="Maximum Displacement", hue="E")
```

- `params` keys: a visible **property label** (applied to `welsim.selection()`, or pin the object with `base=p.find("Block")`) or a dotted `"Object Label.Property"`. Values: any list → full cartesian grid.
- `targets`: WELSIM result quantity names harvested per case.
- Returns a `SweepTable`: `rows` (dicts), `save_csv()`, `plot(x=, y=, hue=)`, `filter(**eq)`, `to_dataframe()` (needs optional pandas).

## How it runs

Each case = one headless **off-screen engine** from the same pool that serves the webUI (`WELSIM_KEEP_ALIVE` honored), up to `workers` in parallel. The GUI session you sit in is never blocked and its MCP port is never touched — the one-RPC-pipe rule holds; workers talk to the pool, not to your session's pipe.

Failed cases don't kill the sweep: that row gets an `error` column (e.g. `W009: mesh failed`), the run continues, `table.filter(error=None)` gives you the clean subset.

## Custom pipelines

The matrix runner is reusable around *any* body:

```python
@welsim.sweep(params={"angle": [0, 30, 60, 90]}, targets=["peak"], workers=2)
def oblique_case(case):
    p = welsim.new_project(f"oblique_{case['angle']}")
    p.import_files("inlet.step")
    p.find("Inlet").write("Flow angle", case["angle"])
    p.run_solver()
    return {"peak": p.result("Peak Pressure").max()}     # feeds targets
```

You own modify→solve→harvest; the decorator owns the grid, the pool, cancellation, and the table.

## Long sweeps & etiquette

- Hundreds of cases → set `save_models=True` only when you must reopen cases; each saved `.fem` costs disk and time.
- The progress dock lists every case (running/done/failed) with a global Cancel.
- A sweep is data-generation, not a batch system: for nightly unattended runs use the console runner / MCP externally — plugins complement that, they don't replace it.
- CPU etiquette: `workers` defaults to 1; 4–8 covers most laptops. The pool queues the rest.
