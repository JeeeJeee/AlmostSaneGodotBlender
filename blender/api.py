# What extension files can use. Importable from them as `import almost_sane_exporter as ase`, see extensions.py.
#
# An extension file is a python module listed in the godot project setting almost_sane_godot/blender/extensions.
# Everything in it is optional:
#   EXPORT_TYPES = [...]                      ExportTypeBase subclasses added to the object type dropdown
#   def register(): ...                       register bpy classes (e.g. subpanels with bl_parent_id = ase.statics.SGE_PANEL_*) and properties
#   def unregister(): ...                     undo register()
#   def get_export_problems(objects, context) -> list[str]
#                                             checked before every export, objects are all objects being exported.
#                                             Problems are reported as warnings, the export still runs.

from . import sge_statics as statics
from .object.object_export_types import ExportTypeBase, get_export_type_class
from .collisions import collision_utils
from .helpers import sge_utils as utils
from .godot import godot_helpers as godot
