@tool
class_name AsgiGltfExtension
extends GLTFDocumentExtension

## Imports what the AlmostSaneGodotExporter for Blender writes into the glTF extras:
## colliders, nav meshes and Godot materials picked in Blender.
##
## [method _import_node] only tags nodes, all node replacement happens in [method _import_post]. Godot calls every
## extension's [method _import_node] on a node before moving to the next node, so replacing nodes there would hand
## later extensions nodes that are already gone.
##
## Project extensions (see [constant AsgiSettings.EXTENSIONS]) run after this one and find their nodes through
## [constant META_EXTRAS] and [constant META_TYPE]. Colliders keep both metas on their new body.
## [AsgiCleanupExtension] removes the metas once every extension is done.

## Node meta: the glTF extras of the node (Dictionary). Set on every node that has extras.
const META_EXTRAS := &"asgi_extras"
## Node meta: the object type picked in Blender (int). Only set when it isn't [constant TYPE_NONE].
const META_TYPE := &"asgi_type"

# node extras written by the Blender exporter
const IS_COLLISION := "sge_object_is_collision_object"
const IS_BOX_COLLIDER := "sge_object_is_box_collider"
const COLLISION_LAYER := "sge_object_collision_layer_enum"
const COLLISION_MASK := "sge_object_collision_mask_enum"
const OBJECT_TYPE := "sge_object_godot_type_enum"
# material extras written by the Blender exporter
## res:// path of the Godot material that replaces the glTF material
const MATERIAL_GODOT_PATH := "sge_material_godot_path"

# Object types handled here. Every other value is left to project extensions,
# which should use values from TYPE_FIRST_CUSTOM up so they never clash with types added here later.
const TYPE_NONE := 0
## Turned into a NavigationRegion3D whose NavigationMesh is made from the mesh
const TYPE_NAV_MESH := 4
## Turned into a NavigationRegion3D with an empty NavigationMesh, to be baked in Godot
const TYPE_NAV_MESH_GODOT := 5
const TYPE_FIRST_CUSTOM := 100


## The object type in a node's extras, [constant TYPE_NONE] if there is none.
static func get_object_type(extras: Dictionary) -> int:
	return int(extras.get(OBJECT_TYPE, TYPE_NONE))


## The object type a node was tagged with, [constant TYPE_NONE] if none.
static func get_node_type(node: Node) -> int:
	return node.get_meta(META_TYPE, TYPE_NONE)


## The glTF extras a node was tagged with, empty if none.
static func get_node_extras(node: Node) -> Dictionary:
	return node.get_meta(META_EXTRAS, {})


## [param node] and its descendants that carry [constant META_EXTRAS], parents before children.
static func find_tagged_nodes(node: Node) -> Array[Node]:
	var found: Array[Node] = []
	if node.has_meta(META_EXTRAS):
		found.append(node)
	for child in node.get_children():
		found.append_array(find_tagged_nodes(child))
	return found


## The mesh of an ImporterMeshInstance3D (editor import) or MeshInstance3D (runtime import, where Godot converts
## the meshes before [method _import_post]), null for anything else.
static func get_node_mesh(node: Node) -> Mesh:
	if node is ImporterMeshInstance3D and node.mesh != null:
		return node.mesh.get_mesh()
	if node is MeshInstance3D:
		return node.mesh
	return null


## Puts [param replacement] where [param node] is (same name, transform, children and owner) and frees [param node].
## Copies the importer metas over so later extensions still find it.
static func replace_node(node: Node3D, replacement: Node3D) -> Node3D:
	var node_name := node.name
	replacement.transform = node.transform
	for meta in [META_EXTRAS, META_TYPE]:
		if node.has_meta(meta):
			replacement.set_meta(meta, node.get_meta(meta))
	node.replace_by(replacement, true)
	replacement.name = node_name
	node.free()
	return replacement


func _import_node(_state: GLTFState, _gltf_node: GLTFNode, json: Dictionary, node: Node) -> Error:
	var extras = json.get("extras")
	if not extras is Dictionary or extras.is_empty():
		return OK

	node.set_meta(META_EXTRAS, extras)
	var type := get_object_type(extras)
	if type != TYPE_NONE:
		node.set_meta(META_TYPE, type)
	return OK


func _import_post(state: GLTFState, root: Node) -> Error:
	# before anything bakes the ImporterMeshes, baked meshes keep their old materials
	AsgiMaterials.apply_godot_materials(state, root)

	for node in find_tagged_nodes(root):
		if node == root:
			continue # the root can't be replaced from here
		var extras := get_node_extras(node)
		if extras.get(IS_COLLISION, false):
			_convert_to_collider(node, extras)
			continue
		match get_node_type(node):
			TYPE_NAV_MESH:
				_convert_to_nav_mesh(node, true)
			TYPE_NAV_MESH_GODOT:
				_convert_to_nav_mesh(node, false)
	return OK


func _convert_to_collider(node: Node, extras: Dictionary) -> void:
	var mesh := get_node_mesh(node)
	if mesh == null:
		push_warning("AlmostSaneGodotImporter: collider \"%s\" has no mesh, skipped" % node.name)
		return

	var is_box: bool = extras.get(IS_BOX_COLLIDER, false)

	var shape := CollisionShape3D.new()
	shape.name = "CollisionShape"
	if is_box:
		var box := BoxShape3D.new()
		box.size = mesh.get_aabb().size
		shape.shape = box
	else:
		shape.shape = mesh.create_convex_shape()

	var body := StaticBody3D.new()
	body.collision_layer = int(extras.get(COLLISION_LAYER, 1))
	body.collision_mask = int(extras.get(COLLISION_MASK, 1))

	var parent := node.get_parent()
	var owner := node.owner
	var base_name := "BoxCollider" if is_box else "ConvexCollider"
	replace_node(node, body)
	body.name = _unique_child_name(parent, body, base_name)

	body.add_child(shape)
	shape.owner = owner


func _convert_to_nav_mesh(node: Node, from_mesh: bool) -> void:
	var nav_mesh := NavigationMesh.new()
	if from_mesh:
		var mesh := get_node_mesh(node)
		if mesh != null:
			nav_mesh.create_from_mesh(mesh)
		else:
			push_warning("AlmostSaneGodotImporter: nav mesh \"%s\" has no mesh, it gets an empty one" % node.name)

	var region := NavigationRegion3D.new()
	region.navigation_mesh = nav_mesh
	replace_node(node, region)


## [param base_name], or base_name_1, base_name_2... if a sibling already has it. Same names on every import.
static func _unique_child_name(parent: Node, node: Node, base_name: String) -> String:
	var candidate := base_name
	var index := 0
	while true:
		var existing := parent.get_node_or_null(NodePath(candidate))
		if existing == null or existing == node:
			return candidate
		index += 1
		candidate = "%s_%d" % [base_name, index]
	return candidate
