# ====================== BEGIN GPL LICENSE BLOCK ============================
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.	 See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.	 If not, see <http://www.gnu.org/licenses/>.
#  All rights reserved.
#
# ======================= END GPL LICENSE BLOCK =============================

_needs_reload = "bpy" in locals()

from .export import export
from .export import export_utils
from .object import object
from .collisions import collisions
from .godot import godot
from .godot import godot_materials
from . import extensions

# the order here is the order the UI is structured in. extensions last, they add to the others
modules = [object, collisions, export, godot, godot_materials, extensions]

if _needs_reload:
    import importlib
    from . import sge_statics
    from .godot import godot_helpers
    from .object import object_export_types
    from .collisions import collision_utils
    from .helpers import sge_utils
    from . import api
    # shared modules first so the reloaded modules below pick up their changes
    importlib.reload(sge_statics)
    importlib.reload(sge_utils)
    importlib.reload(godot_helpers)
    importlib.reload(collision_utils)
    importlib.reload(object_export_types)
    importlib.reload(api)
    for m in modules:
        importlib.reload(m)

    importlib.reload(export_utils)
        

def register():
    for m in modules:
        m.register()

def unregister():
    for m in reversed(modules):
        m.unregister()