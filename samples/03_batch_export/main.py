"""A panel with a folder picker, a format choice and a Run button.

Panel fields are plain descriptions; WELSIM renders the dock. Callbacks get
the current field values as a dict keyed by field `key` (defaults to label).
"""
import welsim


def export_plots(values):
    out_dir = values.get("Output folder") or welsim.plugin_dir()
    fmt = values.get("Format", "png")
    n = 0
    for i, plot in enumerate(welsim.objects(type="Plot"), 1):
        plot.save(f"{out_dir}/{i:02d}_{plot.label}.{fmt}")
        n += 1
    welsim.message(f"{n} plots exported to {out_dir}")


@welsim.menu("Batch Export…", group="Tools")
def open_panel():
    welsim.panel("Batch Export", fields=[
        welsim.FilePicker("Output folder", key="Output folder"),
        welsim.Choice("Format", options=["png", "pdf", "svg"], default="png"),
        welsim.Button("Export all plots", on_click=export_plots),
    ])
