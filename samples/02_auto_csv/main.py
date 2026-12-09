"""Auto-export the peak displacement to CSV after every solve.

Shows the event pattern: one decorated function, no registration.
"""
import welsim


@welsim.on("solved")
def export(ctx):
    try:
        r = ctx.project.result("Maximum Displacement")
    except Exception:
        return                      # project has no such quantity — not our business
    out = f"{ctx.project.name}.maxdisp.csv"
    r.save_csv(out)
    welsim.info(f"{r.max():.4g} {r.unit} -> {out}")
