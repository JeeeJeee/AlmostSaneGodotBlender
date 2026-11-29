@tool
class_name AsgiCleanupExtension
extends GLTFDocumentExtension
## Registered after every other extension: removes the metas [AsgiGltfExtension] tagged nodes with,
## so they don't end up in the imported scenes.


func _import_post(_state: GLTFState, root: Node) -> Error:
	for node in AsgiGltfExtension.find_tagged_nodes(root):
		node.remove_meta(AsgiGltfExtension.META_EXTRAS)
		if node.has_meta(AsgiGltfExtension.META_TYPE):
			node.remove_meta(AsgiGltfExtension.META_TYPE)
	return OK
