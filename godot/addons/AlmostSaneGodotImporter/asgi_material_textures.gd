@tool
class_name AsgiMaterialTextures
extends RefCounted
## Finds the textures of a material and the Blender inputs they feed, for the Blender exporter's preview materials.
##
## A texture use is a Dictionary: [code]{texture: Texture2D, role: String, outputs: [[channel, input], ...]}[/code].
## role names a baked PNG: the slot or uniform the texture was found in.

const Channel := AsgiBlenderShaderTexture.Channel
const BlenderInput := AsgiBlenderShaderTexture.BlenderInput


## Albedo, roughness, metallic and normal from the material's own slots.
static func find_base_material_textures(material: BaseMaterial3D) -> Array[Dictionary]:
	var uses: Array[Dictionary] = []
	_add_output(uses, material.albedo_texture, "albedo", Channel.COLOR, BlenderInput.BASE_COLOR)
	_add_output(uses, material.roughness_texture, "roughness", _godot_channel_to_blender(material.roughness_texture_channel), BlenderInput.ROUGHNESS)
	_add_output(uses, material.metallic_texture, "metallic", _godot_channel_to_blender(material.metallic_texture_channel), BlenderInput.METALLIC)
	_add_output(uses, material.normal_texture, "normal", Channel.COLOR, BlenderInput.NORMAL)
	return uses


## The rule's textures. Prints each one the material has no texture for.
static func find_shader_textures(material: ShaderMaterial, rule: AsgiBlenderMaterialRule, material_path: String) -> Array[Dictionary]:
	var uses: Array[Dictionary] = []
	if rule == null:
		return uses
	for shader_texture in rule.textures:
		if shader_texture == null:
			continue
		var found := _find_uniform_texture(material, shader_texture.uniform_names)
		if found.is_empty():
			print("Material previews: no texture in %s of %s" % [" or ".join(shader_texture.uniform_names), material_path])
			continue
		for output in shader_texture.find_outputs():
			_add_output(uses, found[0], found[1], output[0], output[1])
	return uses


## True for the Nearest filters, with or without mipmaps.
static func is_nearest_filter(filter: BaseMaterial3D.TextureFilter) -> bool:
	return filter in [BaseMaterial3D.TEXTURE_FILTER_NEAREST, BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS,
		BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS_ANISOTROPIC]


## Does nothing if texture or channel is null. A texture feeding several inputs is listed once.
static func _add_output(uses: Array[Dictionary], texture: Texture2D, role: String, channel: Variant, input: int) -> void:
	if texture == null or channel == null:
		return
	for use in uses:
		if use.texture == texture:
			use.outputs.append([channel, input])
			return
	uses.append({ "texture": texture, "role": role, "outputs": [[channel, input]] })


## Null for Grayscale.
static func _godot_channel_to_blender(channel: BaseMaterial3D.TextureChannel) -> Variant:
	match channel:
		BaseMaterial3D.TEXTURE_CHANNEL_RED: return Channel.R
		BaseMaterial3D.TEXTURE_CHANNEL_GREEN: return Channel.G
		BaseMaterial3D.TEXTURE_CHANNEL_BLUE: return Channel.B
		BaseMaterial3D.TEXTURE_CHANNEL_ALPHA: return Channel.A
	return null


## [code][texture, uniform][/code] of the first uniform holding a texture, empty if none does.
## Parameters left at the shader default aren't stored on the material.
static func _find_uniform_texture(material: ShaderMaterial, uniforms: PackedStringArray) -> Array:
	if material.shader == null:
		return []
	for uniform in uniforms:
		var value = material.get_shader_parameter(uniform)
		if value == null:
			value = RenderingServer.shader_get_parameter_default(material.shader.get_rid(), uniform)
		if value is Texture2D:
			return [value, uniform]
	return []
