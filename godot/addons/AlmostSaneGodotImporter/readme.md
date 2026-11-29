Almost Sane Godot Importer
---
_The Godot half of [AlmostSaneGodotBlender](https://github.com/JeeeJeee/AlmostSaneGodotBlender), use it with the Blender exporter from the same release._  
Adds a glTF document extension that imports what the exporter writes into the glTF extras.

#### Tested with Godot version 4.7.2

### Supports
- **Colliders**: meshes marked as box or convex colliders in Blender become a `StaticBody3D` with a `CollisionShape3D`, using the collision layer and mask set in Blender.
- **Nav meshes**: objects with the *Nav Mesh* type become a `NavigationRegion3D` made from the mesh. With *Nav Mesh Godot Gen* the region gets an empty `NavigationMesh` you bake in Godot.
- **Godot materials**: when a Godot material was picked for a material in Blender, the imported meshes use that material instead of the glTF one.

### Material previews for Blender
The Blender exporter can show your Godot materials as a picker with thumbnails and rough preview materials.
1. List the materials in **Project Settings > almost_sane_godot > material_previews > exported_materials**.
2. For `ShaderMaterial`s, add an `AsgiBlenderMaterialRule` resource to **material_rules**. It says which texture uniforms feed which Blender inputs. `StandardMaterial3D` needs no rule.
3. Run **Project > Tools > Export Material Previews for Blender**. The thumbnails and a `materials.json` go into `res://.godot/almost_sane_material_previews`, where the exporter reads them.

### Extending the Blender exporter
List Python files in **Project Settings > almost_sane_godot > blender > extensions**. The exporter reads that line from `project.godot` and loads the files when the project loads, or when you press the reload button in its Godot panel. A file can add object types (`EXPORT_TYPES`), register its own panels and properties (`register()`/`unregister()`), and check objects before export (`get_export_problems()`). See `api.py` in the exporter for details.

### Extending the importer
Your own `GLTFDocumentExtension` scripts (GDScript or C#) can run after the importer. List them in **Project Settings > almost_sane_godot > import > extensions**. The importer registers them in list order, right after itself. Scripts must be `@tool` (GDScript) or `[Tool]` (C#).

Your extension finds its nodes through two metas the importer sets on every node that has extras:
- `asgi_extras`: the node's glTF extras (`Dictionary`), so you can read your own custom properties from Blender.
- `asgi_type`: the object type picked in Blender (`int`). The importer handles 4 and 5 (the nav meshes). Use 100 and up for your own types.

Colliders keep both metas on their new `StaticBody3D`. The metas are removed after the last extension has run, so they don't end up in your scenes.

Do your work in `_import_post`, not `_import_node`. The importer replaces nodes in `_import_post`, so that's where you see the final nodes.
