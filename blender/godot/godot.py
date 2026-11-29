import os
import bpy
from .. import sge_statics
from . import godot_helpers
from .. import extensions


def register():
    for t in classRefs:
        try:
            bpy.utils.register_class(t)
        except ValueError:
            bpy.utils.unregister_class(t)
            bpy.utils.register_class(t)

    # the preferences aren't accessible yet while register() runs, so load the project right after
    bpy.app.timers.register(_load_after_register, first_interval=0.1)


def unregister():
    for t in reversed(classRefs):
        try:
            bpy.utils.unregister_class(t)
        except ValueError:
            pass


def _load_after_register():
    godot_helpers.ensure_project_loaded()
    extensions.reload_all()
    return None  # don't repeat the timer


def _on_project_path_changed(self, context):
    godot_helpers.ensure_project_loaded(force=True)
    extensions.reload_all()


def draw_extension_list(layout):
    row = layout.row(align=True)
    names = ', '.join(os.path.basename(path) for path, _ in extensions.LOADED)
    row.label(text=f'Extensions: {names}' if names else 'Extensions: none', icon='PLUGIN')
    row.operator(sge_statics.SGE_ID_RELOAD_EXTENSIONS, icon='FILE_REFRESH', text="")
    for error in extensions.ERRORS:
        layout.label(text=error, icon='ERROR')


class SGE_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = sge_statics.ADDON_PACKAGE

    # attribute name must match sge_statics.SGE_GODOT_PROJECT_PATH
    sge_godot_project_path: bpy.props.StringProperty(  # type: ignore
        name='Godot project file',
        description='The path to your godot project file (usually called project.godot). Used by every .blend file',
        maxlen=512,
        default='',
        subtype='FILE_PATH',
        update=_on_project_path_changed,
    )

    def draw(self, context):
        layout = self.layout
        row = layout.row(align=True)
        row.prop(self, sge_statics.SGE_GODOT_PROJECT_PATH)
        row.operator(sge_statics.SGE_ID_REFRESH_GODOT_PROJECT, icon='FILE_REFRESH', text="")

        name = godot_helpers.GODOT_PROJECT_NAME
        layout.label(text=f'Loaded project: {name}' if name else 'No godot project loaded', icon='INFO')
        draw_extension_list(layout)


class SGE_PT_GodotPanel(bpy.types.Panel):
    bl_label = "Godot"
    bl_idname = "SGE_PT_godot"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = sge_statics.SGE_ADDON_CATEGORY

    def draw(self, context):
        layout = self.layout

        # cheap after the first attempt, only reads the file when the path changed
        godot_helpers.ensure_project_loaded()

        name = godot_helpers.GODOT_PROJECT_NAME
        ObjectFeedback = 'Godot project: ' + (name if name else 'none (set in addon preferences)')

        box = layout.row().box()
        split_main = box.split(factor=0.75, align=True)
        split_main.label(text=ObjectFeedback, icon='INFO')
        split_right = split_main.split(factor=0.8, align=True)
        split_right.operator(
            sge_statics.SGE_ID_OPEN_GODOT_PREFERENCES,
            icon='PREFERENCES',
            text="Prefs"
        )
        split_right.operator(
            sge_statics.SGE_ID_REFRESH_GODOT_PROJECT,
            icon='FILE_REFRESH',
            text=""
        )

        draw_extension_list(layout)


    class SGE_OT_OpenGodotPreferences(bpy.types.Operator):
        bl_idname = sge_statics.SGE_ID_OPEN_GODOT_PREFERENCES
        bl_label = "Open Addon Preferences"
        bl_description = 'Open the addon preferences to set the godot project file'

        def execute(self, context):
            bpy.ops.preferences.addon_show(module=sge_statics.ADDON_PACKAGE)
            return {'FINISHED'}

    class SGE_OT_RefreshGodotProject(bpy.types.Operator):
        bl_idname = sge_statics.SGE_ID_REFRESH_GODOT_PROJECT
        bl_label = ''
        bl_description = 'Refresh the godot project'

        def execute(self, context):
            path = godot_helpers.get_project_path(context)
            if path and godot_helpers.isGodotProject(path):
                godot_helpers.ensure_project_loaded(force=True)
                godot_helpers.ensure_materials_loaded(force=True)
                extensions.reload_all()
                return {'FINISHED'}

            self.report(
                {'ERROR'},
                'No valid godot project path is set in the addon preferences'
            )
            return {'FINISHED'}

    class SGE_OT_ReloadExtensions(bpy.types.Operator):
        bl_idname = sge_statics.SGE_ID_RELOAD_EXTENSIONS
        bl_label = 'Reload Extensions'
        bl_description = 'Reread the extension list from the godot project and reload the extension files'

        def execute(self, context):
            godot_helpers.ensure_project_loaded(force=True)
            extensions.reload_all()
            if extensions.ERRORS:
                self.report({'WARNING'}, '; '.join(extensions.ERRORS))
            else:
                self.report({'INFO'}, f'Loaded {len(extensions.LOADED)} extension(s)')
            return {'FINISHED'}


classRefs = [
    SGE_AddonPreferences,
    SGE_PT_GodotPanel,
    SGE_PT_GodotPanel.SGE_OT_OpenGodotPreferences,
    SGE_PT_GodotPanel.SGE_OT_RefreshGodotProject,
    SGE_PT_GodotPanel.SGE_OT_ReloadExtensions,
]
