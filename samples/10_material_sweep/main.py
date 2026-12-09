"""Material sweep driven from a small panel — sweep + panel combined.

Pattern for "let the user pick the ranges, then harvest": panel collects the
matrix, a button runs the sweep, results land in CSV + chart dock.
"""
import welsim


def run_sweep(values):
    e_vals = [float(x) for x in values.get("Moduli (GPa)", "70,100,200").split(",")]
    t = welsim.sweep(params={"E": [v * 1e9 for v in e_vals]},
                     targets=["Maximum Displacement", "First Frequency"],
                     workers=int(values.get("Workers", 4)))
    t.save_csv("material_sweep.csv")
    t.plot(x="E", y="Maximum Displacement")
    welsim.info(f"{len(t.rows)} cases -> material_sweep.csv")


@welsim.menu("Material Sweep…", group="Tools")
def panel():
    welsim.panel("Material Sweep", fields=[
        welsim.Text("Comma-separated moduli (GPa):", value=""),
        welsim.Text("Moduli (GPa)", value="70,100,200"),
        welsim.Number("Workers", default=4, minimum=1),
        welsim.Button("Run sweep", on_click=run_sweep),
    ])
