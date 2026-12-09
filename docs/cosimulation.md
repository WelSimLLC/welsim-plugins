# Co-simulation — WELSIM ⇄ your in-house code

The everyday ask: *"WELSIM solves field A; our in-house code solves field B; the two must iterate to convergence — triggered from a WELSIM menu button."* That is one function with `coupling.loop` as its skeleton, ~30 lines. Real example with two solvers: sample [07](../samples/07_cosim_thermo_struct); pattern for a stubbed solver: sample [08](../samples/08_cosim_external_stub).

## The three channels

| Channel | Direction | When |
|---|---|---|
| **Files** (CSV/VTK) | either | default; per-iteration exchange; debuggable by eye |
| **RPC port** (JSONL) | your code drives WELSIM | your code is the orchestrator — it reads `%LOCALAPPDATA%\Programs\WELSIM\port\welsim-rpc-<pid>.port` and speaks `api.do("…")`. Works today, any language, zero plugin code on your side |
| **Pipe** (experimental P3) | both, step-synced | sub-iteration exchange (every nonlinear step) |

Channel choice is a deployment detail, not an API rewrite: iteration-1 file exchange becomes iteration-2 pipe exchange by changing a few lines inside `loop()`.

## The pattern

```python
from welsim import coupling

def exchange(it):
    coupling.export_field(p.result("Temperature"), "iter/T.csv", on="Face 5")   # W → file
    r = coupling.call_external([SOLVER, "T.csv", "flux.csv"],                    # your code
                               work_dir="iter", timeout=600)
    if r.rc != 0:
        raise RuntimeError(f"solver rc={r.rc}: {r.stderr[:300]}")                # structured fail
    coupling.import_field("iter/flux.csv", as_bc="Heat Flux", on="Face 5")       # file → W
    p.run_solver(stage="structural")                                              # W solves back

res = coupling.loop(exchange, until=coupling.converged("iter/T.csv", tol=1e-4),
                    max_iter=15, under_relax=0.7, show_progress=True)
```

What the framework gives you for free: a progress dock with **Cancel**, convergence tracking (`res.history` = Δ per iteration), **under-relaxation** blending of successive exported fields (0.7 is a sane start for strong coupling), event pumping so WELSIM (and its MCP port!) stays responsive between iterations, and per-iteration artifacts in the study folder you can diff.

**Failures**: your exception or a non-zero `rc` stops the loop *after logging the full envelope* (Plugin Issues + automation log, readable over MCP `report`) — never a silent half-run.

## Export/import formats

- `export_field(result, path, on=None)` — `.csv` (node-id/value) or `.vtk`; `on="Face 5"` restricts to a geometric location (the usual coupling requirement — flux only where the other code needs it).
- `export_mesh(obj_or_project, path)` — VTK/UNV/CSV mesh handoff.
- `import_field(path, as_bc="Heat Flux", on="Face 5")` — creates/updates a real WELSIM boundary-condition object from your CSV; it behaves like any hand-made BC (editable, visible, saved).

## Debugging a co-sim

1. `welsim plugin dev` — change the exchange function, re-run, seconds.
2. `iter/` files after every iteration — diff them by eye or with your own tools.
3. `show_progress=True` — the Δ curve tells you divergence early; raise `under_relax` down (0.7→0.5) or cut the step when it climbs.
4. Cancel mid-run — the loop unwinds cleanly; partial results are logged.

## FAQ

- **Our code is Fortran/C#/MATLAB-compiled.** `call_external` runs any exe; `work_dir` + argv covers deck-style codes, stdin covers the rest; the pipe channel (P3) is for codes that must sync every step. MATLAB: compile to a standalone exe or expose it over its own port and talk RPC↔RPC.
- **Who owns the project?** One side orchestrates. WELSIM-plugin-orchestrated = this page. Your-code-orchestrated = the RPC channel; the plugin side then shrinks to `export_field`/`import_field` helpers or nothing.
- **Both sides run on one machine?** Fine — one interactive RPC pipe; workers (sweeps) never open extra pipes on it.
