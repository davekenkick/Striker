# Adds a rough "jab" animation to fighter.blend: a straight punch with the lead hand
# from the orthodox stance and back. The feet stay planted.
# Only orthodox is animated. The export script mirrors it for southpaw.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/add_jab.py

import math
import sys

import bpy
from mathutils import Matrix, Vector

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


def read_pose(rig):
    return {
        bone.name: (bone.location.copy(), bone.rotation_quaternion.copy())
        for bone in rig.pose.bones
    }


def save_pose(rig, pose, frame):
    for bone_name, (location, rotation) in pose.items():
        bone = rig.pose.bones[bone_name]
        bone.location = location
        bone.rotation_quaternion = rotation
        bone.keyframe_insert("location", frame=frame)
        bone.keyframe_insert("rotation_quaternion", frame=frame)


def turn_bone(rig, bone_name, degrees):
    """Turns a bone left or right around its own start, without moving it."""
    # Makes Blender apply the turns of the bones below this one first
    bpy.context.view_layer.update()
    bone = rig.pose.bones[bone_name]
    turn = Matrix.Rotation(math.radians(degrees), 3, "Z")
    new_rotation = turn @ bone.matrix.to_3x3()
    bone.matrix = Matrix.Translation(bone.head) @ new_rotation.to_4x4()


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


def turn_rear_arm(rig, chest_in_guard):
    """Turns the rear arm along with the chest, so it doesn't stay behind when the shoulder moves."""
    bpy.context.view_layer.update()
    chest_movement = rig.pose.bones["chest"].matrix @ chest_in_guard.inverted()

    elbow = rig.pose.bones["handle_elbow_R"]
    moved_elbow = chest_movement @ elbow.matrix
    move_handle(elbow, moved_elbow.translation, moved_elbow.to_3x3())

    fist = rig.pose.bones["handle_hand_R"]
    moved_fist = chest_movement @ fist.matrix
    fist_position = fist.matrix.translation.lerp(moved_fist.translation, REAR_FIST_FOLLOW)
    move_handle(fist, fist_position, moved_fist.to_3x3())


def pose_extended_jab(rig):
    chest_in_guard = rig.pose.bones["chest"].matrix.copy()
    for bone_name, degrees in BODY_TURNS.items():
        turn_bone(rig, bone_name, degrees)
    turn_rear_arm(rig, chest_in_guard)

    shoulder = rig.pose.bones["shoulder_L"]
    shoulder.rotation_quaternion = Matrix.Rotation(math.radians(SHOULDER_RAISE), 3, "X").to_quaternion()

    # In the T-pose the left hand points sideways with the palm down,
    # so a quarter turn points it at the opponent
    place_handle(rig, "handle_hand_L", WRIST_POSITION, turn=-90)
    place_handle(rig, "handle_elbow_L", ELBOW_HANDLE_POSITION, turn=0)


def keep_fist_from_rolling(rig, fist_in_guard, frame):
    """Points the fist along the forearm at this frame, without rolling it."""
    bpy.context.scene.frame_set(frame)
    fist = rig.pose.bones["handle_hand_L"]
    forearm_direction = rig.pose.bones["forearm_L"].vector
    # Bones point along their own Y axis
    guard_direction = fist_in_guard.col[1]

    swing = guard_direction.rotation_difference(forearm_direction).to_matrix()
    move_handle(fist, fist.head, swing @ fist_in_guard)
    fist.keyframe_insert("rotation_quaternion", frame=frame)


def main():
    if ANIMATION_NAME in bpy.data.actions:
        sys.exit(f"{ANIMATION_NAME} already exists. Adding it again would erase your changes, so nothing was changed.")

    rig = bpy.data.objects["fighter"]
    stance = bpy.data.actions["stance"]
    rig.animation_data.action = stance
    bpy.context.scene.frame_set(1)

    guard_pose = read_pose(rig)
    fist_in_guard = rig.pose.bones["handle_hand_L"].matrix.to_3x3()
    pose_extended_jab(rig)
    extended_pose = read_pose(rig)

    animation = bpy.data.actions.new(ANIMATION_NAME)
    # Keeps the animation in the file even when another one is being edited
    animation.use_fake_user = True
    rig.animation_data.action = animation

    save_pose(rig, guard_pose, START)
    save_pose(rig, extended_pose, ARM_EXTENDED)
    save_pose(rig, extended_pose, ARM_RETURNS)
    save_pose(rig, guard_pose, END)
    keep_fist_from_rolling(rig, fist_in_guard, FIST_STARTS_ROLLING)
    keep_fist_from_rolling(rig, fist_in_guard, FIST_ROLLED_BACK)

    # Leaves the file showing the stance, as it did before
    rig.animation_data.action = stance
    bpy.context.scene.frame_set(1)

    bpy.ops.wm.save_mainfile()
    print(f"Added {ANIMATION_NAME} to {bpy.data.filepath}")


main()
