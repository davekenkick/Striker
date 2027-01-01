# Adds a rough "cross" animation to fighter.blend: a straight punch with the rear hand
# from the orthodox stance and back. The rear foot pivots and the hips turn through.
# Only orthodox is animated. The export script mirrors it for southpaw.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/animations/add_cross.py

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# Blender doesn't look for posing.py next to this script unless it's told to
sys.path.append(str(Path(__file__).resolve().parent))
import posing

ANIMATION_NAME = "cross"

# Frame numbers. Blender plays 24 frames per second, so the cross takes about 0.6 seconds.
# The body starts turning one frame before the arm goes, because the punch is driven by the hips.
START = 1
ARM_LEAVES = 2
BODY_TURNED = 5
ARM_EXTENDED = 6
ARM_RETURNS = 7
END = 15
# The fist only rolls near the end of the punch: from halfway out until halfway back
FIST_STARTS_ROLLING = (ARM_LEAVES + ARM_EXTENDED) // 2
FIST_ROLLED_BACK = (ARM_RETURNS + END) // 2
# When the rear foot is halfway through its pivot, going out and coming back
FOOT_HALF_TURNED = (START + BODY_TURNED) // 2
FOOT_HALF_BACK = (ARM_RETURNS + END) // 2

# How far each part turns into the punch, in degrees. Positive brings the right shoulder forward.
# A part also turns everything above it, so the neck and head turn back to keep facing the opponent.
BODY_TURNS = {"hips": 35, "spine": 15, "chest": 15, "neck": -30, "head": -35}
# How high the rear shoulder is raised, in degrees. It is 18 in the stance.
SHOULDER_RAISE = 26

# Positions in meters (the fighter faces -Y, its left side is +X, and up is +Z).
# How far the weight moves toward the opponent
HIPS_SHIFT = Vector((0, -0.06, 0))
# The wrist is just within reach, so the arm ends up almost straight.
WRIST_POSITION = Vector((-0.005, -0.754, 1.53))
# The elbow points down and slightly out
ELBOW_HANDLE_POSITION = Vector((-0.55, -0.45, 0.80))

# How far the lead fist travels with the shoulder: 0 stays in place, 1 goes all the way.
# Lower than in the jab, because the chest turns much further and would pull it off the face.
LEAD_FIST_FOLLOW = 0.25

# The rear foot pivots around its toes, which stay on the ground. Angles are in degrees.
REAR_TOES_POSITION = Vector((-0.215, 0, 0))
FOOT_TURN = 38
HEEL_LIFT = 25
# The rear knee turns in along with the foot
KNEE_HANDLE_POSITION = Vector((-0.25, -0.90, 0.45))

# These follow their own timing, one frame behind the body
PUNCHING_ARM = ("shoulder_R", "handle_hand_R", "handle_elbow_R")


def pivot_rear_foot(rig, foot_in_guard, amount):
    """Turns the foot and lifts its heel. Amount is 0 in the guard and 1 when the punch lands."""
    turn = Matrix.Rotation(math.radians(FOOT_TURN * amount), 4, "Z")
    # Negative, because the axis across the foot points to the fighter's right
    across_foot = foot_in_guard.col[0].to_3d()
    lift = Matrix.Rotation(math.radians(-HEEL_LIFT * amount), 4, across_foot)
    move_toes_to_center = Matrix.Translation(-REAR_TOES_POSITION)
    move_toes_back = Matrix.Translation(REAR_TOES_POSITION)

    pivoted_foot = move_toes_back @ turn @ lift @ move_toes_to_center @ foot_in_guard
    posing.move_handle(rig.pose.bones["handle_foot_R"], pivoted_foot.translation, pivoted_foot.to_3x3())


def keep_toes_planted(rig, foot_in_guard, frame):
    """Saves the foot halfway through its pivot, because its toes would slide on the ground without it."""
    foot = rig.pose.bones["handle_foot_R"]
    pivot_rear_foot(rig, foot_in_guard, amount=0.5)
    posing.save_bone(rig, foot.name, frame, foot.location.copy(), foot.rotation_quaternion.copy())


def pose_extended_cross(rig, foot_in_guard):
    chest_in_guard = rig.pose.bones["chest"].matrix.copy()
    hips = rig.pose.bones["hips"]
    hips.matrix = Matrix.Translation(HIPS_SHIFT) @ hips.matrix
    for bone_name, degrees in BODY_TURNS.items():
        posing.turn_bone(rig, bone_name, degrees)
    posing.turn_guard_arm(rig, "L", chest_in_guard, LEAD_FIST_FOLLOW)

    pivot_rear_foot(rig, foot_in_guard, amount=1)
    posing.place_handle(rig, "handle_knee_R", KNEE_HANDLE_POSITION, turn=0)

    posing.raise_shoulder(rig, "R", SHOULDER_RAISE)
    # In the T-pose the right hand points sideways with the palm down,
    # so a quarter turn points it at the opponent
    posing.place_handle(rig, "handle_hand_R", WRIST_POSITION, turn=90)
    posing.place_handle(rig, "handle_elbow_R", ELBOW_HANDLE_POSITION, turn=0)


def main():
    posing.stop_if_exists(ANIMATION_NAME)
    rig = bpy.data.objects["fighter"]
    posing.show_stance(rig)

    guard_pose = posing.read_pose(rig)
    fist_in_guard = rig.pose.bones["handle_hand_R"].matrix.to_3x3()
    foot_in_guard = rig.pose.bones["handle_foot_R"].matrix.copy()
    pose_extended_cross(rig, foot_in_guard)
    extended_pose = posing.read_pose(rig)

    arm_in_guard = {bone_name: guard_pose[bone_name] for bone_name in PUNCHING_ARM}
    extended_arm = {bone_name: extended_pose[bone_name] for bone_name in PUNCHING_ARM}
    extended_body = {
        bone_name: pose for bone_name, pose in extended_pose.items() if bone_name not in PUNCHING_ARM
    }

    posing.create_animation(rig, ANIMATION_NAME)
    posing.save_pose(rig, guard_pose, START)
    posing.save_pose(rig, arm_in_guard, ARM_LEAVES)
    posing.save_pose(rig, extended_body, BODY_TURNED)
    posing.save_pose(rig, extended_arm, ARM_EXTENDED)
    posing.save_pose(rig, extended_pose, ARM_RETURNS)
    posing.save_pose(rig, guard_pose, END)
    posing.keep_fist_from_rolling(rig, "R", fist_in_guard, FIST_STARTS_ROLLING)
    posing.keep_fist_from_rolling(rig, "R", fist_in_guard, FIST_ROLLED_BACK)
    keep_toes_planted(rig, foot_in_guard, FOOT_HALF_TURNED)
    keep_toes_planted(rig, foot_in_guard, FOOT_HALF_BACK)

    # Leaves the file showing the stance, as it did before
    posing.show_stance(rig)
    bpy.ops.wm.save_mainfile()
    print(f"Added {ANIMATION_NAME} to {bpy.data.filepath}")


main()
