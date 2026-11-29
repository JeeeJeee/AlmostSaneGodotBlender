import bpy

# Blender 5.0+ only allows blend relative "//" paths on path properties that opt in with this flag.
# Older versions don't know the flag and fail to register the property if it's passed.
PATH_PROP_OPTIONS = {'PATH_SUPPORTS_BLEND_RELATIVE'} if bpy.app.version >= (5, 0, 0) else set()

def LayoutSection(layout, PropName, PropLabel, shouldEmboss = False):
    scene = bpy.context.scene

    if not hasattr(scene, PropName):
        raise AttributeError(f"Scene has no property '{PropName}'")

    expanded = getattr(scene, PropName)
    
    tria_icon = "TRIA_DOWN" if expanded else "TRIA_RIGHT"
    layout.row().prop(scene, PropName, icon=tria_icon, icon_only=True, text=PropLabel, emboss=shouldEmboss)
    return expanded

def ActiveModeIs(targetMode):
    # Return True is active mode ==
    obj = bpy.context.active_object
    if obj is not None:
        if obj.mode == targetMode:
            return True
    return False

# can be used to post errors when not inside some operator
def report_error(title : str, message : str):
    def draw(self, context):
        self.layout.label(text=message)
    bpy.context.window_manager.popup_menu(draw, title=title, icon='ERROR')
#Example
# sge_utils.report_error('Room Collision Error', f"Object: {obj.name} should be a collider of some kind before being made a RoomCollision")

def setMaterial(mat, obj:bpy.types.Object):
    obj.data.materials.clear()
    obj.active_material_index = 0
    obj.data.materials.append(mat)