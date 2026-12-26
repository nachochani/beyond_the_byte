
import bpy
import sys
import math

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "assets" / "characters"))
sys.path.insert(0, str(ROOT / "assets" / "props"))
sys.path.insert(
    0, str(ROOT / "assets" / "environments")
)

sys.path.insert(
    0, str(ROOT / "assets" / "effects")
)

from viking import material
from engineer import create_engineer
from character_rig import (
    setup_character_rig,
    reparent,
    animate_rotation,
    animate_location,
    animate_blink
)
from retro_computer import create_retro_computer
from retro_office_environment import (
    create_retro_office_environment
)

from crt_effects import animate_crt

from dust_particles import create_dust_particles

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
scene.frame_end = 270

# Retro Office Environment

create_retro_office_environment()

create_dust_particles(
    count=65,
    frame_end=270,
    seed=42
)

# Ingeniero
engineer = create_engineer()

rig = setup_character_rig(engineer)

# Vincular los anteojos a la cabeza
for obj in list(engineer.children):

    if obj.name.startswith("Glasses"):
        reparent(obj, rig["head"])

engineer.location = (-1.05, 0.15, 0)
engineer.scale = (0.88,) * 3
engineer.rotation_euler.z = math.radians(-8)

# Computadora
computer = create_retro_computer()

computer.location = (1.10, 0.10, 0)
computer.scale = (0.80,) * 3
computer.rotation_euler.z = math.radians(8)

animate_crt(
    computer,
    start_frame=1,
    power_on_frame=85,
    frame_end=270
)

# Texto 1996
text_mat = material(
    "Year text",
    (0.035, 0.10, 0.22),
    metallic=0.10,
    roughness=0.4
)

bpy.ops.object.text_add(
    location=(0, -1.5, 3.8),
    rotation=(math.radians(90), 0, 0)
)

year = bpy.context.object
year.name = "Year 1996"

year.data.body = "1996"
year.data.align_x = "CENTER"
year.data.align_y = "CENTER"
year.data.size = 1.0
year.data.extrude = 0.025
year.data.bevel_depth = 0.008
year.data.materials.append(text_mat)

# Orientacion de camara y luces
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

    aim(light, (0, 0, 2))


area_light(
    "Warm key", (-4, -5, 6),
    850, (1.0, 0.84, 0.65), 5
)

area_light(
    "Window light", (-2.05, 2.95, 3.85),
    500, (0.72, 0.85, 1.0), 2
)

area_light(
    "Soft fill", (4, -4, 5),
    300, (1.0, 0.92, 0.80), 4
)

scene.world.color = (0.08, 0.07, 0.06)

# Camara
bpy.ops.object.camera_add(
    location=(1.2, -12, 5.5)
)

camera = bpy.context.object

camera.data.type = "ORTHO"
camera.data.ortho_scale = 10.8

aim(camera, (0, 0, 2.05))

scene.camera = camera


# ==========================================
# ANIMACIONES
# ==========================================

def animate_scale(obj, frame, scale):

    obj.scale = (scale,) * 3
    obj.keyframe_insert("scale", frame=frame)


# Aparicion del año 1996

for frame, scale in [
    (1, 0),
    (10, 0),
    (35, 1.15),
    (45, 1),
    (65, 1),
    (90, 0)
]:

    animate_scale(year, frame, scale)


# Aparicion de la computadora
for frame, z, scale in [
    (1, -2.8, 0),
    (30, -2.8, 0),
    (65, 0.12, 0.85),
    (80, 0, 0.80)
]:

    animate_location(
        computer,
        frame,
        (1.10, 0.10, z)
    )

    animate_scale(computer, frame, scale)


# Aparicion del ingeniero
for frame, scale in [
    (1, 0),
    (55, 0),
    (85, 0.95),
    (100, 0.88)
]:

    animate_scale(engineer, frame, scale)


# Movimiento de cabeza
for frame, rotation in [
    (1, (0, 0, 0)),
    (100, (0, 0, 0)),
    (130, (0, 0, 22)),
    (155, (-6, 0, 22)),
    (185, (-10, 0, 15)),
    (215, (0, 0, 0)),
    (270, (0, 0, 0))
]:

    animate_rotation(
        rig["head"],
        frame,
        rotation
    )


# Parpadeos
for frame in [110, 165, 245]:

    animate_blink(rig["eyes"], frame)


# Gesto hacia la computadora
for frame, rotation in [
    (1, (0, 0, 0)),
    (140, (0, 0, 0)),
    (165, (0, -65, 0)),
    (185, (0, -105, 0)),
    (210, (0, -90, 0)),
    (235, (0, -35, 0)),
    (255, (0, 0, 0))
]:

    animate_rotation(
        rig["left_arm"],
        frame,
        rotation
    )


# ==========================================
# SIMBOLO BLUETOOTH
# ==========================================

symbol_mat = bpy.data.materials.new(
    "Bluetooth emission"
)

symbol_mat.use_nodes = True

nodes = symbol_mat.node_tree.nodes
nodes.clear()

emission = nodes.new("ShaderNodeEmission")

emission.inputs["Color"].default_value = (
    0.015, 0.22, 1.0, 1
)

emission.inputs["Strength"].default_value = 1.5

output = nodes.new("ShaderNodeOutputMaterial")

symbol_mat.node_tree.links.new(
    emission.outputs[0],
    output.inputs["Surface"]
)

# Control general del simbolo
bpy.ops.object.empty_add(
    location=(1.10, -0.30, 3.25)
)

symbol = bpy.context.object
symbol.name = "Bluetooth symbol"


def create_line(name, points):

    curve = bpy.data.curves.new(
        name, type="CURVE"
    )

    curve.dimensions = "3D"
    curve.bevel_depth = 0.055
    curve.bevel_resolution = 4
    curve.use_fill_caps = True

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, coordinates in zip(
        spline.points, points
    ):

        point.co = (*coordinates, 1)

    obj = bpy.data.objects.new(name, curve)

    bpy.context.collection.objects.link(obj)

    obj.parent = symbol
    obj.data.materials.append(symbol_mat)

    return obj


# Linea vertical
create_line(
    "Bluetooth vertical",
    [
        (0, 0, -0.75),
        (0, 0, 0.75)
    ]
)

# Diagonal ascendente
create_line(
    "Bluetooth upper",
    [
        (-0.42, 0, -0.42),
        (0.38, 0, 0.38),
        (0, 0, 0.75)
    ]
)

# Diagonal descendente
create_line(
    "Bluetooth lower",
    [
        (-0.42, 0, 0.42),
        (0.38, 0, -0.38),
        (0, 0, -0.75)
    ]
)


# Aparicion del simbolo

for frame, scale in [
    (1, 0),
    (185, 0),
    (205, 0.75),
    (220, 0.65),
    (245, 0.85),
    (270, 0.95)
]:

    animate_scale(symbol, frame, scale)


# Desplazamiento del simbolo

for frame, location in [
    (1, (1.10, -0.30, 3.25)),
    (220, (1.10, -0.30, 3.25)),
    (245, (0.95, -0.50, 3.45)),
    (270, (0.65, -0.80, 3.50))
]:

    animate_location(
        symbol,
        frame,
        location
    )


# MOVIMIENTO DE CAMARA

for frame, zoom, target in [
    (1, 10.2, (0, 0, 2.65)),
    (80, 9.8, (0, 0, 2.65)),
    (150, 9.5, (0, 0, 2.60)),
    (220, 9.2, (0, 0, 2.55)),
    (270, 8.8, (0, 0, 2.65))
]:

    camera.data.ortho_scale = zoom

    aim(camera, target)

    camera.data.keyframe_insert(
        "ortho_scale",
        frame=frame
    )

    camera.keyframe_insert(
        "rotation_euler",
        frame=frame
    )


# Guardar escena

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(150)

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "bluetooth_origin_v2.blend"
    )
)

# Previews

for frame in [
    40, 80, 110, 150, 185, 225, 270
]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"bluetooth_origin_v2_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Bluetooth Origin V2 generado correctamente")
