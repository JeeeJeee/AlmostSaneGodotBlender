import importlib.util
import os
import sys
import traceback
from . import api
from . import sge_statics
from .godot import godot_helpers
from .object import object_export_types

# extension files import the api under this name
API_MODULE_NAME = 'almost_sane_exporter'

# [(res path, module)] in load order
LOADED = []
# one line per extension that failed to load
ERRORS = []


def register():
    sys.modules[API_MODULE_NAME] = api


def unregister():
    unload_all()
    sys.modules.pop(API_MODULE_NAME, None)


def reload_all():
    """Unloads every extension and loads the ones the godot project lists now. Call after loading the project."""
    unload_all()
    project_dir = godot_helpers.get_project_dir()
    for res_path in godot_helpers.GODOT_BLENDER_EXTENSIONS:
        _load(res_path, project_dir)


def unload_all():
    for res_path, module in reversed(LOADED):
        try:
            if hasattr(module, 'unregister'):
                module.unregister()
        except Exception:
            print(f'[Extensions] {res_path}: unregister failed')
            traceback.print_exc()
        object_export_types.remove_types(getattr(module, 'EXPORT_TYPES', []))
        sys.modules.pop(module.__name__, None)
    LOADED.clear()
    ERRORS.clear()


def get_export_problems(objects, context) -> list[str]:
    problems = []
    for res_path, module in LOADED:
        if not hasattr(module, 'get_export_problems'):
            continue
        try:
            problems.extend(module.get_export_problems(objects, context))
        except Exception as e:
            traceback.print_exc()
            problems.append(f'{os.path.basename(res_path)} failed to check the export: {e}')
    return problems


def _load(res_path: str, project_dir: str):
    abs_path = godot_helpers.res_to_abs(res_path, project_dir)
    if not abs_path or not os.path.isfile(abs_path):
        _error(res_path, 'file not found')
        return

    name = f'{API_MODULE_NAME}_ext_{len(LOADED)}_{os.path.splitext(os.path.basename(abs_path))[0]}'
    module = None
    # no __pycache__ folder next to the file, it lives in the godot project
    dont_write_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(name, abs_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        object_export_types.add_types(getattr(module, 'EXPORT_TYPES', []))
        if hasattr(module, 'register'):
            module.register()
    except Exception as e:
        traceback.print_exc()
        if module is not None:
            object_export_types.remove_types(getattr(module, 'EXPORT_TYPES', []))
        sys.modules.pop(name, None)
        _error(res_path, str(e))
        return
    finally:
        sys.dont_write_bytecode = dont_write_bytecode

    LOADED.append((res_path, module))
    print(f'[Extensions] loaded {res_path}')


def _error(res_path: str, message: str):
    print(f'[Extensions] {res_path}: {message}')
    ERRORS.append(f'{os.path.basename(res_path)}: {message}')
