"""Co-sim with any external program that speaks files — WELSIM side.

Partner here is fake_solver.py (ships with this sample), so the whole loop
runs on a clean machine with no real in-house code:
    T.csv -> [fake_solver] -> flux.csv -> BC -> solve -> converge.
Point PARTNER at your real exe and the pattern is production-shaped.
"""
import sys
import welsim
from welsim import coupling

HERE = welsim.plugin_dir()
PARTNER = [sys.executable, "fake_solver.py"]     # cwd is HERE -> script next to data


@welsim.menu("File-Coupled External Sim", group="Tools")
def run():
    p = welsim.current_project()

    def exchange(it):
        coupling.export_field(p.result("Temperature"), f"{HERE}/T.csv", on="Face 5")
        r = coupling.call_external(PARTNER, work_dir=HERE, timeout=120)
        if r.rc != 0:
            raise RuntimeError(f"partner rc={r.rc}: {r.stderr[:300]}")
        coupling.import_field(f"{HERE}/flux.csv", as_bc="Heat Flux", on="Face 5",
                              name="External Flux")
        p.run_solver()

    res = coupling.loop(exchange, until=coupling.converged(f"{HERE}/T.csv", tol=1e-3),
                        max_iter=10, under_relax=0.8)
    welsim.message(f"{res.iterations} iters, converged={res.converged}")
