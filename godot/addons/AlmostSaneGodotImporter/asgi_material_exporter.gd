@tool
class_name AsgiMaterialExporter
extends RefCounted
## Writes a preview PNG of every material listed in [constant AsgiSettings.EXPORTED_MATERIALS] into
## [constant AsgiSettings.PREVIEW_DIR], plus a manifest keyed by res:// path telling the Blender exporter
## which textures feed which inputs. Run it from Project > Tools > Export Material Previews for Blender.

# Manifest keys and values, the Blender exporter reads these (MATERIAL_* in its sge_statics.py)
const KEY_NAME := "name"
## File name inside the preview folder, missing if Godot made no preview
const KEY_THUMBNAIL := "thumbnail"
## FILTER_NEAREST or FILTER_LINEAR, for all textures
const KEY_TEXTURE_FILTER := "texture_filter"
const FILTER_NEAREST := "nearest"
const FILTER_LINEAR := "linear"
## Array of textures, each with KEY_TEXTURE_PATH, KEY_COLORSPACE and KEY_OUTPUTS
const KEY_TEXTURES := "textures"
## res:// path of an image file
const KEY_TEXTURE_PATH := "path"
## COLORSPACE_SRGB or COLORSPACE_NON_COLOR, Blender's names
const KEY_COLORSPACE := "colorspace"
const COLORSPACE_SRGB := "sRGB"
const COLORSPACE_NON_COLOR := "Non-Color"
## Array of links, each with KEY_CHANNEL, KEY_INPUT and KEY_NORMAL_MAP
const KEY_OUTPUTS := "outputs"
## Color, R, G, B or A
const KEY_CHANNEL := "channel"
## Principled BSDF input name
const KEY_INPUT := "input"
## True to go through a Normal Map node, set for the Normal input
const KEY_NORMAL_MAP := "normal_map"

const BLENDER_IMAGE_EXTENSIONS := ["png", "jpg", "jpeg", "tga", "bmp", "webp", "exr", "hdr"]

const Channel := AsgiBlenderShaderTexture.Channel
const BlenderInput := AsgiBlenderShaderTexture.BlenderInput

var _manifest := {}
var _pending := 0
var _written := 0
var _failed := 0


func export_all() -> void:
	if _pending > 0:
		push_warning("Material previews: still waiting on %d previews from the last export" % _pending)
		return

	var preview_dir_abs := ProjectSettings.globalize_path(AsgiSettings.PREVIEW_DIR)
	DirAccess.make_dir_recursive_absolute(preview_dir_abs)
	_delete_old_previews(preview_dir_abs)

	var rules := _load_rules()

	_manifest.clear()
	for path in AsgiSettings.get_paths(AsgiSettings.EXPORTED_MATERIALS):
		if _manifest.has(path):
			continue
		var material := _load_mesh_material(path)
		if material != null:
			_manifest[path] = _create_manifest_entry(path, material, rules)

	_written = 0
	_failed = 0
	_pending = _manifest.size()
	if _pending == 0:
		_write_manifest()
		print("Material previews: no materials to export, add them in Project Settings > %s" % AsgiSettings.EXPORTED_MATERIALS)
		return

	var previewer := EditorInterface.get_resource_previewer()
	for path in _manifest.keys():
		previewer.queue_resource_preview(path, self, "_on_preview_ready", null)


## res://Materials/Wood/M_Floor.tres becomes Materials__Wood__M_Floor, so files of the same name in different folders don't clash.
static func res_path_to_flat_file_name(res_path: String) -> String:
	return res_path.trim_prefix("res://").get_basename().replace("/", "__")


# Deleted materials would otherwise keep their files
static func _delete_old_previews(preview_dir_abs: String) -> void:
	for file in DirAccess.get_files_at(preview_dir_abs):
		if file.ends_with(".png"):
			DirAccess.remove_absolute(preview_dir_abs.path_join(file))


## Warns and returns null unless the path is a ShaderMaterial or BaseMaterial3D.
static func _load_mesh_material(path: String) -> Material:
	var material: Material = load(path) as Material if ResourceLoader.exists(path) else null
	if material is ShaderMaterial or material is BaseMaterial3D:
		return material
	push_warning("Material previews: %s lists %s, which %s" % [AsgiSettings.EXPORTED_MATERIALS, path,
		"isn't a material" if material == null else "is a %s, not a mesh material" % material.get_class()])
	return null


## The rules in [constant AsgiSettings.MATERIAL_RULES]. Warns about entries that aren't rules and shaders an earlier rule already lists.
static func _load_rules() -> Array[AsgiBlenderMaterialRule]:
	var rules: Array[AsgiBlenderMaterialRule] = []
	var rule_by_shader := {}
	for path in AsgiSettings.get_paths(AsgiSettings.MATERIAL_RULES):
		var rule := load(path) as AsgiBlenderMaterialRule if ResourceLoader.exists(path) else null
		if rule == null:
			push_warning("Material previews: %s lists %s, which isn't an AsgiBlenderMaterialRule" % [AsgiSettings.MATERIAL_RULES, path])
			continue
		rules.append(rule)
		for shader in rule.shaders:
			if shader == null:
				continue
			if rule_by_shader.has(shader):
				push_warning("Material previews: %s lists %s, which %s already covers" % [rule.resource_path, shader.resource_path, rule_by_shader[shader]])
			else:
				rule_by_shader[shader] = rule.resource_path
	return rules


static func _create_manifest_entry(material_path: String, material: Material, rules: Array[AsgiBlenderMaterialRule]) -> Dictionary:
	var uses: Array[Dictionary]
	var nearest_filter: bool
	if material is BaseMaterial3D:
		uses = AsgiMaterialTextures.find_base_material_textures(material)
		nearest_filter = AsgiMaterialTextures.is_nearest_filter(material.texture_filter)
	else:
		var rule: AsgiBlenderMaterialRule = null
		for candidate in rules:
			if candidate.shaders.has(material.shader):
				rule = candidate
				break
		if rule == null:
			printerr("Material previews: no rule in %s for the shader of %s." % [AsgiSettings.MATERIAL_RULES, material_path])
		uses = AsgiMaterialTextures.find_shader_textures(material, rule, material_path)
		nearest_filter = rule != null and rule.texture_filter == AsgiBlenderMaterialRule.TextureFilter.NEAREST

	var textures := []
	for use in uses:
		var texture := _create_texture_entry(use, material_path)
		if not texture.is_empty():
			textures.append(texture)
	return {
		KEY_NAME: material_path.get_file().get_basename(),
		KEY_TEXTURE_FILTER: FILTER_NEAREST if nearest_filter else FILTER_LINEAR,
		KEY_TEXTURES: textures,
	}


## Empty if the texture has no image to save.
static func _create_texture_entry(use: Dictionary, material_path: String) -> Dictionary:
	var texture_path := _texture_to_image_path(use.texture, material_path, use.role)
	if texture_path.is_empty():
		return {}

	var reads_color := false
	var reads_channel := false
	var outputs := []
	for output in use.outputs:
		var channel: int = output[0]
		var input: int = output[1]
		if input != BlenderInput.NORMAL:
			reads_color = reads_color or channel == Channel.COLOR
			reads_channel = reads_channel or channel != Channel.COLOR
		outputs.append({
			KEY_CHANNEL: AsgiBlenderShaderTexture.CHANNEL_NAMES[channel],
			KEY_INPUT: AsgiBlenderShaderTexture.input_to_socket_name(input),
			KEY_NORMAL_MAP: input == BlenderInput.NORMAL,
		})
	if reads_color and reads_channel:
		push_warning("Material previews: %s of %s is read as color and as data, Blender reads it as sRGB" % [texture_path, material_path])

	return {
		KEY_TEXTURE_PATH: texture_path,
		# Color feeding a non-normal input is sRGB, everything else is data
		KEY_COLORSPACE: COLORSPACE_SRGB if reads_color else COLORSPACE_NON_COLOR,
		KEY_OUTPUTS: outputs,
	}


## The texture's own image file if Blender can read it, otherwise a PNG of it saved next to the previews as
## <flattened material path>__<role>.png. Empty if neither works.
static func _texture_to_image_path(texture: Texture2D, material_path: String, role: String) -> String:
	var source_path := texture.resource_path
	var is_own_file := source_path.begins_with("res://") and not source_path.contains("::")
	if is_own_file and source_path.get_extension().to_lower() in BLENDER_IMAGE_EXTENSIONS:
		return source_path

	var image := texture.get_image()
	if image == null:
		push_warning("Material previews: %s texture of %s has no image to save" % [role, material_path])
		return ""

	image = image.duplicate()
	if image.is_compressed():
		image.decompress()

	var baked_path := AsgiSettings.PREVIEW_DIR.path_join(res_path_to_flat_file_name(material_path) + "__%s.png" % role)
	var error := image.save_png(ProjectSettings.globalize_path(baked_path))
	if error != OK:
		push_warning("Material previews: couldn't save the %s texture of %s: %s" % [role, material_path, error_string(error)])
		return ""
	return baked_path


func _on_preview_ready(path: String, preview: Texture2D, _thumbnail_preview: Texture2D, _userdata: Variant) -> void:
	if preview == null:
		push_warning("Material previews: no preview for %s" % path)
		_failed += 1
	else:
		var thumbnail_file := res_path_to_flat_file_name(path) + ".png"
		var error := preview.get_image().save_png(ProjectSettings.globalize_path(AsgiSettings.PREVIEW_DIR.path_join(thumbnail_file)))
		if error == OK:
			_manifest[path][KEY_THUMBNAIL] = thumbnail_file
			_written += 1
		else:
			push_warning("Material previews: couldn't save the preview of %s: %s" % [path, error_string(error)])
			_failed += 1

	_pending -= 1
	if _pending == 0:
		_write_manifest()
		print("Material previews: wrote %d to %s%s" % [_written, AsgiSettings.PREVIEW_DIR, ", %d failed" % _failed if _failed > 0 else ""])


func _write_manifest() -> void:
	var file := FileAccess.open(AsgiSettings.PREVIEW_DIR.path_join(AsgiSettings.MANIFEST_FILE), FileAccess.WRITE)
	if file == null:
		push_error("Material previews: couldn't write the manifest: %s" % error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(_manifest, "\t", true))
