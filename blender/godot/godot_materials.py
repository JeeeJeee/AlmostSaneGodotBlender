import bpy
from .. import sge_statics
from . import godot_helpers


def register():
    for t in classRefs:
        try:
            bpy.utils.register_class(t)
        except ValueError:
            bpy.utils.unregister_class(t)
            bpy.utils.register_class(t)
    register_attribs()


def unregister():
    unregister_attribs()
    for t in reversed(classRefs):
        try:
            bpy.utils.unregister_class(t)
        except ValueError:
            pass
    godot_helpers.clear_material_previews()


def get_material_enum(obj: bpy.types.Object):
    # the stored res:// path maps to the item's value, the int itself is never stored, the list can change.
    # A path that isn't in the manifest reads as None but stays stored, the panel warns about it.
    mat = obj.active_material
    if godot_helpers.is_link_only(mat):
        return 0
    return godot_helpers.material_value_from_path(godot_helpers.get_material_godot_path(mat))


def set_material_enum(obj: bpy.types.Object, value):
    godot_helpers.assign_godot_material(
        obj, godot_helpers.material_path_from_value(value), godot_helpers.get_project_dir())


def get_link_enum(mat: bpy.types.Material):
    if not godot_helpers.is_link_only(mat):
        return 0
    return godot_helpers.material_value_from_path(godot_helpers.get_material_godot_path(mat))


def set_link_enum(mat: bpy.types.Material, value):
    godot_helpers.link_godot_material(mat, godot_helpers.material_path_from_value(value))


def register_attribs():
    # UI only: the value lives in the string custom property SGE_MATERIAL_GODOT_PATH on the material (exported as glTF extra)
    setattr(bpy.types.Object,
            sge_statics.SGE_MATERIAL_GODOT_ENUM,
            bpy.props.EnumProperty(
                name="Godot Material",
                description="Godot material of the active material slot. Picking one puts a preview of it into the slot",
                items=godot_helpers.get_material_items,
                get=get_material_enum,
                set=set_material_enum
            ))
    setattr(bpy.types.Material,
            sge_statics.SGE_MATERIAL_GODOT_LINK_ENUM,
            bpy.props.EnumProperty(
                name="Replace On Import",
                description="Godot material that replaces this material on import. Keeps this material as it is, "
                            "for materials made by other addons (DecalMachine) or plain placeholders",
                items=godot_helpers.get_material_items,
                get=get_link_enum,
                set=set_link_enum
            ))


def unregister_attribs():
    if hasattr(bpy.types.Object, sge_statics.SGE_MATERIAL_GODOT_ENUM):
        delattr(bpy.types.Object, sge_statics.SGE_MATERIAL_GODOT_ENUM)
    if hasattr(bpy.types.Material, sge_statics.SGE_MATERIAL_GODOT_LINK_ENUM):
        delattr(bpy.types.Material, sge_statics.SGE_MATERIAL_GODOT_LINK_ENUM)


def can_have_materials(obj) -> bool:
    return obj is not None and obj.library is None and hasattr(obj.data, "materials")


def draw_material_picker(layout, context):
    """Godot material picker for the active object's active material slot."""
    godot_helpers.ensure_project_loaded()
    godot_helpers.ensure_materials_loaded()

    row = layout.row(align=True)
    if not godot_helpers.get_project_dir(context):
        row.label(text='Set the godot project in the addon preferences', icon='ERROR')
        return
    if godot_helpers.MATERIAL_STATUS:
        row.label(text=godot_helpers.MATERIAL_STATUS, icon='ERROR')
    else:
        row.label(text=f'{len(godot_helpers.MATERIALS)} godot material(s)', icon='INFO')
    row.operator(sge_statics.SGE_ID_REFRESH_GODOT_MATERIALS, icon='FILE_REFRESH', text="")

    obj = context.object
    if not can_have_materials(obj):
        layout.label(text='Select an object that can have materials')
        return
    if not godot_helpers.MATERIALS:
        return

    mat = obj.active_material
    slot = f'slot {obj.active_material_index + 1}' if obj.material_slots else 'new slot'
    layout.label(text=f'{obj.name}, {slot}: {mat.name if mat else "no material"}', icon='MATERIAL')

    layout.template_icon_view(obj, sge_statics.SGE_MATERIAL_GODOT_ENUM, show_labels=True, scale=6.0, scale_popup=5.0)
    row = layout.row(align=True)
    row.prop(obj, sge_statics.SGE_MATERIAL_GODOT_ENUM, text='')
    row.operator(sge_statics.SGE_ID_SEARCH_GODOT_MATERIAL, icon='VIEWZOOM', text="")

    if mat and mat.library is None:
        col = layout.column(align=True)
        col.label(text='Replace on import (keeps this material):')
        row = col.row(align=True)
        row.prop(mat, sge_statics.SGE_MATERIAL_GODOT_LINK_ENUM, text='')
        row.operator(sge_statics.SGE_ID_SEARCH_GODOT_MATERIAL, icon='VIEWZOOM', text="").link_only = True

    stored = godot_helpers.get_material_godot_path(mat)
    problem = godot_helpers.material_problem(stored)
    if problem:
        col = layout.column(align=True)
        col.label(text='Godot material not found:', icon='ERROR')
        col.label(text=stored)
    elif stored:
        layout.label(text=('Linked: ' if godot_helpers.is_link_only(mat) else 'Preview: ') + stored)


class SGE_PT_GodotMaterialSidebarPanel(bpy.types.Panel):
    bl_label = "Material"
    bl_idname = "SGE_PT_godot_material"
    bl_parent_id = "SGE_PT_godot"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = sge_statics.SGE_ADDON_CATEGORY

    def draw(self, context):
        draw_material_picker(self.layout, context)


class SGE_PT_GodotMaterialPropertiesPanel(bpy.types.Panel):
    bl_label = "Godot Material"
    bl_idname = "SGE_PT_godot_material_properties"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'material'

    @classmethod
    def poll(cls, context):
        return can_have_materials(context.object)

    def draw(self, context):
        draw_material_picker(self.layout, context)


class SGE_OT_RefreshGodotMaterials(bpy.types.Operator):
    bl_idname = sge_statics.SGE_ID_REFRESH_GODOT_MATERIALS
    bl_label = 'Refresh Godot Materials'
    bl_description = 'Reload the godot material list and thumbnails and rebuild the preview materials from it'
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        project_dir = godot_helpers.get_project_dir(context)
        if not project_dir:
            self.report({'ERROR'}, 'No valid godot project path is set in the addon preferences')
            return {'CANCELLED'}

        godot_helpers.ensure_materials_loaded(force=True)
        if godot_helpers.MATERIAL_STATUS:
            self.report({'WARNING'}, godot_helpers.MATERIAL_STATUS)
            return {'FINISHED'}

        rebuilt = godot_helpers.rebuild_preview_materials(project_dir)
        self.report({'INFO'}, f'Found {len(godot_helpers.MATERIALS)} godot material(s), rebuilt {rebuilt} preview(s)')
        return {'FINISHED'}


class SGE_OT_SearchGodotMaterial(bpy.types.Operator):
    bl_idname = sge_statics.SGE_ID_SEARCH_GODOT_MATERIAL
    bl_label = 'Search Godot Material'
    bl_description = 'Search the godot materials by name and put the picked one into the active material slot'
    bl_options = {'REGISTER', 'UNDO'}
    bl_property = 'material'

    material: bpy.props.EnumProperty(items=godot_helpers.get_material_items)  # type: ignore
    # link the active material to the picked one instead of swapping in its preview
    link_only: bpy.props.BoolProperty(default=False, options={'SKIP_SAVE'})  # type: ignore

    @classmethod
    def description(cls, context, properties):
        if properties.link_only:
            return 'Search the godot materials by name and link the active material to the picked one, keeping its nodes'
        return cls.bl_description

    @classmethod
    def poll(cls, context):
        return can_have_materials(context.object)

    def invoke(self, context, event):
        context.window_manager.invoke_search_popup(self)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        res_path = '' if self.material == godot_helpers.MATERIAL_NONE else self.material
        if self.link_only:
            mat = context.object.active_material
            if not mat or mat.library is not None:
                self.report({'ERROR'}, 'The active slot has no local material to link')
                return {'CANCELLED'}
            godot_helpers.link_godot_material(mat, res_path)
            return {'FINISHED'}
        godot_helpers.assign_godot_material(context.object, res_path, godot_helpers.get_project_dir(context))
        return {'FINISHED'}


classRefs = [
    SGE_PT_GodotMaterialSidebarPanel,
    SGE_PT_GodotMaterialPropertiesPanel,
    SGE_OT_RefreshGodotMaterials,
    SGE_OT_SearchGodotMaterial,
]
