# Shared functions for posing the fighter, used by every add_ script in this folder.
# This file does nothing when run by itself. Each move keeps its own angles, positions
# and timing in its own script.
#
# Directions: the fighter faces -Y, its left side is +X, and up is +Z.
# Side is "L" for the fighter's left and "R" for its right.

import math
import sys

import bpy
from mathutils import Matrix

# ---------- Starting and saving an animation ----------

def stop_if_exists(animation_name):
    if animation_name in bpy.data.actions:
        sys.exit(f"{animation_name} already exists. Adding it again would erase your changes, so nothing was changed.")


def show_stance(rig):
    rig.animation_data.action = bpy.data.actions["stance"]
    bpy.context.scene.frame_set(1)


def create_animation(rig, animation_name):
    """Adds an empty animation. Everything saved after this goes into it."""
    animation = bpy.data.actions.new(animation_name)
    # Keeps the animation in the file even when another one is being edited
    animation.use_fake_user = True
    rig.animation_data.action = animation


def read_pose(rig):
    return {
        bone.name: (bone.location.copy(), bone.rotation_quaternion.copy())
        for bone in rig.pose.bones
    }


def save_bone(rig, bone_name, frame, location, rotation):
    bone = rig.pose.bones[bone_name]
    bone.location = location
    bone.rotation_quaternion = rotation
    bone.keyframe_insert("location", frame=frame)
    bone.keyframe_insert("rotation_quaternion", frame=frame)


def save_pose(rig, pose, frame):
    for bone_name, (location, rotation) in pose.items():
        save_bone(rig, bone_name, frame, location, rotation)


# ---------- Posing ----------

def turn_bone(rig, bone_name, degrees):
    """Turns a bone left or right around its own start, without moving it."""
    # Makes Blender apply the turns of the bones below this one first
    bpy.context.view_layer.update()
    bone = rig.pose.bones[bone_name]
    turn = Matrix.Rotation(math.radians(degrees), 3, "Z")
    new_rotation = turn @ bone.matrix.to_3x3()
    bone.matrix = Matrix.Translation(bone.head) @ new_rotation.to_4x4()


def raise_shoulder(rig, side, degrees):
    shoulder = rig.pose.bones[f"shoulder_{side}"]
    shoulder.rotation_quaternion = Matrix.Rotation(math.radians(degrees), 3, "X").to_quaternion()


def move_handle(handle, position, rotation):
    previous_rotation = handle.rotation_quaternion.copy()
    handle.matrix = Matrix.Translation(position) @ rotation.to_4x4()

    # The same rotation can be stored with either sign. If the sign doesn't match the one before,
    # the handle turns the long way round, which bends and twists the wrist.
    if handle.rotation_quaternion.dot(previous_rotation) < 0:
        handle.rotation_quaternion.negate()


def place_handle(rig, handle_name, position, turn):
    """Moves a handle and turns it by these degrees, starting from the T-pose."""
    handle = rig.pose.bones[handle_name]
    rest_rotation = handle.bone.matrix_local.to_3x3()
    new_rotation = Matrix.Rotation(math.radians(turn), 3, "Z") @ rest_rotation
    move_handle(handle, position, new_rotation)


def turn_guard_arm(rig, side, chest_in_guard, fist_follow):
    """Turns the arm that isn't punching along with the chest, so it doesn't stay behind.
    Fist_follow is how far its fist travels with the shoulder: 0 stays in place, 1 goes all the way."""
    bpy.context.view_layer.update()
    chest_movement = rig.pose.bones["chest"].matrix @ chest_in_guard.inverted()

    elbow = rig.pose.bones[f"handle_elbow_{side}"]
    moved_elbow = chest_movement @ elbow.matrix
    move_handle(elbow, moved_elbow.translation, moved_elbow.to_3x3())

    fist = rig.pose.bones[f"handle_hand_{side}"]
    moved_fist = chest_movement @ fist.matrix
    fist_position = fist.matrix.translation.lerp(moved_fist.translation, fist_follow)
    move_handle(fist, fist_position, moved_fist.to_3x3())


def pivot_foot(rig, side, foot_in_guard, toes_position, turn, heel_lift):
    """Turns the foot and lifts its heel, by these degrees. Its toes stay in place on the ground."""
    turn_rotation = Matrix.Rotation(math.radians(turn), 4, "Z")
    # Negative, because the axis across the foot points to the fighter's right
    across_foot = foot_in_guard.col[0].to_3d()
    lift_rotation = Matrix.Rotation(math.radians(-heel_lift), 4, across_foot)
    move_toes_to_center = Matrix.Translation(-toes_position)
    move_toes_back = Matrix.Translation(toes_position)

    pivoted_foot = move_toes_back @ turn_rotation @ lift_rotation @ move_toes_to_center @ foot_in_guard
    move_handle(rig.pose.bones[f"handle_foot_{side}"], pivoted_foot.translation, pivoted_foot.to_3x3())


def save_half_pivot(rig, side, foot_in_guard, toes_position, turn, heel_lift, frame):
    """Saves the foot halfway through its pivot, because its toes would slide on the ground without it."""
    pivot_foot(rig, side, foot_in_guard, toes_position, turn / 2, heel_lift / 2)
    foot = rig.pose.bones[f"handle_foot_{side}"]
    save_bone(rig, foot.name, frame, foot.location.copy(), foot.rotation_quaternion.copy())


def keep_fist_from_rolling(rig, side, fist_in_guard, frame):
    """Points the fist along the forearm at this frame, without rolling it."""
    bpy.context.scene.frame_set(frame)
    fist = rig.pose.bones[f"handle_hand_{side}"]
    forearm_direction = rig.pose.bones[f"forearm_{side}"].vector
    # Bones point along their own Y axis
    guard_direction = fist_in_guard.col[1]

    swing = guard_direction.rotation_difference(forearm_direction).to_matrix()
    move_handle(fist, fist.head, swing @ fist_in_guard)
    fist.keyframe_insert("rotation_quaternion", frame=frame)
