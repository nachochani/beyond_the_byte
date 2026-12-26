
import bpy
import sys
import math

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "assets" / "characters"))
sys.path.insert(0, str(ROOT / "assets" / "props"))
sys.path.insert(0, str(ROOT / "assets" / "environments"))

from studio_environment import create_studio_environment

from viking import material

from electronic_devices import (
    create_phone,
    create_laptop,
    create_headphones,
    control
)

OUTPUT = ROOT / "episodes" / "001_bluetooth" / "renders"
OUTPUT.mkdir(parents=True, exist_ok=True)

# Limpiar escena
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100

scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 300

# Material luminoso
glow = bpy.data.materials.new("Connection cyan")
glow.use_nodes = True

nodes = glow.node_tree.nodes
nodes.clear()

emission = nodes.new("ShaderNodeEmission")

emission.inputs["Color"].default_value = (
    0.005, 0.35, 1.0, 1
)

emission.inputs["Strength"].default_value = 2.5

output = nodes.new("ShaderNodeOutputMaterial")

glow.node_tree.links.new(
    emission.outputs[0],
    output.inputs["Surface"]
)

def create_glow_material(name, color, strength):

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    emission = nodes.new("ShaderNodeEmission")

    emission.inputs["Color"].default_value = (*color, 1)
    emission.inputs["Strength"].default_value = strength

    output = nodes.new("ShaderNodeOutputMaterial")

    mat.node_tree.links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    return mat


connection_glow = create_glow_material(
    "Connection blue",
    (0.015, 0.15, 0.65),
    0.85
)

pulse_glow = create_glow_material(
    "Signal pulse",
    (0.35, 0.85, 1.0),
    4.0
)

def line(name, points, thickness, parent=None, line_material = None):

    curve = bpy.data.curves.new(name, type="CURVE")

    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 4
    curve.use_fill_caps = True

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, position in zip(spline.points, points):

        point.co = (*position, 1)

    obj = bpy.data.objects.new(name, curve)

    bpy.context.collection.objects.link(obj)

    obj.data.materials.append(
        line_material if line_material is not None else glow
    )

    if parent:
        obj.parent = parent

    return obj


def scale_key(obj, frame, scale):

    obj.scale = (scale,) * 3
    obj.keyframe_insert("scale", frame=frame)


# ==========================================
# SIMBOLO CENTRAL
# ==========================================

symbol = control("Bluetooth symbol")
symbol.location = (0, -0.35, 3.05)

line(
    "Vertical",
    [(0, 0, -0.75), (0, 0, 0.75)],
    0.055, symbol
)

line(
    "Upper rune",
    [
        (-0.42, 0, -0.42),
        (0.38, 0, 0.38),
        (0, 0, 0.75)
    ],
    0.055, symbol
)

line(
    "Lower rune",
    [
        (-0.42, 0, 0.42),
        (0.38, 0, -0.38),
        (0, 0, -0.75)
    ],
    0.055, symbol
)

for frame, scale in [
    (1, 0),
    (25, 0.95),
    (40, 0.85),
    (250, 0.85),
    (300, 1.0)
]:

    scale_key(symbol, frame, scale)


# ==========================================
# DISPOSITIVOS
# ==========================================

phone = create_phone()
laptop = create_laptop()
headphones = create_headphones()

phone.rotation_euler.y = math.radians(-12)
phone.rotation_euler.z = math.radians(-12)

laptop.rotation_euler.z = math.radians(15)

headphones.rotation_euler.z = math.radians(-8)

devices = [
    (phone, (-1.35, 0, 4.90), 0.85, 30),
    (laptop, (1.25, 0, 4.30), 0.85, 60),
    (headphones, (0, 0, 0.85), 0.95, 90)
]

for obj, position, scale, delay in devices:

    obj.location = position

    for frame, value in [
        (1, 0),
        (delay, 0),
        (delay + 20, scale * 1.12),
        (delay + 32, scale)
    ]:

        scale_key(obj, frame, value)

    # Movimiento de flotacion
    for frame in range(1, 301, 10):

        z = position[2] + math.sin(
            frame * 0.045
        ) * 0.09

        obj.location = (
            position[0],
            position[1],
            z
        )

        obj.keyframe_insert(
            "location", frame=frame
        )


# ==========================================
# CONEXIONES ANIMADAS
# ==========================================

center = Vector((0, 0.25, 3.05))

for index, (_, position, _, delay) in enumerate(devices):

    end = Vector(position)

    if index == 2:
        end.z += 1.05

    points = []

    for i in range(64):

        t = i / 63

        point = center.lerp(end, t)

        point.y += math.sin(math.pi * t) * 0.30

        points.append(tuple(point))

    connection = line(
        f"Connection {index}",
        points,
        0.016,
        line_material=connection_glow
    )

    for frame, value in [
        (1, 0),
        (delay + 15, 0),
        (delay + 50, 1),
        (300, 1)
    ]:

        connection.data.bevel_factor_end = value

        connection.data.keyframe_insert(
            "bevel_factor_end",
            frame=frame
        )

    # Pulso que recorre la conexion
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.065
    )

    pulse = bpy.context.object
    pulse.name = f"Signal pulse {index}"
    pulse.data.materials.append(pulse_glow)

    for frame in range(1, 301):

        start_frame = delay + 50

        if frame < start_frame:

            pulse.scale = (0, 0, 0)
            pulse.location = center

        else:

            t = ((frame - start_frame) % 60) / 59

            point = center.lerp(end, t)
            point.y += math.sin(math.pi * t) * 0.30

            pulse.location = point

            size = math.sin(math.pi * t)

            pulse.scale = (size,) * 3

        pulse.keyframe_insert(
            "location", frame=frame
        )

        pulse.keyframe_insert(
            "scale", frame=frame
        )


# ==========================================
# ESCENARIO
# ==========================================

floor = material(
    "Studio floor",
    (0.012, 0.035, 0.085),
    roughness=0.75
)

bpy.ops.mesh.primitive_plane_add(
    size=200,
    location=(0, 0, -0.025)
)

floor_obj = bpy.context.object
floor_obj.data.materials.append(floor)


def aim(obj, target):

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()


def area_light(name, location, power, color, size):

    bpy.ops.object.light_add(
        type="AREA",
        location=location
    )

    light = bpy.context.object
    light.name = name

    light.data.energy = power
    light.data.color = color
    light.data.size = size

    aim(light, (0, 0, 3))


area_light(
    "Key", (-4, -5, 8),
    850, (0.85, 0.95, 1), 5
)

area_light(
    "Rim", (4, 4, 7),
    1000, (0.18, 0.45, 1), 4
)

area_light(
    "Fill", (4, -4, 5),
    350, (0.7, 0.85, 1), 4
)

scene.world.color = (0.012, 0.018, 0.035)

# Camara
bpy.ops.object.camera_add(
    location=(0, -14, 6.5)
)

camera = bpy.context.object
camera.data.type = "ORTHO"

scene.camera = camera

aim(camera, (0, 0, 3.1))

for frame, zoom in [
    (1, 10.5),
    (150, 10),
    (300, 9.5)
]:

    camera.data.ortho_scale = zoom

    camera.data.keyframe_insert(
        "ortho_scale", frame=frame
    )

# ==========================================
# TECHNOLOGY STUDIO
# ==========================================

studio = create_studio_environment(
    floor_z=-0.025,
    frame_end=300,
    particle_count=180,
    existing_floor=floor_obj,
    seed=42,
    holograms=False,
    background_halo=True,
    energy_bursts=False,
    circuits=False
)

# ==========================================
# GUARDAR Y RENDERIZAR PRUEBAS
# ==========================================

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(180)

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "connected_devices_v3.blend")
)

for frame in [25, 60, 90, 120, 180, 270]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"connected_devices_v3_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Escena de dispositivos V3 generada correctamente")