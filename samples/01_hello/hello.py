r"""Hello WELSIM — the smallest possible plugin.

Install: copy this file into %APPDATA%\WELSIM\<version>\plugins\ and restart WELSIM
(or `welsim plugin dev hello.py` for hot reload).
Result: Tools > My First Command.
"""
import welsim


@welsim.menu("My First Command", group="Tools")
def hello():
    p = welsim.current_project()
    welsim.message(f"Hello from {p.name} — {len(p.objects())} objects!")
