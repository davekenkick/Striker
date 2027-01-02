# Adds a rough "lead_hook" animation to fighter.blend: a long-range hook to the head with the
# lead hand from the orthodox stance and back, palm down. It starts with a small wind-up,
# and the lead foot pivots as the hips turn.
# Only orthodox is animated. The export script mirrors it for southpaw.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/animations/add_lead_hook.py

import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# Blender doesn't look for posing.py next to this script unless it's told to
sys.path.append(str(Path(__file__).resolve().parent))
import posing

ANIMATION_NAME = "lead_hook"

# Frame numbers. Blender plays 24 frames per second, so the hook takes about 0.7 seconds.
# The app skips the wind-up when the strike before it already turned the body back.
# If WOUND_UP changes, change windUpEnd in src/moves.js too. It is this frame divided by 24.
START = 1
WOUND_UP = 3
ARM_SWINGS_OUT = 5
# The body finishes turning one frame before the fist lands, because the punch is driven by the hips
BODY_TURNED = 6
FIST_LANDS = 7
FIST_PASSES_TARGET = 8
END = 17
# When the lead foot is halfway through its pivot, going out and coming back
FOOT_HALF_TURNED = (WOUND_UP + BODY_TURNED) // 2
FOOT_HALF_BACK = (FIST_PASSES_TARGET + END) // 2

# How far each part turns from the guard, in degrees. Negative brings the left shoulder forward.
# A part also turns everything above it, so the neck and head turn back to keep facing the opponent.
# A bigger wind-up gives more power but shows the punch coming.
WIND_UP_TURNS = {"hips": 4, "spine": 4, "chest": 4, "neck": -6, "head": -6}
BODY_TURNS = {"hips": -30, "spine": -12, "chest": -12, "neck": 24, "head": 30}
# How high the lead shoulder is raised to cover the chin, in degrees. It is 18 in the stance.
SHOULDER_RAISE = 30

# The fist's path: out to the side, across the target, then slightly past it.
# Positions are in meters (the fighter faces -Y, its left side is +X, and up is +Z).
# Turns are in degrees: -90 points the fist at the opponent and -180 points it to the right.
# Each one matches the direction of the forearm at that moment, which keeps the wrist straight.
SWING_WRIST_POSITION = Vector((0.30, -0.50, 1.50))
SWING_FIST_TURN = -86
LANDING_WRIST_POSITION = Vector((0.04, -0.63, 1.53))
LANDING_FIST_TURN = -111
PAST_TARGET_WRIST_POSITION = Vector((-0.06, -0.59, 1.53))
PAST_TARGET_FIST_TURN = -133
# The elbow points out to the side at shoulder height, so the forearm stays level behind the fist
ELBOW_HANDLE_POSITION = Vector((0.90, -0.40, 1.45))

# How far the rear fist travels with the shoulder: 0 stays in place, 1 goes all the way.
REAR_FIST_FOLLOW = 0.25

# The lead foot pivots around its toes, which stay on the ground. Angles are in degrees.
LEAD_TOES_POSITION = Vector((0.09, -0.32, 0))
FOOT_TURN = -45
HEEL_LIFT = 20
# The lead knee turns in along with the foot
KNEE_HANDLE_POSITION = Vector((-0.35, -0.80, 0.45))

# These follow their own timing, one frame behind the body
PUNCHING_ARM = ("shoulder_L", "handle_hand_L", "handle_elbow_L")


def turn_body(rig, turns):
    for bone_name, degrees in turns.items():
        posing.turn_bone(rig, bone_name, degrees)


def pose_wind_up(rig):
    chest_in_guard = rig.pose.bones["chest"].matrix.copy()
    turn_body(rig, WIND_UP_TURNS)
    # The fists stay in the guard, so pulling back doesn't open it
    posing.turn_guard_arm(rig, "L", chest_in_guard, fist_follow=0)
    posing.turn_guard_arm(rig, "R", chest_in_guard, fist_follow=0)


def pose_turned_body(rig, foot_in_guard):
    chest_in_guard = rig.pose.bones["chest"].matrix.copy()
    turn_body(rig, BODY_TURNS)
    posing.turn_guard_arm(rig, "R", chest_in_guard, REAR_FIST_FOLLOW)
    posing.pivot_foot(rig, "L", foot_in_guard, LEAD_TOES_POSITION, FOOT_TURN, HEEL_LIFT)
    posing.place_handle(rig, "handle_knee_L", KNEE_HANDLE_POSITION, turn=0)


def pose_punching_arm(rig, wrist_position, fist_turn):
    posing.raise_shoulder(rig, "L", SHOULDER_RAISE)
    posing.place_handle(rig, "handle_hand_L", wrist_position, fist_turn)
    posing.place_handle(rig, "handle_elbow_L", ELBOW_HANDLE_POSITION, turn=0)


def read_arm(rig):
    pose = posing.read_pose(rig)
    return {bone_name: pose[bone_name] for bone_name in PUNCHING_ARM}


def main():
    posing.stop_if_exists(ANIMATION_NAME)
    rig = bpy.data.objects["fighter"]
    posing.show_stance(rig)

    guard_pose = posing.read_pose(rig)
    foot_in_guard = rig.pose.bones["handle_foot_L"].matrix.copy()
    pose_wind_up(rig)
    wind_up_pose = posing.read_pose(rig)

    posing.show_stance(rig)
    pose_turned_body(rig, foot_in_guard)
    turned_body = {
        bone_name: pose for bone_name, pose in posing.read_pose(rig).items() if bone_name not in PUNCHING_ARM
    }
    pose_punching_arm(rig, SWING_WRIST_POSITION, SWING_FIST_TURN)
    swinging_arm = read_arm(rig)
    pose_punching_arm(rig, LANDING_WRIST_POSITION, LANDING_FIST_TURN)
    landed_arm = read_arm(rig)
    pose_punching_arm(rig, PAST_TARGET_WRIST_POSITION, PAST_TARGET_FIST_TURN)
    arm_past_target = read_arm(rig)

    posing.create_animation(rig, ANIMATION_NAME)
    posing.save_pose(rig, guard_pose, START)
    posing.save_pose(rig, wind_up_pose, WOUND_UP)
    posing.save_pose(rig, swinging_arm, ARM_SWINGS_OUT)
    posing.save_pose(rig, turned_body, BODY_TURNED)
    posing.save_pose(rig, landed_arm, FIST_LANDS)
    posing.save_pose(rig, turned_body, FIST_PASSES_TARGET)
    posing.save_pose(rig, arm_past_target, FIST_PASSES_TARGET)
    posing.save_pose(rig, guard_pose, END)
    for frame in (FOOT_HALF_TURNED, FOOT_HALF_BACK):
        posing.save_half_pivot(rig, "L", foot_in_guard, LEAD_TOES_POSITION, FOOT_TURN, HEEL_LIFT, frame)

    # Leaves the file showing the stance, as it did before
    posing.show_stance(rig)
    bpy.ops.wm.save_mainfile()
    print(f"Added {ANIMATION_NAME} to {bpy.data.filepath}")


main()
