@tool
extends EditorPlugin

const EXPORT_PREVIEWS_MENU_ITEM := "Export Material Previews for Blender"

var _extensions: Array[GLTFDocumentExtension] = []
var _registered_extension_paths := PackedStringArray()
var _material_exporter: AsgiMaterialExporter


func _enter_tree() -> void:
	AsgiSettings.register()
	_register_extensions()
	ProjectSettings.settings_changed.connect(_on_settings_changed)

	_material_exporter = AsgiMaterialExporter.new()
	add_tool_menu_item(EXPORT_PREVIEWS_MENU_ITEM, _material_exporter.export_all)


func _exit_tree() -> void:
	ProjectSettings.settings_changed.disconnect(_on_settings_changed)
	_unregister_extensions()
	remove_tool_menu_item(EXPORT_PREVIEWS_MENU_ITEM)
	_material_exporter = null


# The importer first, then the project's extensions in list order, then the cleanup.
func _register_extensions() -> void:
	_extensions.append(AsgiGltfExtension.new())

	_registered_extension_paths = AsgiSettings.get_paths(AsgiSettings.EXTENSIONS)
	for path in _registered_extension_paths:
		var extension := _instantiate_extension(path)
		if extension != null:
			_extensions.append(extension)

	_extensions.append(AsgiCleanupExtension.new())
	for extension in _extensions:
		GLTFDocument.register_gltf_document_extension(extension)


func _unregister_extensions() -> void:
	for extension in _extensions:
		GLTFDocument.unregister_gltf_document_extension(extension)
	_extensions.clear()


func _instantiate_extension(path: String) -> GLTFDocumentExtension:
	var script := load(path) as Script if ResourceLoader.exists(path) else null
	if script == null:
		push_error("AlmostSaneGodotImporter: %s lists %s, which isn't a script" % [AsgiSettings.EXTENSIONS, path])
		return null
	if not script.can_instantiate():
		push_error("AlmostSaneGodotImporter: %s can't be instantiated (not a @tool script, or a C# script that isn't built?)" % path)
		return null

	var instance = script.new()
	if instance is GLTFDocumentExtension:
		return instance
	push_error("AlmostSaneGodotImporter: %s isn't a GLTFDocumentExtension" % path)
	if instance is Object and not instance is RefCounted:
		instance.free()
	return null


func _on_settings_changed() -> void:
	if AsgiSettings.get_paths(AsgiSettings.EXTENSIONS) != _registered_extension_paths:
		_unregister_extensions()
		_register_extensions()
