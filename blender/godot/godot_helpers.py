import bpy
import bpy.utils.previews
import json
import re
import os
from .. import sge_statics


GODOT_PROJECT_NAME = ""
GODOT_3D_LAYERS = {}
GODOT_PROJECT_PATH = ""
# res:// paths of the extension files in the project setting sge_statics.GODOT_BLENDER_EXTENSIONS_SETTING
GODOT_BLENDER_EXTENSIONS = []

def load_godot_project(filepath):
    global GODOT_PROJECT_NAME
    global GODOT_3D_LAYERS
    global GODOT_PROJECT_PATH
    global GODOT_BLENDER_EXTENSIONS
    global GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS

    GODOT_PROJECT_NAME = ""
    GODOT_3D_LAYERS = {}
    GODOT_PROJECT_PATH = filepath
    GODOT_BLENDER_EXTENSIONS = []

    section = ""
    ext_section, ext_key = sge_statics.GODOT_BLENDER_EXTENSIONS_SETTING.split("/", 1)

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()

                # skip empty + comments
                if not line or line.startswith(";"):
                    continue

                # detect section
                if line.startswith("[") and line.endswith("]"):
                    section = line[1:-1]
                    continue

                # Project name
                # config/name="MyProject"
                match_name = re.match(r'config/name="(.+)"', line)
                if match_name:
                    GODOT_PROJECT_NAME = match_name.group(1)
                    continue

                # 3D physics layers
                if section == "layer_names":
                    match_layer = re.match(r'3d_physics/layer_(\d+)="(.*)"', line)
                    if match_layer:
                        index = int(match_layer.group(1))
                        name = match_layer.group(2)
                        GODOT_3D_LAYERS[index] = name

                # extension files, e.g. blender/extensions=Array[String](["res://a.py", "res://b.py"])
                if section == ext_section and line.startswith(ext_key + "="):
                    GODOT_BLENDER_EXTENSIONS = re.findall(r'"([^"]*)"', line.split("=", 1)[1])

        GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS = build_col_layers_enum(GODOT_3D_LAYERS)

        return True

    except Exception as e:
        print(f"[Godot Loader] Failed to load project: {e}")
        GODOT_PROJECT_NAME = ""
        GODOT_3D_LAYERS = {}
        GODOT_BLENDER_EXTENSIONS = []
        GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS = build_col_layers_enum({})
        return False


def build_col_layers_enum(col_layers_dict):
    items = []

    for i in range(1, 32):  # Godot supports 32 layers but blender only supports c int so 31
        name = col_layers_dict.get(i, f"Layer {i}")

        items.append((
            f"LAYER_{i}",      # identifier
            name,             # UI name
            f"Godot layer {i}",
            1 << (i - 1)      # bitmask value
        ))

    return items

def get_godot_col_layer_items(self, context):
    global GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS

    if GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS is None:
        return build_col_layers_enum({})

    return GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS


def isGodotProject(filepath):
    return bool(filepath) and os.path.isfile(filepath)


def get_prefs(context=None):
    """The addon preferences, or None if they aren't available (e.g. during register())."""
    context = context or bpy.context
    addon = context.preferences.addons.get(sge_statics.ADDON_PACKAGE)
    return addon.preferences if addon else None


def get_project_path(context=None):
    prefs = get_prefs(context)
    if prefs is None:
        return ""
    return bpy.path.abspath(getattr(prefs, sge_statics.SGE_GODOT_PROJECT_PATH, ""))


# the path we last attempted to load, so failing paths aren't re-read on every UI redraw
_LAST_ATTEMPTED_PATH = None
_LAST_LOAD_OK = False

def ensure_project_loaded(force=False):
    """Load the godot project from the addon preferences if it isn't loaded yet or the path changed.
    Returns whether a project is loaded."""
    global _LAST_ATTEMPTED_PATH
    global _LAST_LOAD_OK

    path = get_project_path()
    if not force and path == _LAST_ATTEMPTED_PATH:
        return _LAST_LOAD_OK

    _LAST_ATTEMPTED_PATH = path
    if not isGodotProject(path):
        clear_godot_project()
        _LAST_LOAD_OK = False
    else:
        _LAST_LOAD_OK = load_godot_project(path)

    return _LAST_LOAD_OK


def clear_godot_project():
    global GODOT_PROJECT_NAME
    global GODOT_3D_LAYERS
    global GODOT_PROJECT_PATH
    global GODOT_BLENDER_EXTENSIONS
    global GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS

    GODOT_PROJECT_NAME = ""
    GODOT_3D_LAYERS = {}
    GODOT_PROJECT_PATH = ""
    GODOT_BLENDER_EXTENSIONS = []
    GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS = build_col_layers_enum({})

GODOT_CACHED_COLLISION_LAYER_ENUM_ITEMS = build_col_layers_enum({})


# ============================== paths ==============================

def get_project_dir(context=None) -> str:
    path = get_project_path(context)
    return os.path.dirname(path) if isGodotProject(path) else ""


def res_to_abs(res_path: str, project_dir: str) -> str:
    if not res_path.startswith("res://") or not project_dir:
        return ""
    return os.path.normpath(os.path.join(project_dir, res_path[len("res://"):]))


def abs_to_res(abs_path: str, project_dir: str) -> str:
    rel = os.path.relpath(abs_path, project_dir).replace("\\", "/")
    return "res://" if rel == "." else "res://" + rel



# ============================== materials ==============================
# Godot writes a manifest of its materials plus thumbnails into SGE_GODOT_PREVIEW_DIR.
# bpy materials store the res:// path of one as a plain string custom property, which ends up in the glTF extras.
# A material is either a preview (nodes built from the manifest) or link-only (any material, e.g. DecalMachine's,
# replaced by the godot material on import, its nodes are left alone).

MATERIAL_NONE = 'NONE'

# {res path: manifest entry}, sorted by name
MATERIALS = {}
# why the manifest couldn't be loaded, empty if it could (or no godot project is set)
MATERIAL_STATUS = ""

# module-level: Blender garbles labels if dynamic enum items get garbage collected. Identifiers are the res:// paths.
MATERIAL_ENUM_ITEMS = [(MATERIAL_NONE, "None", "No godot material", 'X', 0)]
_MATERIAL_VALUES = {}  # {res path: enum value}

# thumbnails, keyed by res path. Rebuilt with the manifest so changed PNGs show up.
_PREVIEWS = None


def get_preview_dir(project_dir: str) -> str:
    return os.path.join(project_dir, *sge_statics.SGE_GODOT_PREVIEW_DIR.split("/")) if project_dir else ""


def get_manifest_path(project_dir: str) -> str:
    preview_dir = get_preview_dir(project_dir)
    return os.path.join(preview_dir, sge_statics.SGE_GODOT_MATERIAL_MANIFEST) if preview_dir else ""


def clear_material_previews():
    global _PREVIEWS
    if _PREVIEWS is not None:
        bpy.utils.previews.remove(_PREVIEWS)
        _PREVIEWS = None


def _thumbnail_icon(res_path: str, entry: dict, preview_dir: str):
    """Preview icon id of the entry's thumbnail, or a stock icon name if it has none."""
    thumb = entry.get(sge_statics.MATERIAL_KEY_THUMBNAIL)
    thumb_abs = os.path.join(preview_dir, thumb) if isinstance(thumb, str) and thumb else ""
    if not thumb_abs or not os.path.isfile(thumb_abs):
        return 'MATERIAL'
    icon_id = _PREVIEWS.load(res_path, thumb_abs, 'IMAGE').icon_id
    return icon_id if icon_id else 'MATERIAL'  # 0 without a UI (background mode)


def load_materials(project_dir: str):
    global MATERIALS
    global MATERIAL_STATUS
    global MATERIAL_ENUM_ITEMS
    global _MATERIAL_VALUES
    global _PREVIEWS

    MATERIALS = {}
    MATERIAL_STATUS = ""
    clear_material_previews()

    manifest = get_manifest_path(project_dir)
    if not project_dir:
        pass  # no godot project, nothing to warn about here
    elif not os.path.isfile(manifest):
        MATERIAL_STATUS = "No material previews, in Godot run Project > Tools > Export Material Previews for Blender"
    else:
        try:
            with open(manifest, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("not a json object")
            found = {k: v for k, v in data.items() if isinstance(k, str) and k.startswith("res://") and isinstance(v, dict)}
            MATERIALS = dict(sorted(found.items(), key=lambda kv: (material_name(*kv).lower(), kv[0])))
            if not MATERIALS:
                MATERIAL_STATUS = (f"No godot materials exported, add them to {sge_statics.GODOT_EXPORTED_MATERIALS_SETTING} "
                                   "in Godot's Project Settings and export again")
        except (OSError, ValueError) as e:
            print(f"[Godot Loader] Failed to load material manifest: {e}")
            MATERIAL_STATUS = f"Couldn't read {sge_statics.SGE_GODOT_MATERIAL_MANIFEST}: {e}"

    preview_dir = get_preview_dir(project_dir)
    if MATERIALS:
        _PREVIEWS = bpy.utils.previews.new()

    # item value i corresponds to list(MATERIALS)[i - 1], value 0 is None
    items = [(MATERIAL_NONE, "None", "No godot material", 'X', 0)]
    for i, (res_path, entry) in enumerate(MATERIALS.items(), start=1):
        items.append((res_path, material_name(res_path, entry), res_path, _thumbnail_icon(res_path, entry, preview_dir), i))
    MATERIAL_ENUM_ITEMS = items
    _MATERIAL_VALUES = {res_path: i for i, res_path in enumerate(MATERIALS, start=1)}


_LAST_MATERIAL_KEY = None

def ensure_materials_loaded(force=False):
    """Rereads the manifest only when the project changed or the file was rewritten (or force), so draw() stays cheap."""
    global _LAST_MATERIAL_KEY

    project_dir = get_project_dir()
    manifest = get_manifest_path(project_dir)
    try:
        mtime = os.path.getmtime(manifest) if manifest else None
    except OSError:
        mtime = None
    key = (project_dir, mtime)
    if not force and key == _LAST_MATERIAL_KEY:
        return
    _LAST_MATERIAL_KEY = key
    load_materials(project_dir)


def get_material_items(self, context):
    return MATERIAL_ENUM_ITEMS


def material_name(res_path: str, entry: dict) -> str:
    name = entry.get(sge_statics.MATERIAL_KEY_NAME)
    return name if isinstance(name, str) and name else os.path.splitext(res_path.rsplit("/", 1)[-1])[0]


def material_value_from_path(res_path: str) -> int:
    """Enum value for a res:// path, 0 (None) if it isn't in the manifest."""
    return _MATERIAL_VALUES.get(res_path, 0)


def material_path_from_value(value: int) -> str:
    """res:// path for an enum value, "" for None."""
    return MATERIAL_ENUM_ITEMS[value][0] if 1 <= value < len(MATERIAL_ENUM_ITEMS) else ""


def get_material_godot_path(mat) -> str:
    value = mat.get(sge_statics.SGE_MATERIAL_GODOT_PATH, "") if mat else ""
    return value if isinstance(value, str) else ""


def is_link_only(mat) -> bool:
    return bool(mat and mat.get(sge_statics.SGE_MATERIAL_GODOT_LINK_ONLY, False))


def link_godot_material(mat, res_path: str):
    """Makes mat a link-only material for res_path, keeping its nodes. An empty res_path removes the link."""
    if res_path:
        mat[sge_statics.SGE_MATERIAL_GODOT_PATH] = res_path
        mat[sge_statics.SGE_MATERIAL_GODOT_LINK_ONLY] = True
        return
    for key in (sge_statics.SGE_MATERIAL_GODOT_PATH, sge_statics.SGE_MATERIAL_GODOT_LINK_ONLY):
        if key in mat.keys():
            del mat[key]


def _blend_relative_path(abs_path: str) -> str:
    """abs_path as a //relative path to the .blend. Stays absolute if the .blend is unsaved or on another drive."""
    if not bpy.data.filepath:
        return abs_path
    try:
        return bpy.path.relpath(abs_path)
    except ValueError:
        return abs_path


def _load_texture_image(texture: dict, project_dir: str):
    """The image behind the texture's res:// path, or None if there is none or the file is missing."""
    tex_res = texture.get(sge_statics.MATERIAL_TEXTURE_KEY_PATH)
    tex_abs = res_to_abs(tex_res, project_dir) if isinstance(tex_res, str) and tex_res else ""
    if not tex_abs:
        return None
    if not os.path.isfile(tex_abs):
        print(f"[Godot Loader] texture not found: {tex_res}")
        return None
    image = bpy.data.images.load(tex_abs, check_existing=True)
    image.filepath = _blend_relative_path(tex_abs)
    image.reload()  # pick up changes on refresh
    try:
        image.colorspace_settings.name = texture.get(sge_statics.MATERIAL_TEXTURE_KEY_COLORSPACE, 'Non-Color')
    except TypeError:
        pass  # colorspace missing in a custom OCIO config, keep the default
    return image


_SEPARATE_COLOR_OUTPUTS = {'R': 'Red', 'G': 'Green', 'B': 'Blue'}


def build_preview_material(mat, entry: dict, project_dir: str):
    """Rebuilds mat's node tree as a rough preview of the godot material: one image node per manifest texture,
    each channel linked into the Principled BSDF input the manifest names. Emission takes the base color."""
    nearest = entry.get(sge_statics.MATERIAL_KEY_TEXTURE_FILTER) == sge_statics.MATERIAL_TEXTURE_FILTER_NEAREST
    textures = entry.get(sge_statics.MATERIAL_KEY_TEXTURES)
    textures = [t for t in textures if isinstance(t, dict)] if isinstance(textures, list) else []

    if not mat.use_nodes:
        mat.use_nodes = True  # always on (and deprecated) in Blender 5.0+
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    out.location = (300, 0)
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (0, 0)
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    y = 300
    for texture in textures:
        image = _load_texture_image(texture, project_dir)
        outputs = texture.get(sge_statics.MATERIAL_TEXTURE_KEY_OUTPUTS)
        if image is None or not isinstance(outputs, list):
            continue

        tex = nodes.new('ShaderNodeTexImage')
        tex.label = image.name
        tex.location = (-900, y)
        tex.image = image
        tex.interpolation = 'Closest' if nearest else 'Linear'
        split = None  # Separate Color node, made on the first R/G/B output

        for output in outputs:
            if not isinstance(output, dict):
                continue
            channel = output.get(sge_statics.MATERIAL_OUTPUT_KEY_CHANNEL)
            input_name = output.get(sge_statics.MATERIAL_OUTPUT_KEY_INPUT)
            if input_name not in bsdf.inputs:
                print(f"[Godot Loader] {mat.name}: the Principled BSDF has no input {input_name!r}")
                continue

            if channel == 'Color':
                socket = tex.outputs['Color']
            elif channel == 'A':
                socket = tex.outputs['Alpha']
            elif channel in _SEPARATE_COLOR_OUTPUTS:
                if split is None:
                    split = nodes.new('ShaderNodeSeparateColor')
                    split.location = (-550, y)
                    links.new(tex.outputs['Color'], split.inputs['Color'])
                socket = split.outputs[_SEPARATE_COLOR_OUTPUTS[channel]]
            else:
                print(f"[Godot Loader] {mat.name}: unknown channel {channel!r}")
                continue

            if output.get(sge_statics.MATERIAL_OUTPUT_KEY_NORMAL_MAP):
                normal_map = nodes.new('ShaderNodeNormalMap')
                normal_map.location = (-300, y)
                links.new(socket, normal_map.inputs['Color'])
                socket = normal_map.outputs['Normal']
            links.new(socket, bsdf.inputs[input_name])
        y -= 300

    # emission strength alone shows nothing while Emission Color is black
    if bsdf.inputs['Emission Strength'].is_linked:
        if bsdf.inputs['Base Color'].is_linked:
            links.new(bsdf.inputs['Base Color'].links[0].from_socket, bsdf.inputs['Emission Color'])
        else:
            bsdf.inputs['Emission Color'].default_value = (1.0, 1.0, 1.0, 1.0)


def get_preview_material(res_path: str, project_dir: str):
    """The bpy material previewing res_path: the one already storing that path, or a new one named after it.
    Its node tree is (re)built from the manifest."""
    entry = MATERIALS.get(res_path, {})
    mat = next((m for m in bpy.data.materials
                if m.library is None and not is_link_only(m) and get_material_godot_path(m) == res_path), None)
    if mat is None:
        mat = bpy.data.materials.new(material_name(res_path, entry))
        mat[sge_statics.SGE_MATERIAL_GODOT_PATH] = res_path
    if entry:
        build_preview_material(mat, entry, project_dir)
    return mat


def rebuild_preview_materials(project_dir: str) -> int:
    """Rebuilds the node tree of every preview material whose stored path is in the manifest. Returns how many."""
    count = 0
    for mat in bpy.data.materials:
        entry = MATERIALS.get(get_material_godot_path(mat))
        if entry and mat.library is None and not is_link_only(mat):
            build_preview_material(mat, entry, project_dir)
            count += 1
    return count


def assign_godot_material(obj, res_path: str, project_dir: str):
    """Puts the preview material of res_path into obj's active material slot (adds a slot if there is none).
    An empty res_path clears the stored path from the slot's material instead, unless that one is link-only."""
    if not res_path:
        mat = obj.active_material
        if mat and not is_link_only(mat) and sge_statics.SGE_MATERIAL_GODOT_PATH in mat.keys():
            del mat[sge_statics.SGE_MATERIAL_GODOT_PATH]  # None: export no key at all
        return

    mat = get_preview_material(res_path, project_dir)
    if not obj.material_slots:
        obj.data.materials.append(mat)
        obj.active_material_index = 0
    else:
        obj.material_slots[obj.active_material_index].material = mat


def material_problem(res_path: str) -> str:
    """Why res_path isn't a material in the loaded manifest, or "" if it is (or nothing is stored)."""
    if not res_path:
        return ""
    if not res_path.startswith("res://"):
        return f"not a res:// path: {res_path}"
    if res_path not in MATERIALS:
        return f"not in the godot material list (renamed or deleted?): {res_path}"
    return ""
