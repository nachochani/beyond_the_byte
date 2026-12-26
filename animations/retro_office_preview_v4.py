import bpy
import sys
import math

from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

for folder in [
    "characters",
    "props",
    "environments",
    "effects"
]:

    sys.path.insert(
        0, str(ROOT / "assets" / folder)
    )

from engineer import create_engineer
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

# Entorno

create_retro_office_environment()

create_dust_particles(
    count=65,
    frame_end=270,
    seed=42
)

# Ingeniero

engineer = create_engineer()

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
    power_on_frame=30,
    frame_end=270
)

# Orientacion

def aim(obj, target):

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()


def area_light(name, location, power,
               color, size, target):

    bpy.ops.object.light_add(
        type="AREA",
        location=location
    )

    light = bpy.context.object
    light.name = name

    light.data.energy = power
    light.data.color = color
    light.data.size = size

    aim(light, target)


# Luz principal calida

area_light(
    "Warm key",
    (-4, -5, 6),
    850,
    (1.0, 0.84, 0.65),
    5,
    (0, 0, 2)
)

# Luz de ventana

area_light(
    "Window light",
    (-2.05, 2.95, 3.85),
    500,
    (0.72, 0.85, 1.0),
    2,
    (0, 0, 1.5)
)

# Luz de relleno

area_light(
    "Soft fill",
    (4, -4, 5),
    300,
    (1.0, 0.92, 0.80),
    4,
    (0, 0, 2)
)

scene.world.color = (0.08, 0.07, 0.06)

# Camara

bpy.ops.object.camera_add(
    location=(1.2, -12, 5.5)
)

camera = bpy.context.object

camera.data.type = "ORTHO"
camera.data.ortho_scale = 9.5

aim(camera, (0, 0, 2.65))

scene.camera = camera

# Guardar escena

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "retro_office_preview_v4.blend"
    )
)

# Renders de prueba

for frame in [1, 90, 180, 270]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"retro_office_preview_v4_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

print("Retro Office V4 generado correctamente")