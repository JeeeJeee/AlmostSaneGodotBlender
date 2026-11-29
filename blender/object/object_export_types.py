import bpy
from .. import sge_statics
from ..helpers import sge_utils

# Object types picked in the object panel and exported as the int custom property SGE_OBJECT_GODOT_TYPE_ENUM.
# The importer handles the types here, projects add their own with extension files (see api.py).

class ExportTypeBase:
    label: str = None
    description: str = None
    icon: str = None
    enum_id: int = None # what godot sees, so it must never change. Project types should use 100 and up

    # Called when the object type has been selected by the user. Implementable in subclasses
    # so you can react to changes
    @classmethod
    def on_selected(cls, obj:bpy.types.Object):
        pass

    @classmethod
    def on_deselected(cls, obj:bpy.types.Object):
        pass

    def __init_subclass__(cls):
        super().__init_subclass__()

        required = ["label", "description", "icon", "enum_id"]

        for attr in required:
            if getattr(cls, attr, None) is None:
                raise TypeError(f"{cls.__name__} is missing required attribute: {attr}")

def get_object_export_type(obj : bpy.types.Object):
    return obj.get(sge_statics.SGE_OBJECT_GODOT_TYPE_ENUM, 0)

def set_object_export_type(obj: bpy.types.Object, value):
    # deselect callback
    prev_cls = get_export_type_class(obj)
    if prev_cls:
        prev_cls.on_deselected(obj)

    # change value
    obj[sge_statics.SGE_OBJECT_GODOT_TYPE_ENUM] = value

    # select callback
    cls = get_export_type_class(obj)
    if cls:
        cls.on_selected(obj)
            
def get_export_type_class(obj: bpy.types.Object):
    value = get_object_export_type(obj)
    return export_type_by_id.get(value)

def get_export_type_items(self, context):
    return _items


def add_types(types):
    """Adds extension types. Raises ValueError if an id is taken."""
    for cls in types:
        if not (isinstance(cls, type) and issubclass(cls, ExportTypeBase)):
            raise ValueError(f'{cls!r} in EXPORT_TYPES is not an ExportTypeBase subclass')
        taken = export_type_by_id.get(cls.enum_id)
        if cls.enum_id == 0 or (taken is not None and taken is not cls):
            raise ValueError(f'{cls.__name__} uses enum_id {cls.enum_id}, which ' +
                             ('means None' if cls.enum_id == 0 else f'{taken.__name__} already has'))
    for cls in types:
        if cls not in export_types:
            export_types.append(cls)
    _rebuild()


def remove_types(types):
    for cls in types:
        if cls in export_types and cls not in BASE_TYPES:
            export_types.remove(cls)
    _rebuild()


# Blender garbles labels if dynamic enum items get garbage collected, so they live here and are only replaced
_items = []

def _rebuild():
    global _items
    export_type_by_id.clear()
    export_type_by_id.update({cls.enum_id: cls for cls in export_types})
    items = [("NONE", "None", "No Godot type assigned", "X", 0)]
    for cls in sorted(export_types, key=lambda c: c.enum_id):
        items.append((cls.__name__, cls.label, cls.description, cls.icon, cls.enum_id))
    _items = items

##############
# Base types #
##############

class NavMesh(ExportTypeBase):
    label = 'Nav Mesh'
    description = 'Object is turned into a navmesh in godot'
    icon = 'LATTICE_DATA'
    enum_id = 4

    def GetNavMeshMaterial() -> bpy.types.Material:
        materialName = 'NavMeshMaterial'
        navMeshMat = bpy.data.materials.get(materialName)
        if navMeshMat:
            return navMeshMat
        
        # if we didn't find it we construct it here
        navMeshMat = bpy.data.materials.new(materialName)
        navMeshMat.use_nodes = True

        nt = navMeshMat.node_tree
        nodes = nt.nodes
        links = nt.links
        nodes.clear()

        # Output
        out = nodes.new("ShaderNodeOutputMaterial")
        out.location = (300, 0)

        # Principled BSDF (the "standard BRDF")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 0)

        wireColor = (0.8, 0.8, 0.8, 1.0)
        bsdf.inputs["Base Color"].default_value = wireColor
        bsdf.inputs["Emission Color"].default_value = wireColor
        bsdf.inputs["Emission Strength"].default_value = 2.0

        # Wireframe mask
        wire = nodes.new("ShaderNodeWireframe")
        wire.location = (-200, 0)
        wire.use_pixel_size = True
        wire.inputs["Size"].default_value = 1.0

        # Transparency via Principled alpha
        bsdf.inputs["Alpha"].default_value = 0.3

        # Links
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        links.new(wire.outputs["Fac"], bsdf.inputs["Alpha"])

        # Required for transparency in Eevee
        navMeshMat.blend_method = 'BLEND'

        return navMeshMat
        

    @classmethod
    def on_selected(cls, obj):
        sge_utils.setMaterial(NavMesh.GetNavMeshMaterial(), obj)

    @classmethod
    def on_deselected(cls, obj):
        obj.data.materials.clear()
        obj.active_material_index = 0

class NavMeshGodotGen(ExportTypeBase):
    label = 'Nav Mesh Godot Gen'
    description = 'Object will be turned into a NavMesh in godot (but the mesh generation itself is handled by Godot)'
    icon = 'LATTICE_DATA'
    enum_id = 5

# Types the importer handles
BASE_TYPES = [
    NavMesh,
    NavMeshGodotGen,
]
export_types = list(BASE_TYPES)
export_type_by_id = {}
_rebuild()
