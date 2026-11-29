@tool
class_name AsgiBlenderShaderTexture
extends Resource
## A texture uniform of a shader and the Blender input each of its channels feeds.

## Part of a texture Blender reads
enum Channel { COLOR, R, G, B, A }
## Principled BSDF inputs the Blender exporter can feed
enum BlenderInput { NONE, BASE_COLOR, ROUGHNESS, METALLIC, NORMAL, EMISSION_STRENGTH }

const CHANNEL_NAMES := { Channel.COLOR: "Color", Channel.R: "R", Channel.G: "G", Channel.B: "B", Channel.A: "A" }

## Uniform names tried in order, the first holding a texture is used
@export var uniform_names := PackedStringArray()
@export var color := BlenderInput.NONE
@export var r := BlenderInput.NONE
@export var g := BlenderInput.NONE
@export var b := BlenderInput.NONE
@export var a := BlenderInput.NONE


## [code][[channel, input], ...][/code] for every channel set to an input, in Color, R, G, B, A order.
func find_outputs() -> Array:
	var outputs := []
	for pair in [[Channel.COLOR, color], [Channel.R, r], [Channel.G, g], [Channel.B, b], [Channel.A, a]]:
		if pair[1] != BlenderInput.NONE:
			outputs.append(pair)
	return outputs


## The input's name on Blender's Principled BSDF.
static func input_to_socket_name(input: BlenderInput) -> String:
	match input:
		BlenderInput.BASE_COLOR: return "Base Color"
		BlenderInput.ROUGHNESS: return "Roughness"
		BlenderInput.METALLIC: return "Metallic"
		BlenderInput.NORMAL: return "Normal"
		BlenderInput.EMISSION_STRENGTH: return "Emission Strength"
	return ""
