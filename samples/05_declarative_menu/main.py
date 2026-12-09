"""Handlers referenced by plugin.xml / plugin.json (rename to lab.py to match
the "lab.export_plots" command ids when you ship one or the other format)."""
import welsim


def export_plots(values):
    out = values.get("out_dir") or welsim.plugin_dir()
    fmt = values.get("fmt", "png")
    for i, plot in enumerate(welsim.objects(type="Plot"), 1):
        plot.save(f"{out}/{i:02d}_{plot.label}.{fmt}")
    welsim.info("plots exported")


def on_solved(ctx):
    welsim.info(f"{ctx.project.name} solved in {ctx.duration_s:.1f}s")
