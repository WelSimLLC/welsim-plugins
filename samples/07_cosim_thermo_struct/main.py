"""Thermo-mechanical co-simulation behind one menu button.

WELSIM (thermal) <-> in-house mapping code, iterated to convergence:
  export T on coupling face -> map.exe -> import flux -> structural solve -> repeat.
Swap MAP_EXE and the stage/quantity names for your pair. Docs: docs/cosimulation.md
"""
import welsim
from welsim import coupling

MAP_EXE = r"C:\inhouse\map.exe"
COUPLING_FACE = "Face 5"


@welsim.menu("Thermo-Mech Co-Sim", group="Tools")
def co_sim():
    p = welsim.current_project()
    work = f"{welsim.plugin_dir()}/co_sim"

    def exchange(it):
        coupling.export_field(p.result("Temperature"), f"{work}/T.csv", on=COUPLING_FACE)
        r = coupling.call_external([MAP_EXE, "T.csv", "flux.csv"],
                                   work_dir=work, timeout=600)
        if r.rc != 0:
            raise RuntimeError(f"map.exe rc={r.rc}: {r.stderr[:300]}")
        coupling.import_field(f"{work}/flux.csv", as_bc="Heat Flux", on=COUPLING_FACE,
                              name="Co-Sim Flux")
        p.run_solver(stage="structural")

    res = coupling.loop(exchange,
                        until=coupling.converged(f"{work}/T.csv", tol=1e-4),
                        max_iter=15, under_relax=0.7, show_progress=True)
    msg = f"co-sim: {res.iterations} iterations, converged={res.converged}"
    (welsim.info if res.converged else welsim.warn)(msg)
