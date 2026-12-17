#category
SGE_ADDON_CATEGORY = 'AlmostSaneGodotExporter'

# root package name of the addon (e.g. "bl_ext.user_default.AlmostSaneGodotExporter"), used as the AddonPreferences bl_idname
ADDON_PACKAGE = __package__

# object properties
SGE_OBJECT_PROPERTIES_EXPANDED = "sge_object_properties_expanded"
SGE_OBJECT_USE_CUSTOM_EXPORT_PATH = 'sge_object_use_per_object_export_path'
SGE_OBJECT_MOVE_TO_ZERO = 'sge_object_move_to_zero'
SGE_OBJECT_ROTATE_TO_ZERO = 'sge_object_rotate_to_zero'

SGE_EXPORT_SETTINGS_EXPANDED = 'sge_export_settings_expanded'
SGE_EXPORT_PROCESS_EXPANDED = 'sge_export_process_expanded'

# the int custom property is what gets exported (glTF extras), the enum is only the UI. Values are ExportTypeBase.enum_id
SGE_OBJECT_GODOT_TYPE_ENUM = 'sge_object_godot_type_enum'

# export filter stuff
SGE_EXPORT_FILTERPROPERTIES_EXPANDED = 'sge_export_filter_properties_expanded'
SGE_EXPORT_FILTER = 'sge_export_filter'
SGE_EXPORT_FILTER_SELECTED_ONLY = 'sge_export_filter_selected_only'
SGE_EXPORT_FILTER_NOFILTER = 'sge_export_filter_no_filter'
SGE_EXPORT_EXPORT_ANIMATIONS = 'sge_export_export_animations'

SGE_EXPORT_PEROBJECT_EXPORT_PATH = 'sge_object_custom_export_path'
SGE_EXPORT_GLOBAL_EXPORT_DIR_PATH = 'sge_export_global_file_path'
SGE_EXPORT_FORMAT_ENUM = 'sge_export_format_enum'
SGE_EXPORT_FORMAT_GLB = 'sge_export_format_glb'
SGE_EXPORT_FORMAT_GLTF = 'sge_export_format_gltf'
SGE_ID_EXPORT_BUTTON = 'sge_object.export_button'
SGE_ID_OPEN_EXPORT_FOLDER = '_sge_scene.open_export_folder_in_explorer'
SGE_ID_SHOW_OBJECTS_TO_EXPORT = 'sge_object.show_assets_to_export'

# export enum
SGE_OBJECT_EXPORT_ENUM = 'sge_object_exportType'
SGE_OBJECT_EXPORT_AUTO = 'sge_object_exportType_auto'
SGE_OBJECT_EXPORT_RECURSIVE = 'sge_object_exportType_recursive'
SGE_OBJECT_EXPORT_NOEXPORT = 'sge_object_exportType_noexport'

# collisions
SGE_OBJECT_IS_COLLIDER = 'sge_object_is_collision_object'
SGE_COLLISION_IS_BOX_COLLIDER = 'sge_object_is_box_collider'
SGE_COLLISION_IS_CONVEX_COLLIDER = 'sge_object_is_convex_collider'
SGE_COLLISION_LAYER_ENUM = 'sge_object_collision_layer_enum'
SGE_COLLISION_MASK_ENUM = 'sge_object_collision_mask_enum'
SGE_ID_TOGGLE_COLLISION_VISIBILITY = 'sge_scene.toggle_collision_visibility'
SGE_ID_COLLISIONS_CONVERT_TO_BOX = 'sge_object.convert_to_box_collision'
SGE_ID_COLLISIONS_CONVERT_TO_CONVEX = 'sge_object.convert_to_convex_collision'

SGE_COLLISION_LAYERS_EXPANDED = 'sge_collision_channels_expanded'
SGE_COLLISION_MASKS_EXPANDED = 'sge_collision_masks_expanded'
SGE_COLLISION_CREATE_EXPANDED = 'sge_collision_create_expanded'

# godot
SGE_GODOT_PROJECT_PATH = 'sge_godot_project_path' # addon preference
SGE_ID_OPEN_GODOT_PREFERENCES = 'sge_scene.open_godot_preferences'
SGE_ID_REFRESH_GODOT_PROJECT = 'sge_scene.refresh_godot_project'

# godot materials: the string custom property on the bpy material is what gets exported (glTF extras), the enum is only the UI
SGE_MATERIAL_GODOT_PATH = 'sge_material_godot_path'
SGE_MATERIAL_GODOT_ENUM = 'sge_object_godot_material_enum' # on the object, picks for its active material slot
# set on a material linked to a godot material without being its preview: its nodes are never rebuilt
SGE_MATERIAL_GODOT_LINK_ONLY = 'sge_material_godot_link_only'
SGE_MATERIAL_GODOT_LINK_ENUM = 'sge_material_godot_link_enum' # on the material, links it without touching the slot or nodes
SGE_ID_REFRESH_GODOT_MATERIALS = 'sge_scene.refresh_godot_materials'
SGE_ID_SEARCH_GODOT_MATERIAL = 'sge_object.search_godot_material'
# written by Godot's Project > Tools > Export Material Previews for Blender, relative to the project dir
SGE_GODOT_PREVIEW_DIR = '.godot/almost_sane_material_previews'
SGE_GODOT_MATERIAL_MANIFEST = 'materials.json'
# manifest entry keys, must match the KEY_* constants in the importer's asgi_material_exporter.gd
MATERIAL_KEY_NAME = 'name'
MATERIAL_KEY_THUMBNAIL = 'thumbnail' # file name in the preview dir, missing if godot made no preview
MATERIAL_KEY_TEXTURE_FILTER = 'texture_filter' # MATERIAL_TEXTURE_FILTER_*, for all textures of the material
MATERIAL_KEY_TEXTURES = 'textures' # list of textures, each with the MATERIAL_TEXTURE_KEY_* keys
MATERIAL_TEXTURE_KEY_PATH = 'path' # res:// path of an image file
MATERIAL_TEXTURE_KEY_COLORSPACE = 'colorspace' # blender colorspace name, 'sRGB' or 'Non-Color'
MATERIAL_TEXTURE_KEY_OUTPUTS = 'outputs' # list of links, each with the MATERIAL_OUTPUT_KEY_* keys
MATERIAL_OUTPUT_KEY_CHANNEL = 'channel' # 'Color', 'R', 'G', 'B' or 'A'
MATERIAL_OUTPUT_KEY_INPUT = 'input' # Principled BSDF input name
MATERIAL_OUTPUT_KEY_NORMAL_MAP = 'normal_map' # true: through a Normal Map node
MATERIAL_TEXTURE_FILTER_NEAREST = 'nearest'
MATERIAL_TEXTURE_FILTER_LINEAR = 'linear'
# project setting listing the res:// paths of the materials godot exports
GODOT_EXPORTED_MATERIALS_SETTING = 'almost_sane_godot/material_previews/exported_materials'

# extensions: project setting listing the res:// paths of python files that add export types, UI and export checks
GODOT_BLENDER_EXTENSIONS_SETTING = 'almost_sane_godot/blender/extensions'
SGE_ID_RELOAD_EXTENSIONS = 'sge_scene.reload_extensions'

# panel ids, extensions can add subpanels to these with bl_parent_id
SGE_PANEL_OBJECT = 'SGE_PT_object'
SGE_PANEL_COLLISIONS = 'SGE_PT_collisions'
SGE_PANEL_EXPORT = 'SGE_PT_export'
SGE_PANEL_GODOT = 'SGE_PT_godot'
