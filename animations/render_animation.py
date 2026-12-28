
import bpy
import sys
import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


# ==========================================
# ARGUMENTOS
# ==========================================

args = (
    sys.argv[sys.argv.index("--") + 1:]
    if "--" in sys.argv
    else []
)

parser = argparse.ArgumentParser()

parser.add_argument("scene_name")

parser.add_argument(
    "--episode",
    default="001_bluetooth"
)

parser.add_argument(
    "--quality",
    choices=["preview", "full_hd"],
    default="preview"
)

parser.add_argument(
    "--force",
    action="store_true"
)

parser.add_argument(
    "--start",
    type=int,
    default=None
)

parser.add_argument(
    "--end",
    type=int,
    default=None
)

options = parser.parse_args(args)


# ==========================================
# CONFIGURACION
# ==========================================

RESOLUTIONS = {
    "preview": (540, 960),
    "full_hd": (1080, 1920)
}

width, height = RESOLUTIONS[options.quality]

RENDERS = (
    ROOT / "episodes" /
    options.episode / "renders"
)

OUTPUT = (
    RENDERS / "full_hd"
    if options.quality == "full_hd"
    else RENDERS
)

BLEND = RENDERS / f"{options.scene_name}.blend"

FRAMES = OUTPUT / f"{options.scene_name}_frames"


# ==========================================
# VALIDAR ARCHIVOS
# ==========================================

if not BLEND.exists():
    raise FileNotFoundError(BLEND)

FRAMES.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# ABRIR ESCENA
# ==========================================

bpy.ops.wm.open_mainfile(
    filepath=str(BLEND)
)

scene = bpy.context.scene


# ==========================================
# CONFIGURACION DE RENDER
# ==========================================

scene.render.resolution_x = width
scene.render.resolution_y = height
scene.render.resolution_percentage = 100

# Aumentar buffer de sombras en Full HD
if options.quality == "full_hd":
    scene.eevee.shadow_pool_size = "1024"

scene.render.fps = 30
scene.render.fps_base = 1

scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

scene.render.use_file_extension = True


# ==========================================
# INFORMACION
# ==========================================

print("\n" + "=" * 50)
print("BEYOND THE BYTE - RENDER ENGINE")
print("=" * 50)

print(f"Episodio: {options.episode}")
print(f"Escena: {options.scene_name}")
print(f"Calidad: {options.quality}")
print(f"Resolucion: {width}x{height}")
print(f"Motor: {scene.render.engine}")
print(f"Fotogramas: {scene.frame_start}-{scene.frame_end}")
print(f"Salida: {FRAMES}")


# ==========================================
# VALIDAR FOTOGRAMAS EXISTENTES
# ==========================================

def valid_frame(path):

    if not path.exists():
        return False

    if path.stat().st_size < 24:
        return False

    if path.stat().st_mtime < BLEND.stat().st_mtime:
        return False

    try:

        with open(path, "rb") as f:
            header = f.read(24)

        if header[:8] != b"\x89PNG\r\n\x1a\n":
            return False

        image_width = int.from_bytes(
            header[16:20], "big"
        )

        image_height = int.from_bytes(
            header[20:24], "big"
        )

        return (
            image_width == width
            and image_height == height
        )

    except OSError:

        return False


# ==========================================
# RENDERIZADO
# ==========================================

start_frame = (
    options.start
    if options.start is not None
    else scene.frame_start
)

end_frame = (
    options.end
    if options.end is not None
    else scene.frame_end
)

if not scene.frame_start <= start_frame <= end_frame <= scene.frame_end:
    raise ValueError("Rango de fotogramas invalido")

for frame in range(
    start_frame,
    end_frame + 1
):

    frame_path = FRAMES / f"frame_{frame:04d}.png"

    if not options.force and valid_frame(frame_path):

        print(f"Fotograma {frame} existente. Omitiendo.")
        continue

    scene.frame_set(frame)

    scene.render.filepath = str(frame_path)

    bpy.ops.render.render(
        write_still=True
    )

    print(
        f"Fotograma {frame}/{scene.frame_end} completado"
    )


print("\n" + "=" * 50)
print("RENDERIZADO FINALIZADO")
print("=" * 50)

print(f"Carpeta: {FRAMES}")
