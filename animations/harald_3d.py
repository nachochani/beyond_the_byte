
import bpy
import sys
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "assets" / "characters"))

from viking import create_viking, material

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
scene.frame_end = 180

# Crear personaje
harald = create_viking()

harald.rotation_euler.z = math.radians(-12)

# Suelo
floor_mat = material(
    "Studio floor",
    (0.012, 0.025, 0.065),
    roughness=0.8
)

bpy.ops.mesh.primitive_plane_add(
    size=2000,
    location=(0, 0, -0.02)
)

bpy.context.object.data.materials.append(floor_mat)

# Orientar objetos
def aim(obj, target):

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()


# Iluminacion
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
    "Key light",
    (-4, -6, 7),
    1200,
    (1, 0.88, 0.72),
    5
)

area_light(
    "Blue rim",
    (4, 3, 5),
    1500,
    (0.15, 0.45, 1),
    4
)

area_light(
    "Fill light",
    (3, -5, 3),
    500,
    (0.7, 0.85, 1),
    4
)

scene.world.color = (0.015, 0.025, 0.05)

# Camara
bpy.ops.object.camera_add(
    location=(3, -13, 5.5)
)

camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 6.5
camera.data.clip_end = 2000

aim(camera, (0, 0, 2.05))

scene.camera = camera

# Guardar escena
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.render.filepath = str(
    OUTPUT / "harald_3d_preview.png"
)

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "harald_3d.blend")
)

bpy.ops.render.render(write_still=True)

print("Personaje 3D generado correctamente")
