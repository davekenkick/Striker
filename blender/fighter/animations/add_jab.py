# Adds a rough "jab" animation to fighter.blend: a straight punch with the lead hand
# from the orthodox stance and back. The feet stay planted.
# Only orthodox is animated. The export script mirrors it for southpaw.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/animations/add_jab.py

import sys
from pathlib import Path

import bpy
from mathutils import Vector

# Blender doesn't look for posing.py next to this script unless it's told to
sys.path.append(str(Path(__file__).resolve().parent))
import posing

ANIMATION_NAME = "jab"

# Frame numbers. Blender plays 24 frames per second, so the jab takes half a second.
START = 1
ARM_EXTENDED = 5
ARM_RETURNS = 6
END = 13
# The fist only rolls near the end of the punch: from halfway out until halfway back
FIST_STARTS_ROLLING = (START + ARM_EXTENDED) // 2
FIST_ROLLED_BACK = (ARM_RETURNS + END) // 2

# How far each part turns into the punch, in degrees. Negative brings the left shoulder forward.
# A part also turns everything above it, so the neck and head turn back to keep facing the opponent.
BODY_TURNS = {"hips": -8, "spine": -6, "chest": -10, "neck": 12, "head": 12}
# How high the lead shoulder is raised, in degrees. It is 18 in the stance.
SHOULDER_RAISE = 26

# Positions in meters (the fighter faces -Y, its left side is +X, and up is +Z).
# The wrist is just within reach, so the arm ends up almost straight.
WRIST_POSITION = Vector((0.005, -0.69, 1.53))
# The elbow points down and slightly out
ELBOW_HANDLE_POSITION = Vector((0.55, -0.45, 0.80))

# How far the rear fist travels with the shoulder: 0 stays in place, 1 goes all the way.
# Halfway keeps it near the face.
REAR_FIST_FOLLOW = 0.5


def pose_extended_jab(rig):
    chest_in_guard = rig.pose.bones["chest"].matrix.copy()
    for bone_name, degrees in BODY_TURNS.items():
        posing.turn_bone(rig, bone_name, degrees)
    posing.turn_guard_arm(rig, "R", chest_in_guard, REAR_FIST_FOLLOW)

    posing.raise_shoulder(rig, "L", SHOULDER_RAISE)
    # In the T-pose the left hand points sideways with the palm down,
    # so a quarter turn points it at the opponent
    posing.place_handle(rig, "handle_hand_L", WRIST_POSITION, turn=-90)
    posing.place_handle(rig, "handle_elbow_L", ELBOW_HANDLE_POSITION, turn=0)


def main():
    posing.stop_if_exists(ANIMATION_NAME)
    rig = bpy.data.objects["fighter"]
    posing.show_stance(rig)

    guard_pose = posing.read_pose(rig)
    fist_in_guard = rig.pose.bones["handle_hand_L"].matrix.to_3x3()
    pose_extended_jab(rig)
    extended_pose = posing.read_pose(rig)

    posing.create_animation(rig, ANIMATION_NAME)
    posing.save_pose(rig, guard_pose, START)
    posing.save_pose(rig, extended_pose, ARM_EXTENDED)
    posing.save_pose(rig, extended_pose, ARM_RETURNS)
    posing.save_pose(rig, guard_pose, END)
    posing.keep_fist_from_rolling(rig, "L", fist_in_guard, FIST_STARTS_ROLLING)
    posing.keep_fist_from_rolling(rig, "L", fist_in_guard, FIST_ROLLED_BACK)

    # Leaves the file showing the stance, as it did before
    posing.show_stance(rig)
    bpy.ops.wm.save_mainfile()
    print(f"Added {ANIMATION_NAME} to {bpy.data.filepath}")


main()
