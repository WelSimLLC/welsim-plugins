"""Parametric study: thickness x modulus -> displacement, parallel headless.

The GUI stays interactive while 18 cases run on the engine pool; the failed
combo (if any) only marks its row. Docs: docs/sweeps.md
"""
import welsim


@welsim.menu("Thickness Study", group="Tools")
def study():
    p = welsim.current_project()
    table = welsim.sweep(
        params={"thickness": [1, 2, 3, 4, 5, 6],
                "E": [70e3, 100e3, 200e3]},
        targets=["Maximum Displacement"],
        workers=4,
        base=p.objects(name="Beam") or None,      # pin the object; else selection
    )
    table.save_csv("thickness_study.csv")
    table.plot(x="thickness", y="Maximum Displacement", hue="E")
    bad = table.rows and len(table.filter(error=None).rows) != len(table.rows)
    welsim.info("study done" + (" (some cases failed — see error column)" if bad else ""))
