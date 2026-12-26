
import bpy
import sys
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(
    0,
    str(ROOT / "assets" / "environments")
)

from nordic_environment import (
    create_nordic_environment
)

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


# ==========================================
# NORDIC ENVIRONMENT V4
# ==========================================

environment = create_nordic_environment(
    tree_count=24,
    seed=42,
    frame_end=180,
    mountains=True,
    snowfall=True,
    snow_count=250,
    village=True,
    clouds=True
)


# ==========================================
# ORIENTACION
# ==========================================

def aim(obj, target):

    direction = Vector(target) - obj.location

    obj.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()


# ==========================================
# ILUMINACION DEL PERSONAJE
# ==========================================

def character_light(
    name,
    location,
    power,
    color,
    size
):

    bpy.ops.object.light_add(
        type="AREA",
        location=location
    )

    light = bpy.context.object

    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.size = size

    aim(light, (0, 0, 2.5))

    return light


# Luz suave sobre el rostro

character_light(
    "Harald face light",
    (-2, -5, 4.5),
    350,
    (1.0, 0.88, 0.75),
    3
)

# Luz de contorno para separar
# al personaje del fondo

character_light(
    "Harald rim light",
    (3, 2, 5),
    450,
    (0.65, 0.80, 1.0),
    3
)


# ==========================================
# CAMARA CINEMATOGRAFICA
# ==========================================

bpy.ops.object.camera_add(
    location=(0, -12, 4.5)
)

camera = bpy.context.object

camera.data.type = "PERSP"
camera.data.lens = 35

camera.data.clip_start = 0.1
camera.data.clip_end = 250

scene.camera = camera


# ==========================================
# ANIMACION DE CAMARA
# ==========================================

camera_keys = [

    # Aparicion de Harald
    (1, (0, -12, 4.5), 35, (0, 0, 2.6)),

    # Descenso de la corona
    (30, (0, -12, 4.5), 35, (0, 0, 2.8)),

    # Corona colocada
    (65, (0, -11.8, 4.2), 42, (0, 0, 2.15)),

    # Saludo
    (120, (0.35, -11.5, 4.0), 44, (0, 0, 2.15)),

    # Encuadre final
    (180, (0.65, -11.2, 3.8), 46, (0, 0, 2.15))

]

for frame, location, lens, target in camera_keys:

    camera.location = location

    camera.data.lens = lens

    aim(camera, target)

    camera.keyframe_insert(
        "location",
        frame=frame
    )

    camera.keyframe_insert(
        "rotation_euler",
        frame=frame
    )

    camera.data.keyframe_insert(
        "lens",
        frame=frame
    )

# ==========================================
# GUARDAR ESCENA
# ==========================================

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

scene.frame_set(65)

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "harald_animated_v2.blend"
    )
)


# ==========================================
# FOTOGRAMAS DE PRUEBA
# ==========================================

for frame in [15, 30, 45, 65, 95, 165, 180]:

    scene.frame_set(frame)

    scene.render.filepath = str(
        OUTPUT / f"harald_v2_{frame:03d}.png"
    )

    bpy.ops.render.render(write_still=True)

    print(f"Fotograma {frame} generado")

print("Harald Animated V2 finalizado")

