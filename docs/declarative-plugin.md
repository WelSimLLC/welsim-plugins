# Declarative plugins — menus, panels, objects, solvers with zero code

Some addons need no Python at all: a menu entry, a tool panel, a custom object with typed properties, a wrapper around an external solver. Drop one file in the plugins folder — `plugin.xml` or `plugin.json`, identical schema, pick whichever reads better to you.

## A panel of commands

```xml
<welsim_plugin id="lab_tools" name="Lab Tools" version="1.0.0" author="Lab" api_min="1">
  <menu text="Fit All Views"   group="Tools" command="Std_ViewFitAll"/>
  <menu text="Export All Plots" group="Tools" command="lab.export_plots"/>
  <dockpanel title="Lab Tools">
    <field kind="file_picker" label="Output folder" key="out_dir"/>
    <field kind="choice"      label="Format"        options="png,pdf,svg" key="fmt"/>
    <field kind="button"      label="Export all plots" command="lab.export_plots"/>
  </dockpanel>
</welsim_plugin>
```

Note the first `<menu>`: a declarative plugin can bind a menu entry straight to a **built-in command** (`Std_ViewFitAll`) — no handler at all. `command="lab.export_plots"` names a handler that either lives in a `lab.py` sitting next to the manifest (`def export_plots(values)` — `values` carries the panel fields), or is a built-in verb.

The same manifest as JSON:

```json
{ "welsim_plugin": {
    "id": "lab_tools", "name": "Lab Tools", "version": "1.0.0", "api_min": 1,
    "menus": [
      { "text": "Fit All Views",    "group": "Tools", "command": "Std_ViewFitAll" },
      { "text": "Export All Plots", "group": "Tools", "command": "lab.export_plots" }
    ],
    "dockpanels": [ { "title": "Lab Tools", "fields": [
      { "kind": "file_picker", "label": "Output folder", "key": "out_dir" },
      { "kind": "choice", "label": "Format", "options": ["png","pdf","svg"], "key": "fmt" },
      { "kind": "button", "label": "Export all plots", "command": "lab.export_plots" }
    ] } ] } }
```

## A custom object, fully declarative

```xml
<object_type name="Test Specimen" group="Custom">
  <property name="Specimen" kind="geometry" scope="Body"/>
  <property name="Load (N)" kind="number"   default="100" unit="Force" minimum="0"/>
  <property name="Cycles"   kind="int"      default="1000"/>
  <property name="Mode"     kind="choice"   options="displacement,force"/>
</object_type>
```

Users get: an *Add Object* entry, a tree node, a Properties-View with real editors (spinners with unit tracking, combo, geometry picker), undo, and `.fem` persistence. Without a single line of Python it's already a structured data holder for your lab's workflow. Add a `main.py` with a `generate(values)` function later if you want computation — the Run button appears when the handler exists.

## Wrapping an external solver with zero code

```xml
<solver_adapter name="InHouse Thermo"
                executable="C:/inhouse/thermo.exe"
                deck_template="template.inp"
                result_format="csv">
  <mapping result="Steady Temperature" column="T_K" quantity="Temperature"/>
</solver_adapter>
```

Flow WELSIM runs for you: fill `template.inp` tokens (`{Load (N)}` style) from the object's properties → run the executable in the study folder → parse the CSV columns you mapped into WELSIM result quantities → normal solve monitoring, normal Solution View. This covers a huge share of "our code must run inside WELSIM" requests without writing anything. When the deck or parser is custom, graduate to the scripted adapter (sample [06](../samples/06_scripted_solver)).

## Reference card

| Element | Twin of | Notes |
|---|---|---|
| `<menu>` | `@welsim.menu` | can target built-in commands directly |
| `<command id handler>` | — | `handler="module.func"` or built-in verb |
| `<dockpanel>` + `<field kind=…>` | `welsim.panel` | kinds: button text number choice file_picker table chart |
| `<object_type>` + `<property kind=…>` | `@welsim.object` | kinds: number int text bool choice file geometry |
| `<event topic handler>` | `@welsim.on` | topics in api.json |
| `<solver_adapter>` + `<mapping>` | scripted adapter | token template + column map |
| `<import_filter extension handler>` | — | adds File→Import entries |
| `<activate on>` | — | `first_use` (default, lazy) or `startup` |

Unknown keys **warn (W006) and continue** — future keys never break old plugins, old keys never break new WELSIM.

Run `welsim plugin validate` on the folder; both formats are checked against the same schema.
