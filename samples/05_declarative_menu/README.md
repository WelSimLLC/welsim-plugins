# 05 · Declarative plugin (zero code for the UI)
`plugin.xml` (and its identical `plugin.json` twin, shown side by side):
menus — including one bound straight to built-in `Std_ViewFitAll` — a dock
panel, a custom object type, an event. Only the two handlers are Python.
Keep exactly ONE manifest format when you ship (the loader warns if it sees both).
Install: copy this folder into `%APPDATA%\WELSIM\<version>\plugins\` (rename main.py -> lab.py).
