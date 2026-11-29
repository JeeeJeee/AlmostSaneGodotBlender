@tool
class_name AsgiMaterials
extends RefCounted
## Replaces glTF materials with the Godot materials picked for them in Blender
## ([constant AsgiGltfExtension.MATERIAL_GODOT_PATH] in the glTF material's extras).


## Must run before anything bakes the ImporterMeshes, baked meshes keep their old materials.
static func apply_godot_materials(state: GLTFState, root: Node) -> void:
	var godot_materials := load_godot_materials(state)
	if godot_materials.is_empty():
		return

	var gltf_materials := state.get_materials()
	for node in _find_mesh_nodes(root):
		# a glTF with a single mesh node is imported as the root, which Godot already converted to a MeshInstance3D
		var mesh = node.mesh
		if mesh == null:
			continue
		for surface in mesh.get_surface_count():
			var current: Material = mesh.get_surface_material(surface) if mesh is ImporterMesh else mesh.surface_get_material(surface)
			var godot_material: Material = godot_materials.get(_gltf_material_index(gltf_materials, current))
			if godot_material == null:
				continue
			if mesh is ImporterMesh:
				mesh.set_surface_material(surface, godot_material)
			else:
				mesh.surface_set_material(surface, godot_material)


## The Godot materials picked in Blender, by glTF material index.
static func load_godot_materials(state: GLTFState) -> Dictionary:
	var godot_materials := {}
	var gltf_materials = state.json.get("materials", [])
	for i in gltf_materials.size():
		var gltf_material: Dictionary = gltf_materials[i]
		var extras = gltf_material.get("extras", {})
		if not extras is Dictionary:
			continue
		var path = extras.get(AsgiGltfExtension.MATERIAL_GODOT_PATH, "")
		if not path is String or path.is_empty():
			continue
		var material := load_godot_material(path, gltf_material.get("name", "#%d" % i))
		if material != null:
			godot_materials[i] = material
	return godot_materials


## Errors and returns null unless [param path] is a res:// path to an existing Material.
static func load_godot_material(path: String, gltf_material_name: String) -> Material:
	var problem := ""
	var material: Material = null
	if not path.begins_with("res://"):
		problem = "isn't a res:// path"
	elif not ResourceLoader.exists(path):
		problem = "doesn't exist"
	else:
		material = load(path) as Material
		if material == null:
			problem = "isn't a Material"

	if not problem.is_empty():
		push_error("AlmostSaneGodotImporter: glTF material \"%s\" uses Godot material \"%s\", which %s. It keeps the glTF material"
			% [gltf_material_name, path, problem])
	return material


static func _find_mesh_nodes(node: Node) -> Array[Node]:
	var found: Array[Node] = []
	if node is ImporterMeshInstance3D or node is MeshInstance3D:
		found.append(node)
	for child in node.get_children():
		found.append_array(_find_mesh_nodes(child))
	return found


# The importer can hand meshes a copy of the glTF material (e.g. for vertex colors), so fall back to the name
static func _gltf_material_index(gltf_materials: Array[Material], surface_material: Material) -> int:
	if surface_material == null:
		return -1
	var index := gltf_materials.find(surface_material)
	if index >= 0:
		return index
	for i in gltf_materials.size():
		if gltf_materials[i] != null and gltf_materials[i].resource_name == surface_material.resource_name:
			return i
	return -1
