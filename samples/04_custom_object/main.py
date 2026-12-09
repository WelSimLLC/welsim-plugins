"""A real project-tree object type with typed, unit-aware properties.

Users add it via the tree's Add Object menu ("Coating Thickness").
Properties get Properties-View editors, undo and .fem persistence for free;
generate() gives it a Run button; published results appear under the object
and are harvestable by sweeps.
"""
import welsim

DENSITY = {"Ni": 8908.0, "Cu": 8960.0, "Au": 19300.0}   # kg/m^3


@welsim.object("Coating Thickness", group="Custom")
class Coating:
    region    = welsim.GeometryProperty(scope="Face")
    thickness = welsim.NumberProperty(default=0.25, unit="Length", minimum=0.0)
    material  = welsim.ChoiceProperty(options=["Ni", "Cu", "Au"], default="Ni")

    def generate(self):
        area_m2 = self.region.area            # model units -> m^2 handled by unit system
        mass = area_m2 * (self.thickness / 1000.0) * DENSITY[self.material]
        self.result("Coating Mass", mass)     # scalar row under the object
        welsim.info(f"{self.material}: {mass:.3f} kg")
