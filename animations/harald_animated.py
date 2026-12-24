
import bpy
import sys
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "assets" / "characters"))

from viking import create_viking, material
from character_rig import (
    setup_character_rig,
    animate_rotation,
    animate_location,
    animate_blink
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
scene.frame_end = 180

# Crear personaje

# Crear personaje y articulaciones
harald = create_viking()

rig = setup_character_rig(harald)

# ==========================================
# APARICION DEL PERSONAJE
# ==========================================

for frame, height, angle, scale in [
    (1, 0, -35, 0.05),
    (25, 0.15, -15, 1.05),
    (40, 0, -12, 1.0),
    (180, 0, -5, 1.0)
]:

    animate_location(
        harald, frame, (0, 0, height)
    )

    animate_rotation(
        harald, frame, (0, 0, angle)
    )

    harald.scale = (scale,) * 3

    harald.keyframe_insert(
        "scale",
        frame=frame
    )

# ==========================================
# CORONA DESCENDIENDO
# ==========================================

crown = rig["crown"]
base = crown.location.copy()

for frame, offset in [
    (1, 2.5),
    (25, 2.5),
    (45, 0.15),
    (50, 0),
    (55, 0.10),
    (65, 0)
]:

    animate_location(
        crown,
        frame,
        (base.x, base.y, base.z + offset)
    )

# ==========================================
# MOVIMIENTO DE CABEZA
# ==========================================

for frame, rotation in [
    (1, (0, 0, 0)),
    (40, (-8, 0, 0)),
    (65, (0, 0, 0)),
    (95, (0, -5, -10)),
    (130, (0, 5, 8)),
    (180, (0, 0, 0))
]:

    animate_rotation(
        rig["head"],
        frame,
        rotation
    )

# ==========================================
# SALUDO CON EL BRAZO
# ==========================================

for frame, angle in [
    (1, 0),
    (65, 0),
    (85, -100),
    (95, -75),
    (105, -100),
    (115, -75),
    (125, -100),
    (150, 0),
    (180, 0)
]:

    animate_rotation(
        rig["left_arm"],
        frame,
        (0, angle, 0)
    )

# ==========================================
# PARPADEOS
# ==========================================

animate_blink(rig["eyes"], 72)
animate_blink(rig["eyes"], 140)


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
for frame, location, zoom in [
    (1, (3, -13, 5.5), 7.5),
    (60, (3, -13, 5.5), 6.5),
    (120, (2, -13, 5), 6.3),
    (180, (1, -13, 4.8), 6.0)
]:

    camera.location = location
    camera.data.ortho_scale = zoom

    aim(camera, (0, 0, 2.05))

    camera.keyframe_insert("location", frame=frame)
    camera.keyframe_insert("rotation_euler", frame=frame)
    camera.data.keyframe_insert("ortho_scale", frame=frame)


# Guardar escena
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(65)

bpy.ops.wm.save_as_mainfile(
    filepath=str(OUTPUT / "harald_animated.blend")
)

# Renderizar fotogramas de prueba
for frame in [30, 65, 95, 165]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"harald_animated_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

    print(f"Fotograma {frame} generado")

print("Previews finalizadas")

