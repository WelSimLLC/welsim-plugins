"""mytool — one-line description of what this does.

Rename this folder (or the file) to your tool name. Decorators register on
load; users find the command under its `group` menu. Validate before shipping:
    welsim plugin validate <this folder>
"""
import welsim


@welsim.menu("My Tool", group="Tools")
def run():
    p = welsim.current_project()
    welsim.message(f"mytool ran on {p.name}")


# Optional: react to events — see PLUGIN-AUTHORING.md §4
# @welsim.on("solved")
# def on_solved(ctx): ...
