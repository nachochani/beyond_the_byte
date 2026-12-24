
import bpy
import math


def create_control(name, location, parent):

    control = bpy.data.objects.new(name, None)

    bpy.context.scene.collection.objects.link(control)

    control.empty_display_type = "PLAIN_AXES"
    control.empty_display_size = 0.25

    control.parent = parent
    control.location = location

    bpy.context.view_layer.update()

    return control


def reparent(obj, parent):

    # Conservar la posicion visual del objeto
    bpy.context.view_layer.update()

    matrix = obj.matrix_world.copy()

    obj.parent = parent
    obj.matrix_world = matrix

    bpy.context.view_layer.update()


def setup_character_rig(root):

    parts = list(root.children)

    # Controles principales
    head = create_control(
        "Head control",
        (0, 0, 2.48),
        root
    )

    crown = create_control(
        "Crown control",
        (0, 0, 1.19),
        head
    )

    right_arm = create_control(
        "Right arm control",
        (-0.72, 0, 2.15),
        root
    )

    left_arm = create_control(
        "Left arm control",
        (0.72, 0, 2.15),
        root
    )

    eyes = []

    head_parts = (
        "Hair base",
        "Face",
        "Ear",
        "Eye",
        "Eyebrow",
        "Nose",
        "Beard",
        "Moustache",
        "Mouth"
    )

    crown_parts = (
        "Golden crown",
        "Crown point",
        "Crown ornament"
    )

    for obj in parts:

        name = obj.name

        if name.startswith(crown_parts):

            reparent(obj, crown)

        elif name.startswith(head_parts):

            reparent(obj, head)

            if name.startswith("Eye") and not name.startswith("Eyebrow"):
                eyes.append(obj)

        elif name.startswith(("Arm", "Hand")):

            if obj.location.x < 0:
                reparent(obj, right_arm)
            else:
                reparent(obj, left_arm)

    return {
        "root": root,
        "head": head,
        "crown": crown,
        "right_arm": right_arm,
        "left_arm": left_arm,
        "eyes": eyes
    }


def animate_rotation(obj, frame, rotation):

    obj.rotation_euler = tuple(
        math.radians(angle)
        for angle in rotation
    )

    obj.keyframe_insert(
        "rotation_euler",
        frame=frame
    )


def animate_location(obj, frame, location):

    obj.location = location

    obj.keyframe_insert(
        "location",
        frame=frame
    )


def animate_blink(eyes, frame):

    for eye in eyes:

        original = eye.scale.copy()

        eye.scale = original
        eye.keyframe_insert("scale", frame=frame - 3)

        eye.scale.z = original.z * 0.05
        eye.keyframe_insert("scale", frame=frame)

        eye.scale = original
        eye.keyframe_insert("scale", frame=frame + 3)
