import bpy
import sys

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

OUTPUT = (
    ROOT
    / "episodes"
    / "001_bluetooth"
    / "renders"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene

scene.render.engine = "BLENDER_EEVEE"

scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100

scene.render.fps = 30

# Entorno

create_nordic_environment(
    tree_count=24,
    seed=42
)

# Camara

bpy.ops.object.camera_add(
    location=(0, -12, 4.5)
)

camera = bpy.context.object

target = Vector((0, 3, 2.2))

direction = target - camera.location

camera.rotation_euler = direction.to_track_quat(
    "-Z", "Y"
).to_euler()

camera.data.type = "PERSP"
camera.data.lens = 35

scene.camera = camera

# Guardar

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"

bpy.ops.wm.save_as_mainfile(
    filepath=str(
        OUTPUT / "nordic_preview.blend"
    )
)

scene.render.filepath = str(
    OUTPUT / "nordic_preview_v1.png"
)

bpy.ops.render.render(write_still=True)

print("Nordic Environment V1 generado")