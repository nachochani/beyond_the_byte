
import bpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "episodes" / "001_bluetooth" / "renders"

# Obtener nombre de la escena
args = sys.argv

if "--" not in args or len(args[args.index("--") + 1:]) != 1:
    raise ValueError("Debes indicar el nombre de la escena")

scene_name = args[args.index("--") + 1]

BLEND = OUTPUT / f"{scene_name}.blend"
FRAMES = OUTPUT / f"{scene_name}_frames"

FRAMES.mkdir(parents=True, exist_ok=True)

if not BLEND.exists():
    raise FileNotFoundError(BLEND)

# Abrir escena
bpy.ops.wm.open_mainfile(filepath=str(BLEND))

scene = bpy.context.scene

# Configuracion
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100

scene.render.fps = 30
scene.render.fps_base = 1

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.use_file_extension = True

# Renderizado
for frame in range(scene.frame_start, scene.frame_end + 1):

    frame_path = FRAMES / f"frame_{frame:04d}.png"

    if frame_path.exists() and frame_path.stat().st_size > 0:
        print(f"Fotograma {frame} existente. Omitiendo.")
        continue

    scene.frame_set(frame)
    scene.render.filepath = str(frame_path)

    bpy.ops.render.render(write_still=True)

    print(f"Fotograma {frame}/{scene.frame_end} completado")

print("Renderizado finalizado correctamente")
