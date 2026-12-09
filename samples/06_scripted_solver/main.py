"""Run an in-house solver and show its output inside WELSIM.

Flow: export mesh -> write deck -> call_external -> parse CSV -> publish as a
displayable field (contour) + scalar summary. The declarative <solver_adapter>
covers the templated case with zero code; this scripted form is for custom
decks/parsers. Swap SOLVER for your exe.
"""
import csv
import welsim
from welsim import coupling

SOLVER = r"C:\inhouse\thermo.exe"


@welsim.menu("Run In-House Thermo", group="Tools")
def run():
    p = welsim.current_project()
    work = f"{welsim.plugin_dir()}/thermo"

    coupling.export_mesh(p, f"{work}/mesh.vtk")
    with open(f"{work}/deck.inp", "w") as f:               # custom deck logic lives here
        f.write("MESH mesh.vtk\nQVOL 1e6\nEND\n")

    r = coupling.call_external([SOLVER, "deck.inp"], work_dir=work, timeout=1800)
    if rc_bad(r):
        return

    node_T = {int(a): float(b) for a, b in read_csv(f"{work}/results.csv")}
    obj = p.objects(name="InHouse Thermo") or p.add_object("Fem_ResultObject")
    obj.write("Label", "InHouse Thermo")
    obj.field_result("Steady Temperature", f"{work}/results.csv")   # contour in 3D
    obj.result("Peak Temperature", max(node_T.values()))            # scalar row
    welsim.info(f"peak T = {max(node_T.values()):.1f} K")


def rc_bad(r):
    if r.rc != 0 or r.timed_out:
        welsim.error(f"solver failed rc={r.rc} timeout={r.timed_out}: {r.stderr[:300]}")
        return True
    return False


def read_csv(path):
    with open(path) as f:
        return [(row[0], row[1]) for row in csv.reader(f) if len(row) >= 2]
