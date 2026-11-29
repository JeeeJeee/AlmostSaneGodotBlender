@tool
class_name AsgiBlenderMaterialRule
extends Resource
## Which textures of a ShaderMaterial feed which Blender inputs, for every material using one of [member shaders].
## List rule files in [constant AsgiSettings.MATERIAL_RULES].

enum TextureFilter { LINEAR, NEAREST }

@export var shaders: Array[Shader] = []
## For all textures of the material
@export var texture_filter := TextureFilter.LINEAR
@export var textures: Array[AsgiBlenderShaderTexture] = []
