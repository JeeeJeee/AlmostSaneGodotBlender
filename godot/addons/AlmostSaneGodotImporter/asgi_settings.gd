@tool
class_name AsgiSettings
extends RefCounted
## Project settings of the AlmostSaneGodotImporter, see [method register].

## Scripts of [GLTFDocumentExtension]s (GDScript or C#) that run after the importer, in list order.
## They see the nodes the importer made, tagged with [constant AsgiGltfExtension.META_EXTRAS] and
## [constant AsgiGltfExtension.META_TYPE]. Scripts must be @tool / [Tool].
const EXTENSIONS := "almost_sane_godot/import/extensions"
## res:// paths of the materials the Blender exporter can pick from.
const EXPORTED_MATERIALS := "almost_sane_godot/material_previews/exported_materials"
## [AsgiBlenderMaterialRule] files telling the preview export which ShaderMaterial textures feed which Blender inputs.
const MATERIAL_RULES := "almost_sane_godot/material_previews/material_rules"
## Python files the Blender exporter loads to add object types, UI and export checks. Only read by the exporter,
## it parses this line out of project.godot.
const BLENDER_EXTENSIONS := "almost_sane_godot/blender/extensions"

## Where the material previews and their manifest are written. The Blender exporter reads them from here.
const PREVIEW_DIR := "res://.godot/almost_sane_material_previews"
const MANIFEST_FILE := "materials.json"


static func register() -> void:
	# FILE_PATH, not FILE: FILE stores uid:// paths, but scripts are loaded and materials are keyed by res:// path
	_add_path_array(EXTENSIONS, "*.gd,*.cs")
	_add_path_array(EXPORTED_MATERIALS, "*.tres,*.material")
	_add_path_array(MATERIAL_RULES, "*.tres")
	_add_path_array(BLENDER_EXTENSIONS, "*.py")


static func get_paths(setting: String) -> PackedStringArray:
	var paths := PackedStringArray()
	for path in ProjectSettings.get_setting(setting, []):
		if path is String and not path.is_empty():
			paths.append(ResourceUID.ensure_path(path)) # entries picked with a FILE hint can be uid://
	return paths


static func _add_path_array(setting: String, filter: String) -> void:
	var empty: Array[String] = []
	if not ProjectSettings.has_setting(setting):
		ProjectSettings.set_setting(setting, empty)
	ProjectSettings.set_initial_value(setting, empty)
	ProjectSettings.set_as_basic(setting, true)
	ProjectSettings.add_property_info({
		"name": setting,
		"type": TYPE_ARRAY,
		"hint": PROPERTY_HINT_TYPE_STRING,
		"hint_string": "%d/%d:%s" % [TYPE_STRING, PROPERTY_HINT_FILE_PATH, filter],
	})
