"""Named print settings shared by the projects: values only, no CadQuery, slicer or file access.

Status of a value: printed, sliced, calculated or assumed. No value here has been confirmed by a measured print.
The template is templates/CC2-PLA-template.3mf; a profile only holds what overrides it.
"""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

NOZZLE = 0.4                # mm; template
TEMPLATE_LINE_WIDTH = 0.4   # mm; template
BED = 256                   # mm, square; template (printable_area); corner x 246-256, y 0-20 is excluded
PLATE_ROW = 236             # mm, widest row of parts on a plate; assumed
PLATE_GAP = 20              # mm between parts, so their tree supports stay apart; sliced

# Agreed limits: setting name to highest allowed number. Densities are in %, line widths in mm.
# The slicer may store a line width as a percentage; that is a share of the nozzle ("100%" is 0.4 mm).
# Supports are not part of the model, so support_line_width has no limit here.
MAX_SETTINGS = MappingProxyType({
    "sparse_infill_density": 40,
    "skin_infill_density": 40,
    "skeleton_infill_density": 40,
    "wall_loops": 4,
    "top_shell_layers": 4,
    "bottom_shell_layers": 4,
    "line_width": 0.45,
    "initial_layer_line_width": 0.45,
    "outer_wall_line_width": 0.45,
    "inner_wall_line_width": 0.45,
    "top_surface_line_width": 0.45,
    "internal_solid_infill_line_width": 0.45,
    "sparse_infill_line_width": 0.45,
    "skin_infill_line_width": 0.45,
    "skeleton_infill_line_width": 0.45,
    "bridge_line_width": 0.45,
})


@dataclass(frozen=True)
class PrintProfile:
    settings: Mapping[str, str]
    status: str
    source: str

    def __post_init__(self):
        object.__setattr__(self, "settings", MappingProxyType(dict(self.settings)))

    @property
    def line_width(self):
        return float(self.settings.get("line_width", TEMPLATE_LINE_WIDTH))


FIGURE_TREE_SUPPORT = PrintProfile(
    settings={
        "layer_height": "0.16",
        "enable_support": "1",
        "support_type": "tree(auto)",
        "support_top_z_distance": "0.16",      # one layer
        "support_remove_small_overhang": "0",  # otherwise small tips get no support
        "brim_type": "outer_only",
        "brim_width": "4",
    },
    status="sliced",
    source="figure sets, local builds run-20261227-005811-case42 and -veerweg",
)

FLAT_STRONG = PrintProfile(
    settings={
        "layer_height": "0.2",
        "enable_support": "0",
        "wall_loops": "4",
        "line_width": "0.45",
        "outer_wall_line_width": "0.45",
        "inner_wall_line_width": "0.45",
        "sparse_infill_density": "25%",
        "brim_type": "no_brim",
    },
    status="sliced",
    source="earlier clip design, local build run-20261227-120437-eind",
)


@dataclass(frozen=True)
class StlAccuracy:
    tolerance: float  # mm
    angular: float    # rad


STL_DELIVERY = StlAccuracy(0.025, 0.12)   # sliced; shared/export.py, every delivered STL
STL_SKETCH = StlAccuracy(0.04, 0.2)       # assumed; quick shape sketches only
STL_SKETCH_CAR = StlAccuracy(0.05, 0.35)  # assumed; quick sketches of a large, smooth shape only
