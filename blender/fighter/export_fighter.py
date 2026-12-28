# Exports the fighter and all its animations to public/models/fighter.glb,
# which is the file the web app loads. Run it again after changing fighter.blend.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/export_fighter.py

from pathlib import Path

import bpy

PROJECT_FOLDER = Path(__file__).resolve().parents[2]
OUTPUT_FILE = PROJECT_FOLDER / "public" / "models" / "fighter.glb"

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT_FILE),
    export_format="GLB",
    # Each Blender action becomes its own animation, such as "stance"
    export_animation_mode="ACTIONS",
    # Leaves out the posing handles, which the app doesn't need
    export_def_bones=True,
)
print(f"Exported {OUTPUT_FILE}")
