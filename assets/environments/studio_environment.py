
import bpy
import math
import random

from mathutils import Vector


# ==========================================
# MATERIALES
# ==========================================

def emission_material(name, color, strength):

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    emission = nodes.new("ShaderNodeEmission")
    output = nodes.new("ShaderNodeOutputMaterial")

    emission.inputs["Color"].default_value = (*color, 1)
    emission.inputs["Strength"].default_value = strength

    links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    return mat



def create_floor_material():

    mat = bpy.data.materials.new("Technology floor")
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")

    bsdf.inputs["Base Color"].default_value = (
        0.004, 0.009, 0.025, 1
    )

    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.32

    links.new(
        bsdf.outputs["BSDF"],
        output.inputs["Surface"]
    )

    return mat



# ==========================================
# LINEAS DECORATIVAS
# ==========================================

def create_line(name, points, material, collection,
                thickness=0.008):

    curve = bpy.data.curves.new(name, "CURVE")

    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 1

    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)

    for point, position in zip(spline.points, points):

        point.co = (*position, 1)

    obj = bpy.data.objects.new(name, curve)

    collection.objects.link(obj)
    obj.data.materials.append(material)

    return obj


# ==========================================
# SUELO TECNOLOGICO
# ==========================================



def create_grid_material(floor_z):

    mat = bpy.data.materials.new("Fading technology grid")
    mat.use_nodes = True
    mat.surface_render_method = "DITHERED"

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    geometry = nodes.new("ShaderNodeNewGeometry")

    distance = nodes.new("ShaderNodeVectorMath")
    distance.operation = "DISTANCE"

    distance.inputs[1].default_value = (
        0, 0, floor_z
    )

    fade = nodes.new("ShaderNodeMapRange")
    fade.clamp = True
    fade.interpolation_type = "SMOOTHSTEP"

    fade.inputs["From Min"].default_value = 2.0
    fade.inputs["From Max"].default_value = 12.0

    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0

    emission = nodes.new("ShaderNodeEmission")

    emission.inputs["Color"].default_value = (
        0.015, 0.18, 0.42, 1
    )

    emission.inputs["Strength"].default_value = 0.22

    transparent = nodes.new("ShaderNodeBsdfTransparent")

    mix = nodes.new("ShaderNodeMixShader")

    output = nodes.new("ShaderNodeOutputMaterial")

    links.new(
        geometry.outputs["Position"],
        distance.inputs[0]
    )

    links.new(
        distance.outputs["Value"],
        fade.inputs["Value"]
    )

    links.new(
        fade.outputs["Result"],
        mix.inputs[0]
    )

    links.new(
        transparent.outputs[0],
        mix.inputs[1]
    )

    links.new(
        emission.outputs[0],
        mix.inputs[2]
    )

    links.new(
        mix.outputs[0],
        output.inputs["Surface"]
    )

    return mat



def create_grid(collection, floor_z):

    grid_material = create_grid_material(floor_z)

    size = 16
    spacing = 1.25

    z = floor_z + 0.012

    for i in range(-size, size + 1):

        offset = i * spacing
        limit = size * spacing

        create_line(
            f"Grid X {i}",
            [
                (-limit, offset, z),
                (limit, offset, z)
            ],
            grid_material,
            collection,
            thickness=0.005
        )

        create_line(
            f"Grid Y {i}",
            [
                (offset, -limit, z),
                (offset, limit, z)
            ],
            grid_material,
            collection,
            thickness=0.005
        )



# ==========================================
# PARTICULAS AMBIENTALES
# ==========================================

def create_particles(collection, floor_z,
                     frame_end, count, rng):

    materials = [

        emission_material(
            "Particle blue",
            (0.03, 0.20, 0.85),
            1.2
        ),

        emission_material(
            "Particle cyan",
            (0.02, 0.65, 1),
            2.0
        ),

        emission_material(
            "Particle white",
            (0.55, 0.80, 1),
            0.85
        )
    ]

    # Una geometria base reutilizada
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=1
    )

    template = bpy.context.object

    mesh = template.data

    particle_meshes = []

    for material in materials:

        particle_mesh = mesh.copy()
        particle_mesh.materials.clear()
        particle_mesh.materials.append(material)

        particle_meshes.append(particle_mesh)

    bpy.data.objects.remove(
        template,
        do_unlink=True
    )

    for i in range(count):

        particle = bpy.data.objects.new(
            f"Studio particle {i:03d}",
            rng.choice(particle_meshes)
        )

        collection.objects.link(particle)

        x = rng.uniform(-7, 7)
        y = rng.uniform(1.8, 12)
        z = floor_z + rng.uniform(0.5, 10)

        size = rng.uniform(0.006, 0.018)

        particle.scale = (size,) * 3

        particle.location = (x, y, z)

        particle.keyframe_insert(
            "location",
            frame=1
        )

        particle.location = (
            x + rng.uniform(-0.45, 0.45),
            y + rng.uniform(-0.20, 0.20),
            z + rng.uniform(0.15, 0.65)
        )

        particle.keyframe_insert(
            "location",
            frame=frame_end
        )


# ==========================================
# CIRCUITOS DECORATIVOS
# ==========================================

def create_circuits(collection, floor_z, rng):

    material = emission_material(
        "Studio circuits",
        (0.015, 0.35, 0.85),
        0.55
    )

    z = floor_z + 0.025

    for i in range(24):

        side = rng.choice([-1, 1])

        x = side * rng.uniform(2.5, 5.5)
        y = rng.uniform(-3, 6)

        length = rng.uniform(0.5, 1.5)

        points = [

            (x, y, z),

            (x, y + length, z),

            (
                x + side * 0.35,
                y + length + 0.35,
                z
            ),

            (
                x + side * 0.35,
                y + length + 1.0,
                z
            )
        ]

        create_line(
            f"Circuit {i:02d}",
            points,
            material,
            collection,
            thickness=0.012
        )


# ==========================================
# ILUMINACION AMBIENTAL
# ==========================================

def create_ambient_light(collection, name,
                         location, target,
                         power, color, size):

    data = bpy.data.lights.new(
        name,
        type="AREA"
    )

    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size

    light = bpy.data.objects.new(name, data)

    collection.objects.link(light)

    light.location = location

    direction = Vector(target) - light.location

    light.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()

    return light


# ==========================================
# CREAR ENTORNO COMPLETO
# ==========================================



def setup_studio_bloom(scene):

    tree = bpy.data.node_groups.new(
        "Technology Studio Compositor",
        "CompositorNodeTree"
    )

    scene.compositing_node_group = tree
    scene.render.use_compositing = True

    tree.interface.new_socket(
        name="Image",
        in_out="OUTPUT",
        socket_type="NodeSocketColor"
    )

    nodes = tree.nodes
    links = tree.links

    # Imagen renderizada
    render_layers = nodes.new(
        "CompositorNodeRLayers"
    )

    render_layers.location = (-300, 0)

    # Resplandor compatible con Blender 5.x
    glare = nodes.new("CompositorNodeGlare")
    glare.location = (0, 0)

    glare.inputs["Type"].default_value = "Fog Glow"
    glare.inputs["Quality"].default_value = "High"

    glare.inputs["Threshold"].default_value = 0.7
    glare.inputs["Strength"].default_value = 0.85
    glare.inputs["Size"].default_value = 0.45

    # Salida del compositor
    output = nodes.new("NodeGroupOutput")
    output.location = (300, 0)

    links.new(
        render_layers.outputs["Image"],
        glare.inputs["Image"]
    )

    links.new(
        glare.outputs["Image"],
        output.inputs["Image"]
    )

    print("Studio bloom configurado correctamente")


def create_background_halo(
    collection,
    floor_z
):

    create_ambient_light(
        collection,
        "Atmospheric blue halo",
        (0, 6, floor_z + 3),
        (0, 9, floor_z),
        650,
        (0.025, 0.22, 1),
        5
    )





def create_holographic_rings(
    collection,
    center=(0, 2.5, 0.5),
    frame_end=180
):

    def F(frame):
        return 1 + round(
            (frame - 1) * (frame_end - 1) / 179
        )

    radii = [2.4, 2.8, 3.2]

    for index, radius in enumerate(radii):

        delay = index * 8

        direction = 1 if index % 2 == 0 else -1

        # Material independiente para cada anillo
        mat = bpy.data.materials.new(
            f"Reactive hologram {index}"
        )

        mat.use_nodes = True
        mat.surface_render_method = "DITHERED"

        nodes = mat.node_tree.nodes
        links = mat.node_tree.links

        nodes.clear()

        emission = nodes.new("ShaderNodeEmission")

        emission.inputs["Color"].default_value = (
            0.015, 0.45, 1.0, 1
        )

        transparent = nodes.new(
            "ShaderNodeBsdfTransparent"
        )

        mix = nodes.new("ShaderNodeMixShader")

        output = nodes.new(
            "ShaderNodeOutputMaterial"
        )

        links.new(
            transparent.outputs[0],
            mix.inputs[1]
        )

        links.new(
            emission.outputs[0],
            mix.inputs[2]
        )

        links.new(
            mix.outputs[0],
            output.inputs["Surface"]
        )

        # Control general
        root = bpy.data.objects.new(
            f"Reactive hologram rig {index}",
            None
        )

        collection.objects.link(root)
        root.location = center

        segments = 4 + index * 2

        arcs = []

        # Geometria segmentada
        for segment in range(segments):

            start = (
                2 * math.pi * segment / segments
            )

            length = (
                2 * math.pi / segments
            ) * 0.72

            points = []

            for step in range(49):

                angle = start + length * step / 48

                points.append((
                    radius * math.cos(angle),
                    0,
                    radius * math.sin(angle)
                ))

            arc = create_line(
                f"Reactive arc {index}_{segment}",
                points,
                mat,
                collection,
                thickness=0.009
            )

            arc.parent = root
            arcs.append(arc)

        # ======================================
        # EXPANSION Y PULSACIONES
        # ======================================

        scale_keys = [
            (1, 0.40),
            (8 + delay, 0.40),
            (35 + delay, 1.05),
            (55 + delay, 0.95),
            (70 + delay, 1.02),
            (100 + delay, 1.25),
            (130 + delay, 1.55),
            (165 + delay // 2, 1.85),
            (180, 2.0)
        ]

        for frame, scale in scale_keys:

            root.scale = (scale,) * 3

            root.keyframe_insert(
                "scale",
                frame=F(frame)
            )

        # ======================================
        # ROTACION VARIABLE
        # ======================================

        rotation_keys = [
            (1, 0),
            (45, 35),
            (60, 45),
            (90, 95),
            (120, 165),
            (150, 215),
            (180, 245)
        ]

        for frame, angle in rotation_keys:

            root.rotation_euler.y = math.radians(
                index * 25
                + direction * angle
            )

            root.keyframe_insert(
                "rotation_euler",
                frame=F(frame)
            )

        # ======================================
        # INTENSIDAD LUMINOSA
        # ======================================

        intensity_keys = [
            (1, 0.20),
            (15 + delay, 0.25),
            (40 + delay, 0.65),
            (60 + delay, 0.40),
            (85 + delay, 1.25),
            (110 + delay, 0.85),
            (140 + delay, 0.30),
            (180, 0.0)
        ]

        strength = emission.inputs["Strength"]

        for frame, value in intensity_keys:

            strength.default_value = value

            strength.keyframe_insert(
                "default_value",
                frame=F(frame)
            )

        # ======================================
        # TRANSPARENCIA
        # ======================================

        opacity_keys = [
            (1, 0.0),
            (8 + delay, 0.0),
            (35 + delay, 0.85),
            (60 + delay, 0.70),
            (90 + delay, 1.0),
            (120 + delay, 0.65),
            (155 + delay // 2, 0.10),
            (175, 0.0),
            (180, 0.0)
        ]

        opacity = mix.inputs[0]

        for frame, value in opacity_keys:

            opacity.default_value = value

            opacity.keyframe_insert(
                "default_value",
                frame=F(frame)
            )

        # ======================================
        # DIBUJADO PROGRESIVO DE LOS ARCOS
        # ======================================

        for arc in arcs:

            for frame, value in [
                (1, 0.0),
                (8 + delay, 0.0),
                (40 + delay, 1.0),
                (180, 1.0)
            ]:

                arc.data.bevel_factor_end = value

                arc.data.keyframe_insert(
                    "bevel_factor_end",
                    frame=F(frame)
                )

    print("Reactive holograms creados correctamente")


def create_energy_bursts(
    collection,
    center=(0, 2.5, 0.5),
    frame_end=180
):

    def F(frame):
        return 1 + round(
            (frame - 1) * (frame_end - 1) / 179
        )

    for index in range(3):

        material = emission_material(
            f"Energy burst {index}",
            (0.015, 0.55, 1.0),
            1.8
        )

        points = []

        for step in range(129):

            angle = 2 * math.pi * step / 128

            points.append((
                math.cos(angle),
                0,
                math.sin(angle)
            ))

        ring = create_line(
            f"Energy burst {index}",
            points,
            material,
            collection,
            thickness=0.012
        )

        ring.location = center

        start = 65 + index * 15
        end = start + 55

        for frame, scale in [
            (1, 0.4),
            (start, 0.4),
            (end, 4.8)
        ]:

            ring.scale = (scale,) * 3

            ring.keyframe_insert(
                "scale",
                frame=F(frame)
            )

        for frame, thickness in [
            (1, 0),
            (start, 0),
            (start + 6, 0.012),
            (start + 20, 0.006),
            (end, 0),
            (180, 0)
        ]:

            ring.data.bevel_depth = thickness

            ring.data.keyframe_insert(
                "bevel_depth",
                frame=F(frame)
            )




def create_studio_environment(
    floor_z=-2.65,
    frame_end=180,
    particle_count=180,
    existing_floor=None,
    seed=42,
    holograms=False,
    background_halo=True,
    energy_bursts=False,
    circuits=False
):

    scene = bpy.context.scene

    rng = random.Random(seed)

    collection = bpy.data.collections.new(
        "Technology Studio"
    )

    scene.collection.children.link(collection)

    floor_material = create_floor_material()

    if existing_floor is not None:

        existing_floor.data.materials.clear()

        existing_floor.data.materials.append(
            floor_material
        )

    else:

        bpy.ops.mesh.primitive_plane_add(
            size=200,
            location=(0, 0, floor_z)
        )

        floor = bpy.context.object
        floor.name = "Technology studio floor"

        floor.data.materials.append(
            floor_material
        )

    create_grid(collection, floor_z)

    create_particles(
        collection,
        floor_z,
        frame_end,
        particle_count,
        rng
    )

    create_ambient_light(
        collection,
        "Studio background blue",
        (-4, 6, floor_z + 5),
        (0, 5, floor_z),
        500,
        (0.04, 0.18, 1),
        7
    )

    create_ambient_light(
        collection,
        "Studio background cyan",
        (5, 8, floor_z + 4),
        (0, 6, floor_z),
        350,
        (0.02, 0.65, 1),
        6
    )

    if circuits:

        create_circuits(
            collection,
            floor_z,
            random.Random(seed + 1)
        )

    if holograms:

        create_holographic_rings(
            collection,
            center=(0, 2.5, floor_z + 3.15),
            frame_end=frame_end
        )

    if background_halo:

        create_background_halo(
            collection,
            floor_z
        )

    if energy_bursts:

        create_energy_bursts(
            collection,
            center=(0, 2.5, floor_z + 3.15),
            frame_end=frame_end
        )

    setup_studio_bloom(scene)

    print("Technology Studio creado correctamente")

    return collection
