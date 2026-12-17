Almost Sane Godot Blender
---
*(Previously maintained separate repos for the godot importer and blender exporter. Now I merged them into this one repo here)*  
I have found Godot's 3D workflow to be extremely painful to work with, so I've spent some time making these two addons.
You model and set things up in Blender, export, and Godot builds the right nodes on import.

| Folder | What it is |
|---|---|
| [`blender/`](blender/) | **AlmostSaneGodotExporter**, the Blender extension |
| [`godot/addons/AlmostSaneGodotImporter/`](godot/addons/AlmostSaneGodotImporter/) | **AlmostSaneGodotImporter**, the Godot addon |

The two belong together: the exporter writes everything into the glTF extras, the importer reads them. Use them from the same release.

#### Tested with
Blender 4.4 and 5.1, Godot 4.7.2

### Features
- Exporting multiple separate .glb files from a single .blend file
- Adding convex and box collision shapes in Blender, with Godot's collision layers and masks *(no scene inheritance in Godot needed)*
- Nav meshes, either from the mesh or baked in Godot
- Picking Godot materials in Blender, with thumbnails and rough preview materials, that replace the glTF materials on import. *(No more annoying `Advanced Import` | `Use External` checkbox needed)*
  - Or link any Blender material (e.g. a DecalMachine trim sheet, or a blank placeholder) to a Godot material without changing it: **Replace on import** in the Godot Material panel.
- Convenience functions for scene export (*moving/rotating objects to zero*)
- Extending both sides for your own project: your own object types, panels and export checks in Blender, your own import code in Godot (GDScript or C#)

### Install
- **Blender**: download the extension zip from the **Releases** tab and install it in Blender. *Don't download a zip of the whole repository, Blender can't install that.* Then set your `project.godot` in the addon preferences.
- **Godot**: copy `godot/addons/AlmostSaneGodotImporter` into your project's `addons/` folder and enable the plugin. 
  - **(Or grab the addon folder directly from the `releases`)**

How each side works and how to extend it is in its own readme: [Blender](blender/readme.md), [Godot](godot/addons/AlmostSaneGodotImporter/readme.md).

### License
The Blender extension is GPL-3.0-or-later (Blender requires it), the Godot addon is MIT. Each folder has its own LICENSE file.

The Blender extension started as a slimmed down version of [blender-for-unrealengine](https://github.com/xavier150/Blender-For-UnrealEngine-Addons/) modified specifically for Godot.
