Almost Sane Godot Exporter
---
_The Blender half of [AlmostSaneGodotBlender](../README.md). Needs the Godot importer addon from the same repository to get any real use out of it, though exporting itself still works._

### Install
Use the extension zip from the **Releases** tab. **Don't just download a zip of the entire project, Blender can't install that!!!**
Then set your `project.godot` in the addon preferences: the addon reads the collision layer names, the material previews and the extension list from the Godot project.

### Development
Clone the repository and point Blender at this folder. Personally I use VSCode with the `BlenderDevelopment` plugin by (Jacques Luke).
`build.ps1` builds the extension zip into `dist/`. It uses the newest Blender it finds; pass `-Blender "C:\path\to\blender.exe"` to pick one.

### Extensions
Project-specific object types, panels and export checks live in Python files inside your Godot project, not in this addon.
List them in Godot under **Project Settings > almost_sane_godot > blender > extensions**. The addon reads that list from `project.godot` when it loads the project; the reload button in its Godot panel reloads them after you edit one.
What a file can define, and what it can import (`import almost_sane_exporter as ase`), is described at the top of `api.py`. Use object type ids from 100 up, lower ones are reserved for the built-in types.
