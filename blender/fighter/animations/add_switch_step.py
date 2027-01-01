# Adds a rough "switch_step" animation to fighter.blend: a walking switch from
# orthodox to southpaw. The rear foot steps forward, then the lead foot steps back.
# Only this direction is animated. The export script mirrors it for the way back.
#
# Run it from the project folder:
#   blender --background blender/fighter/fighter.blend --python blender/fighter/animations/add_switch_step.py

import sys
from pathlib import Path

import bpy
from mathutils import Vector

# Blender doesn't look for posing.py next to this script unless it's told to
sys.path.append(str(Path(__file__).resolve().parent))
import posing

ANIMATION_NAME = "switch_step"

# Frame numbers. Blender plays 24 frames per second, so the switch takes about 0.7 seconds.
START = 1
REAR_FOOT_LANDS = 9
END = 18

# How high the ankle rises during a step, in meters
STEP_HEIGHT = 0.07
# Where the hips move while both feet are in front, in meters (the fighter faces -Y)
HIPS_SHIFT = Vector((0, -0.06, -0.01))


def mirror_pose(pose):
    """Gives each bone the mirrored position and rotation of the bone on the other side."""
    mirrored_pose = {}
    for bone_name in pose:
        location, rotation = pose[bpy.utils.flip_name(bone_name)]
        mirrored_location = location.copy()
        mirrored_location.x *= -1
        mirrored_rotation = rotation.copy()
        mirrored_rotation.y *= -1
        mirrored_rotation.z *= -1
        mirrored_pose[bone_name] = (mirrored_location, mirrored_rotation)
    return mirrored_pose


def move_in_world(rig, bone_name, location, world_offset):
    """Bone locations use the bone's own axes, so the offset is converted to those first."""
    bone_axes = rig.pose.bones[bone_name].bone.matrix_local.to_3x3()
    return location + bone_axes.inverted() @ world_offset


def add_step(rig, foot_name, start_pose, end_pose, lift_off, landing):
    """Keeps the foot planted until lift_off, and planted again after landing."""
    start_location, start_rotation = start_pose[foot_name]
    end_location, end_rotation = end_pose[foot_name]

    middle_location = start_location.lerp(end_location, 0.5)
    raised_location = move_in_world(rig, foot_name, middle_location, Vector((0, 0, STEP_HEIGHT)))
    middle_rotation = start_rotation.slerp(end_rotation, 0.5)
    middle_frame = (lift_off + landing) / 2

    posing.save_bone(rig, foot_name, lift_off, start_location, start_rotation)
    posing.save_bone(rig, foot_name, middle_frame, raised_location, middle_rotation)
    posing.save_bone(rig, foot_name, landing, end_location, end_rotation)


def shift_hips(rig, start_pose, end_pose):
    start_location, start_rotation = start_pose["hips"]
    end_location, end_rotation = end_pose["hips"]

    middle_location = start_location.lerp(end_location, 0.5)
    shifted_location = move_in_world(rig, "hips", middle_location, HIPS_SHIFT)
    middle_rotation = start_rotation.slerp(end_rotation, 0.5)
    posing.save_bone(rig, "hips", REAR_FOOT_LANDS, shifted_location, middle_rotation)


def main():
    posing.stop_if_exists(ANIMATION_NAME)
    rig = bpy.data.objects["fighter"]
    posing.show_stance(rig)

    orthodox_pose = posing.read_pose(rig)
    southpaw_pose = mirror_pose(orthodox_pose)

    posing.create_animation(rig, ANIMATION_NAME)
    posing.save_pose(rig, orthodox_pose, START)
    posing.save_pose(rig, southpaw_pose, END)

    # The feet take turns, so one is always on the ground
    add_step(rig, "handle_foot_R", orthodox_pose, southpaw_pose, lift_off=START, landing=REAR_FOOT_LANDS)
    add_step(rig, "handle_foot_L", orthodox_pose, southpaw_pose, lift_off=REAR_FOOT_LANDS, landing=END)
    shift_hips(rig, orthodox_pose, southpaw_pose)

    # Leaves the file showing the stance, as it did before
    posing.show_stance(rig)
    bpy.ops.wm.save_mainfile()
    print(f"Added {ANIMATION_NAME} to {bpy.data.filepath}")


main()
