# Builds the fighter mannequin in an orthodox kickboxing stance
# and saves it as fighter.blend next to this script.
#
# Run it from the project folder:
#   blender --background --factory-startup --python blender/fighter/build_mannequin.py
#
# Directions: the fighter faces -Y, its left side is +X, and up is +Z.
# Sizes are in meters. The body is built with its arms straight out (a T-pose).

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

OUTPUT_FILE = Path(__file__).resolve().parent / "fighter.blend"

FORWARD = Vector((0, -1, 0))
UP = Vector((0, 0, 1))
# Back and down, about halfway between a punch and a guard, so the shoulder twists less
ELBOW_DIRECTION = Vector((0, 0.8, -0.6))

# Everything named LEFT is mirrored to make the right side, so both sides
# match exactly and poses can be flipped to southpaw later.

# ---------- Body shape ----------
# Each part is a stack of ovals: (center, first radius, second radius).

TORSO_OVALS = [
    ((0, 0.008, 0.865), 0.060, 0.060),
    ((0, 0.010, 0.900), 0.130, 0.095),
    ((0, 0.012, 0.950), 0.171, 0.114),
    ((0, 0.008, 1.020), 0.158, 0.106),
    ((0, 0.000, 1.100), 0.141, 0.095),
    ((0, -0.002, 1.170), 0.134, 0.090),
    ((0, -0.003, 1.250), 0.145, 0.098),
    ((0, -0.004, 1.330), 0.163, 0.108),
    ((0, 0.000, 1.400), 0.172, 0.106),
    ((0, 0.006, 1.450), 0.160, 0.088),
    ((0, 0.010, 1.485), 0.112, 0.068),
    ((0, 0.010, 1.515), 0.066, 0.058),
    ((0, 0.006, 1.560), 0.054, 0.056),
    ((0, 0.000, 1.620), 0.051, 0.055),
    ((0, 0.000, 1.660), 0.045, 0.050),
]

HEAD_OVALS = [
    ((0, -0.040, 1.572), 0.022, 0.028),
    ((0, -0.030, 1.590), 0.046, 0.058),
    ((0, -0.016, 1.625), 0.063, 0.082),
    ((0, -0.006, 1.670), 0.073, 0.095),
    ((0, 0.000, 1.715), 0.077, 0.100),
    ((0, 0.004, 1.755), 0.071, 0.093),
    ((0, 0.006, 1.785), 0.053, 0.070),
    ((0, 0.006, 1.802), 0.026, 0.035),
]

LEFT_ARM_OVALS = [
    ((0.090, 0.004, 1.425), 0.050, 0.055),
    ((0.150, 0.002, 1.425), 0.061, 0.066),
    ((0.200, 0.002, 1.427), 0.057, 0.062),
    ((0.260, 0.004, 1.428), 0.050, 0.054),
    ((0.330, 0.006, 1.430), 0.046, 0.049),
    ((0.400, 0.010, 1.430), 0.041, 0.043),
    ((0.450, 0.012, 1.430), 0.038, 0.039),
    ((0.500, 0.010, 1.430), 0.042, 0.040),
    ((0.550, 0.007, 1.430), 0.040, 0.037),
    ((0.620, 0.003, 1.430), 0.033, 0.029),
    ((0.680, 0.000, 1.430), 0.028, 0.022),
    ((0.710, 0.000, 1.430), 0.029, 0.020),
    ((0.740, 0.000, 1.430), 0.038, 0.018),
    ((0.775, 0.000, 1.430), 0.043, 0.017),
    ((0.800, 0.001, 1.430), 0.043, 0.014),
    ((0.812, 0.002, 1.430), 0.038, 0.010),
]

LEFT_LEG_OVALS = [
    ((0.070, 0.010, 1.060), 0.040, 0.055),
    ((0.080, 0.012, 0.980), 0.068, 0.084),
    ((0.090, 0.010, 0.900), 0.083, 0.097),
    ((0.092, 0.005, 0.840), 0.082, 0.093),
    ((0.092, -0.002, 0.750), 0.074, 0.083),
    ((0.092, -0.007, 0.650), 0.064, 0.072),
    ((0.092, -0.009, 0.560), 0.055, 0.061),
    ((0.092, -0.010, 0.500), 0.051, 0.057),
    ((0.092, 0.000, 0.450), 0.050, 0.054),
    ((0.092, 0.012, 0.380), 0.053, 0.059),
    ((0.092, 0.015, 0.300), 0.047, 0.052),
    ((0.092, 0.013, 0.200), 0.036, 0.040),
    ((0.092, 0.010, 0.120), 0.031, 0.036),
    ((0.092, 0.010, 0.070), 0.032, 0.040),
    ((0.092, 0.010, 0.040), 0.028, 0.036),
]

LEFT_FOOT_OVALS = [
    ((0.092, 0.060, 0.026), 0.014, 0.016),
    ((0.092, 0.048, 0.032), 0.028, 0.030),
    ((0.092, 0.015, 0.041), 0.034, 0.041),
    ((0.093, -0.035, 0.038), 0.036, 0.038),
    ((0.095, -0.085, 0.027), 0.042, 0.027),
    ((0.096, -0.130, 0.020), 0.045, 0.020),
    ((0.095, -0.165, 0.016), 0.040, 0.016),
    ((0.092, -0.190, 0.013), 0.025, 0.011),
]

# Name: (knuckle, tip, thickness at the knuckle, thickness at the tip)
LEFT_FINGERS = {
    "index": ((0.800, -0.032, 1.430), (0.872, -0.046, 1.430), 0.0095, 0.0075),
    "middle": ((0.805, -0.010, 1.430), (0.888, -0.015, 1.430), 0.0098, 0.0078),
    "ring": ((0.802, 0.012, 1.430), (0.878, 0.017, 1.430), 0.0095, 0.0075),
    "pinky": ((0.795, 0.033, 1.430), (0.855, 0.047, 1.430), 0.0085, 0.0068),
    "thumb": ((0.735, -0.026, 1.426), (0.800, -0.080, 1.415), 0.0125, 0.0090),
}
JOINTS_PER_FINGER = 3

# Making a fist, from the knuckle to the fingertip.
# Fingers bend by these degrees. The thumb points along these directions instead,
# because it has to go down past the fingers and then across them.
FIST_FINGER_BENDS = (85, 112, 70)
LEFT_FIST_THUMB_DIRECTIONS = [(0.74, -0.30, -0.60), (0.82, 0.38, -0.42), (0.25, 0.96, 0.05)]

# ---------- Skeleton ----------
# Name: (start, end, parent, direction the bone's Z axis faces)

CENTER_BONES = {
    "hips": ((0, 0.005, 0.94), (0, 0, 1.07), None, FORWARD),
    "spine": ((0, 0, 1.07), (0, 0, 1.22), "hips", FORWARD),
    "chest": ((0, 0, 1.22), (0, 0.010, 1.49), "spine", FORWARD),
    "neck": ((0, 0.010, 1.49), (0, 0, 1.60), "chest", FORWARD),
    "head": ((0, 0, 1.60), (0, 0, 1.80), "neck", FORWARD),
}

# Elbows and knees are slightly bent so they know which way to fold
LEFT_BONES = {
    "shoulder": ((0.03, 0.005, 1.44), (0.165, 0, 1.43), "chest", UP),
    "upper_arm": ((0.165, 0, 1.43), (0.45, 0.010, 1.423), "shoulder", ELBOW_DIRECTION),
    "forearm": ((0.45, 0.010, 1.423), (0.70, 0, 1.43), "upper_arm", ELBOW_DIRECTION),
    "hand": ((0.70, 0, 1.43), (0.80, 0, 1.43), "forearm", UP),
    "thigh": ((0.092, 0.005, 0.93), (0.092, -0.012, 0.50), "hips", FORWARD),
    "shin": ((0.092, -0.012, 0.50), (0.092, 0.010, 0.08), "thigh", FORWARD),
    "foot": ((0.092, 0.010, 0.08), (0.092, -0.13, 0.02), "shin", UP),
}

# Handles for posing. Dragging a hand or foot handle moves the whole limb.
# The elbow and knee handles set which way the joint points.
LEFT_HANDLES = {
    "handle_hand": LEFT_BONES["hand"][:2] + (None, UP),
    "handle_foot": LEFT_BONES["foot"][:2] + (None, UP),
    "handle_elbow": ((0.45, 0.36, 1.16), (0.45, 0.44, 1.16), None, UP),
    "handle_knee": ((0.092, -0.55, 0.50), (0.092, -0.63, 0.50), None, UP),
}


def mirror_point(point):
    x, y, z = point
    return (-x, y, z)


# ---------- Building the body ----------

def add_oval_tube(ovals, direction):
    """Connects a stack of ovals into a closed tube that runs along X, Y or Z."""
    points_per_oval = 16
    vertices = []
    for center, first_radius, second_radius in ovals:
        for index in range(points_per_oval):
            angle = 2 * math.pi * index / points_per_oval
            first = first_radius * math.cos(angle)
            second = second_radius * math.sin(angle)
            offsets = {"X": (0, first, second), "Y": (first, 0, second), "Z": (first, second, 0)}
            vertices.append(Vector(center) + Vector(offsets[direction]))

    faces = []
    for oval_index in range(len(ovals) - 1):
        this_oval = oval_index * points_per_oval
        next_oval = this_oval + points_per_oval
        for index in range(points_per_oval):
            next_index = (index + 1) % points_per_oval
            faces.append((this_oval + index, this_oval + next_index, next_oval + next_index, next_oval + index))

    last_oval = (len(ovals) - 1) * points_per_oval
    faces.append(tuple(range(points_per_oval)))
    faces.append(tuple(range(last_oval, last_oval + points_per_oval)))

    mesh = bpy.data.meshes.new("body_part")
    mesh.from_pydata(vertices, [], faces)
    body_part = bpy.data.objects.new("body_part", mesh)
    bpy.context.collection.objects.link(body_part)

    # Makes every face point outward, which merging the parts depends on
    bpy.context.view_layer.objects.active = body_part
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Curves the skin between the ovals so they don't show as bands
    apply_modifier(body_part, "SUBSURF", levels=3)


def add_finger(knuckle, tip, knuckle_radius, tip_radius):
    knuckle = Vector(knuckle)
    tip = Vector(tip)
    direction = tip - knuckle

    bpy.ops.mesh.primitive_cone_add(
        vertices=16,
        radius1=knuckle_radius,
        radius2=tip_radius,
        depth=direction.length,
        location=(knuckle + tip) / 2,
        rotation=direction.to_track_quat("Z", "Y").to_euler(),
    )
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=knuckle_radius, location=knuckle)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=tip_radius, location=tip)


def add_side_parts(place_on_side):
    def move_ovals(ovals):
        return [(place_on_side(center), first, second) for center, first, second in ovals]

    add_oval_tube(move_ovals(LEFT_ARM_OVALS), "X")
    add_oval_tube(move_ovals(LEFT_LEG_OVALS), "Z")
    add_oval_tube(move_ovals(LEFT_FOOT_OVALS), "Y")
    for knuckle, tip, knuckle_radius, tip_radius in LEFT_FINGERS.values():
        add_finger(place_on_side(knuckle), place_on_side(tip), knuckle_radius, tip_radius)


def apply_modifier(body, modifier_type, **settings):
    modifier = body.modifiers.new("temporary", modifier_type)
    for setting_name, value in settings.items():
        setattr(modifier, setting_name, value)
    bpy.ops.object.modifier_apply(modifier=modifier.name)


def mark_points(body, group_name, belongs_to_group):
    """Names a set of skin points so a modifier can work on just those."""
    chosen_points = [vertex.index for vertex in body.data.vertices if belongs_to_group(vertex.co)]
    group = body.vertex_groups.new(name=group_name)
    group.add(chosen_points, 1.0, "REPLACE")


def create_body():
    add_oval_tube(TORSO_OVALS, "Z")
    add_oval_tube(HEAD_OVALS, "Z")
    add_side_parts(place_on_side=lambda point: point)
    add_side_parts(place_on_side=mirror_point)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    body = bpy.context.object
    body.name = "body"

    # Melts the separate parts into one continuous skin
    apply_modifier(body, "REMESH", mode="VOXEL", voxel_size=0.003)

    # Hands are treated separately: heavy smoothing would shrink the fingers
    # away, and fingers need more detail than the body to bend cleanly
    wrist_x = LEFT_BONES["hand"][0][0]
    mark_points(body, "body", lambda point: abs(point.x) < wrist_x)
    mark_points(body, "hands", lambda point: abs(point.x) >= wrist_x - 0.02)

    apply_modifier(body, "SMOOTH", vertex_group="body", iterations=120)
    apply_modifier(body, "SMOOTH", vertex_group="hands", iterations=8)

    # Keeps the file small enough for the web
    apply_modifier(body, "DECIMATE", ratio=0.3)
    apply_modifier(body, "DECIMATE", vertex_group="body", ratio=0.27)
    # Evens out the stretched triangles that simplifying leaves behind
    apply_modifier(body, "SMOOTH", vertex_group="body", iterations=8)
    body.vertex_groups.clear()

    bpy.ops.object.shade_smooth()
    body.data.materials.append(create_material("body", (0.62, 0.62, 0.70, 1)))
    return body


def create_material(name, color):
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    surface = material.node_tree.nodes["Principled BSDF"]
    surface.inputs["Base Color"].default_value = color
    surface.inputs["Roughness"].default_value = 0.55
    return material


# ---------- Building the skeleton ----------

def add_bone(armature, name, start, end, parent_name, z_axis_direction):
    bone = armature.edit_bones.new(name)
    bone.head = start
    bone.tail = end
    bone.align_roll(z_axis_direction)
    if parent_name:
        bone.parent = armature.edit_bones[parent_name]


def add_bone_pair(armature, name, start, end, parent_name, z_axis_direction):
    parent_is_shared = parent_name is None or parent_name in CENTER_BONES
    left_parent = parent_name if parent_is_shared else f"{parent_name}_L"
    right_parent = parent_name if parent_is_shared else f"{parent_name}_R"
    mirrored_direction = Vector(mirror_point(z_axis_direction))

    add_bone(armature, f"{name}_L", start, end, left_parent, z_axis_direction)
    add_bone(armature, f"{name}_R", mirror_point(start), mirror_point(end), right_parent, mirrored_direction)


def add_finger_bones(armature):
    for finger_name, (knuckle, tip, _, _) in LEFT_FINGERS.items():
        knuckle = Vector(knuckle)
        joint_length = (Vector(tip) - knuckle) / JOINTS_PER_FINGER
        parent_name = "hand"

        for joint_number in range(1, JOINTS_PER_FINGER + 1):
            start = knuckle + joint_length * (joint_number - 1)
            end = start + joint_length
            joint_name = f"{finger_name}_{joint_number}"
            add_bone_pair(armature, joint_name, start, end, parent_name, UP)
            parent_name = joint_name


def create_skeleton():
    armature = bpy.data.armatures.new("fighter")
    rig = bpy.data.objects.new("fighter", armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig

    bpy.ops.object.mode_set(mode="EDIT")
    for name, bone_settings in CENTER_BONES.items():
        add_bone(armature, name, *bone_settings)
    for name, bone_settings in LEFT_BONES.items():
        add_bone_pair(armature, name, *bone_settings)
    add_finger_bones(armature)
    for name, bone_settings in LEFT_HANDLES.items():
        add_bone_pair(armature, name, *bone_settings)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Shows the bones through the body so they can be clicked
    rig.show_in_front = True
    armature.display_type = "STICK"
    return rig


def connect_limb_to_handles(rig, lower_bone, end_bone, end_handle, joint_handle):
    # Bends the limb so its end reaches the handle
    reach = rig.pose.bones[lower_bone].constraints.new("IK")
    reach.target = rig
    reach.subtarget = end_handle
    reach.pole_target = rig
    reach.pole_subtarget = joint_handle
    reach.pole_angle = math.radians(90)
    reach.chain_count = 2

    # Turns the hand or foot the same way as its handle
    match_rotation = rig.pose.bones[end_bone].constraints.new("COPY_ROTATION")
    match_rotation.target = rig
    match_rotation.subtarget = end_handle


def set_up_handles(rig):
    for side in ("L", "R"):
        connect_limb_to_handles(rig, f"forearm_{side}", f"hand_{side}", f"handle_hand_{side}", f"handle_elbow_{side}")
        connect_limb_to_handles(rig, f"shin_{side}", f"foot_{side}", f"handle_foot_{side}", f"handle_knee_{side}")

        for handle_name in LEFT_HANDLES:
            handle = rig.pose.bones[f"{handle_name}_{side}"]
            handle.color.palette = "THEME01" if side == "L" else "THEME04"
            # Handles are only for posing, so they must not pull on the skin
            handle.bone.use_deform = False


def soften_joints(body):
    """Spreads each bend over more skin, so shoulders and hips fold without creasing."""
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
    for bone_name in ("chest", "hips", "shoulder_L", "shoulder_R", "upper_arm_L", "upper_arm_R", "thigh_L", "thigh_R"):
        body.vertex_groups.active = body.vertex_groups[bone_name]
        bpy.ops.object.vertex_group_smooth(group_select_mode="ACTIVE", factor=0.5, repeat=12)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def attach_body_to_skeleton(body, rig):
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    # Blender works out how much each bone moves each part of the skin
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    soften_joints(body)

    # Clicking the body in Blender selects the bones instead of the mesh
    body.hide_select = True


# ---------- Stance ----------

def turn_body_bone(rig, bone_name, turn, lean):
    """Turn is in degrees: negative brings the left shoulder forward.
    Lean is in degrees: positive tips the bone toward the opponent."""
    bpy.context.view_layer.update()
    pose_bone = rig.pose.bones[bone_name]
    rest_rotation = pose_bone.bone.matrix_local.to_3x3()
    turn_rotation = Matrix.Rotation(math.radians(turn), 3, "Z")
    lean_rotation = Matrix.Rotation(math.radians(lean), 3, "X")

    new_rotation = turn_rotation @ lean_rotation @ rest_rotation
    pose_bone.matrix = Matrix.Translation(pose_bone.head) @ new_rotation.to_4x4()


def place_foot(rig, side, toes, turn, heel_lift):
    """The foot turns and lifts around the toes, which stay on the ground."""
    handle = rig.pose.bones[f"handle_foot_{side}"]
    rest_matrix = handle.bone.matrix_local
    rest_toes = Vector((rest_matrix.translation.x, -0.16, 0))

    turn_rotation = Matrix.Rotation(math.radians(turn), 4, "Z")
    lift_rotation = Matrix.Rotation(math.radians(heel_lift), 4, "X")
    move_toes_to_center = Matrix.Translation(-rest_toes)
    move_toes_to_target = Matrix.Translation(Vector((*toes, 0)))

    handle.matrix = move_toes_to_target @ turn_rotation @ lift_rotation @ move_toes_to_center @ rest_matrix


def place_hand(rig, side, wrist, knuckles_direction, back_of_hand_direction):
    y_axis = Vector(knuckles_direction).normalized()
    x_axis = y_axis.cross(Vector(back_of_hand_direction)).normalized()
    z_axis = x_axis.cross(y_axis)
    hand_rotation = Matrix((x_axis, y_axis, z_axis)).transposed()

    handle = rig.pose.bones[f"handle_hand_{side}"]
    handle.matrix = Matrix.Translation(wrist) @ hand_rotation.to_4x4()


def point_joint(rig, handle_name, position):
    handle = rig.pose.bones[handle_name]
    rest_rotation = handle.bone.matrix_local.to_3x3().to_4x4()
    handle.matrix = Matrix.Translation(position) @ rest_rotation


def raise_shoulder(rig, side, degrees):
    shoulder = rig.pose.bones[f"shoulder_{side}"]
    shoulder.rotation_quaternion = Matrix.Rotation(math.radians(degrees), 3, "X").to_quaternion()


def make_fist(rig, side):
    for finger_name in LEFT_FINGERS:
        if finger_name == "thumb":
            continue
        for joint_number, bend in enumerate(FIST_FINGER_BENDS, start=1):
            joint = rig.pose.bones[f"{finger_name}_{joint_number}_{side}"]
            joint.rotation_quaternion = Matrix.Rotation(math.radians(-bend), 3, "X").to_quaternion()
    fold_thumb(rig, side)


def fold_thumb(rig, side):
    previous_rotation = rig.pose.bones[f"thumb_1_{side}"].bone.matrix_local.to_quaternion()
    for joint_number, left_direction in enumerate(LEFT_FIST_THUMB_DIRECTIONS, start=1):
        direction = Vector(left_direction if side == "L" else mirror_point(left_direction))
        joint = rig.pose.bones[f"thumb_{joint_number}_{side}"]
        rest_rotation = joint.bone.matrix_local.to_quaternion()
        rest_direction = joint.bone.tail_local - joint.bone.head_local

        new_rotation = rest_direction.rotation_difference(direction) @ rest_rotation
        # Each joint's rotation is stored relative to the joint before it
        joint.rotation_quaternion = previous_rotation.inverted() @ new_rotation
        previous_rotation = new_rotation


def pose_orthodox_stance(rig):
    # Short stance with the left foot leading and the rear foot turned out
    place_foot(rig, "L", toes=(0.09, -0.32), turn=-8, heel_lift=0)
    place_foot(rig, "R", toes=(-0.215, 0.00), turn=-42, heel_lift=5)
    point_joint(rig, "handle_knee_L", (0.09, -0.90, 0.50))
    point_joint(rig, "handle_knee_R", (-0.60, -0.60, 0.50))

    # Upright, with the hips sunk just enough to soften the knees
    hips = rig.pose.bones["hips"]
    hips.matrix = Matrix.Translation((0, 0, -0.030)) @ hips.bone.matrix_local

    # Fairly square to the opponent, with a rounded upper back, raised shoulders and a tucked chin
    turn_body_bone(rig, "hips", turn=-26, lean=2)
    turn_body_bone(rig, "spine", turn=-24, lean=4)
    turn_body_bone(rig, "chest", turn=-20, lean=14)
    turn_body_bone(rig, "neck", turn=-10, lean=38)
    turn_body_bone(rig, "head", turn=0, lean=21)
    raise_shoulder(rig, "L", degrees=18)
    raise_shoulder(rig, "R", degrees=18)

    # High guard: both fists at eyebrow height, with the lead hand slightly ahead
    place_hand(rig, "L", (0.075, -0.37, 1.520), (-0.10, -0.06, 1), (0.8, -0.6, 0))
    place_hand(rig, "R", (-0.135, -0.32, 1.505), (0.10, -0.06, 1), (-0.8, -0.6, 0))
    point_joint(rig, "handle_elbow_L", (0.30, -0.25, 0.60))
    point_joint(rig, "handle_elbow_R", (-0.38, -0.18, 0.60))
    make_fist(rig, "L")
    make_fist(rig, "R")


def save_pose_as_animation(rig, animation_name):
    animation = bpy.data.actions.new(animation_name)
    # Keeps the animation in the file even when another one is being edited
    animation.use_fake_user = True
    rig.animation_data_create().action = animation

    for pose_bone in rig.pose.bones:
        pose_bone.keyframe_insert("location", frame=1)
        pose_bone.keyframe_insert("rotation_quaternion", frame=1)


# ---------- Main ----------

def main():
    if OUTPUT_FILE.exists():
        sys.exit(f"{OUTPUT_FILE} already exists. Rebuilding would erase your animations, so nothing was changed.")

    bpy.ops.wm.read_factory_settings(use_empty=True)

    body = create_body()
    rig = create_skeleton()
    set_up_handles(rig)
    attach_body_to_skeleton(body, rig)

    pose_orthodox_stance(rig)
    save_pose_as_animation(rig, "stance")

    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_FILE))
    print(f"Saved {OUTPUT_FILE}")


main()
