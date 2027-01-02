# Exports the fighter and all its animations to public/models/fighter.glb,
# which is the file the web app loads. Run it again after changing fighter.blend.
# Animations are made in orthodox only. This script adds the mirrored versions
# to the exported file, and never saves them into fighter.blend.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/export_fighter.py

from pathlib import Path

import bpy

PROJECT_FOLDER = Path(__file__).resolve().parents[2]
OUTPUT_FILE = PROJECT_FOLDER / "public" / "models" / "fighter.glb"

# Name in Blender: (name in the app, name of the mirrored version in the app)
EXPORTED_NAMES = {
    "stance": ("stance_orthodox", "stance_southpaw"),
    "switch_step": ("switch_to_southpaw", "switch_to_orthodox"),
    "jab": ("jab_orthodox", "jab_southpaw"),
    "cross": ("cross_orthodox", "cross_southpaw"),
    "lead_hook": ("lead_hook_orthodox", "lead_hook_southpaw"),
}


def swap_sides(curve):
    """Moves a curve to the matching bone on the other side: forearm_L becomes forearm_R."""
    bone_name = curve.data_path.split('"')[1]
    other_bone_name = bpy.utils.flip_name(bone_name)
    curve.data_path = curve.data_path.replace(f'"{bone_name}"', f'"{other_bone_name}"')


def changes_sign_when_mirrored(curve):
    # Locations are stored as X, Y, Z and rotations as W, X, Y, Z
    if curve.data_path.endswith("location"):
        return curve.array_index == 0
    return curve.array_index in (2, 3)


def flip_sign(curve):
    for keyframe in curve.keyframe_points:
        keyframe.co.y *= -1
        keyframe.handle_left.y *= -1
        keyframe.handle_right.y *= -1


def add_mirrored_copy(animation, name):
    mirrored = animation.copy()
    mirrored.name = name
    for curve in mirrored.layers[0].strips[0].channelbags[0].fcurves:
        swap_sides(curve)
        if changes_sign_when_mirrored(curve):
            flip_sign(curve)


for blender_name, (app_name, mirrored_app_name) in EXPORTED_NAMES.items():
    animation = bpy.data.actions[blender_name]
    add_mirrored_copy(animation, mirrored_app_name)
    animation.name = app_name

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT_FILE),
    export_format="GLB",
    # Each Blender action becomes its own animation, such as "stance_orthodox"
    export_animation_mode="ACTIONS",
    # Leaves out the posing handles, which the app doesn't need
    export_def_bones=True,
)
print(f"Exported {OUTPUT_FILE}")
