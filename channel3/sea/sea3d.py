#!/usr/bin/env python3
"""3D sea-creature size comparison sample (Blender bpy module, Cycles CPU).
Creatures are built procedurally (no downloaded models) at their real lengths, lined up smallest to largest; the
camera pulls back to reveal each one. Renders a PNG sequence + per-frame label positions (labels.json) for post.py.
Usage: python3 channel3/sea/sea3d.py OUTDIR [--still N ...] [--res 1280x720] [--samples 16]"""
import sys, os, math, json
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
ARGS = sys.argv[2:]
def arg(name, d):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else d
RES = tuple(int(v) for v in arg('--res', '1280x720').split('x'))
SAMPLES = int(arg('--samples', '16'))
STILLS = [int(ARGS[i + 1]) for i, a in enumerate(ARGS) if a == '--still']
FPS = 24

# name, label, length (m), facts. Lengths are the commonly cited adult maximums (megalodon: estimate).
CREATURES = [
    dict(key='diver',    name='SCUBA DIVER',       L=1.8,  sub='1.8 m  ·  6 ft'),
    dict(key='dolphin',  name='BOTTLENOSE DOLPHIN', L=4.0, sub='up to 4 m  ·  13 ft'),
    dict(key='white',    name='GREAT WHITE SHARK', L=6.0,  sub='up to 6 m  ·  20 ft'),
    dict(key='orca',     name='ORCA',              L=9.0,  sub='up to 9 m  ·  30 ft'),
    dict(key='megalodon', name='MEGALODON',        L=18.0, sub='up to ~18 m  ·  59 ft (estimated, extinct)'),
    dict(key='blue',     name='BLUE WHALE',        L=30.0, sub='up to 30 m  ·  98 ft  ·  largest animal ever'),
]

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS
FOG = (0.010, 0.085, 0.135)

# ------------------------------------------------------------------ materials
def fogged(mat, surface_socket, nt):
    """Mix the surface with the fog colour by camera distance; fog distance is the scene property 'fogk'."""
    cam = nt.nodes.new('ShaderNodeCameraData')
    att = nt.nodes.new('ShaderNodeAttribute'); att.attribute_type = 'VIEW_LAYER'; att.attribute_name = 'fogk'
    div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'
    nt.links.new(cam.outputs['View Z Depth'], div.inputs[0]); nt.links.new(att.outputs['Fac'], div.inputs[1])
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'MULTIPLY'; ex.inputs[1].default_value = -1.0
    nt.links.new(div.outputs[0], ex.inputs[0])
    e2 = nt.nodes.new('ShaderNodeMath'); e2.operation = 'EXPONENT'; nt.links.new(ex.outputs[0], e2.inputs[0])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(e2.outputs[0], inv.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = FOG + (1,)
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(inv.outputs[0], mix.inputs[0]); nt.links.new(surface_socket, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mix.outputs[0], out.inputs['Surface'])

def counter_mat(name, top, belly, zr, split=0.5, rough=0.45, patch=None, spec=0.4):
    """Counter-shaded skin: belly colour below, top colour above (object Z mapped over -zr..zr).
    patch: (center(x,y,z) object space, radius, colour) for e.g. the orca's white eye patch (mirrored in Y)."""
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -zr; mr.inputs['From Max'].default_value = zr
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = split - 0.06; cr.elements[0].color = belly + (1,)
    cr.elements[1].position = split + 0.06; cr.elements[1].color = top + (1,)
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    col = ramp.outputs['Color']
    if patch:
        c, r, pc = patch
        ab = nt.nodes.new('ShaderNodeVectorMath'); ab.operation = 'ABSOLUTE'; nt.links.new(tc.outputs['Object'], ab.inputs[0])
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = (c[0], abs(c[1]), c[2])
        # x and z keep their sign: rebuild (x, |y|, z)
        sx = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(sep.outputs['X'], sx.inputs['X']); nt.links.new(sep.outputs['Z'], sx.inputs['Z'])
        sy = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(ab.outputs[0], sy.inputs[0]); nt.links.new(sy.outputs['Y'], sx.inputs['Y'])
        nt.links.new(sx.outputs[0], d.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = r
        nt.links.new(d.outputs['Value'], lt.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        nt.links.new(lt.outputs[0], mx.inputs['Factor']); nt.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = pc + (1,)
        col = mx.outputs['Result']
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    fogged(m, b.outputs[0], nt); return m

def flat_mat(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear()
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = color + (1,)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    fogged(m, b.outputs[0], nt); return m

# ------------------------------------------------------------------ meshes
def new_obj(name, me, mat, parent):
    ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob)
    ob.data.materials.append(mat); ob.parent = parent
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def body(name, L, R, a, b, w, h, mat, parent, nu=72, nv=32, droop=0.0, tail_r=0.025):
    """Spindle along +x (nose at +L/2). radius r(u)=R*u^a*(1-u)^b normalised; ellipse w x h; droop bends the tail down."""
    us = [i / (nu - 1) for i in range(nu)]
    raw = [(u ** a) * ((1 - u) ** b) for u in us]; mx = max(raw)
    verts, faces = [], []
    for i, u in enumerate(us):
        r = R * max(raw[i] / mx, tail_r if 0 < u < 1 else 0)
        x = L / 2 - u * L; zc = -droop * R * (max(0, u - 0.55) / 0.45) ** 2
        for j in range(nv):
            t = 2 * math.pi * j / nv
            verts.append((x, r * w * math.cos(t), zc + r * h * math.sin(t)))
    for i in range(nu - 1):
        for j in range(nv):
            a0, a1 = i * nv + j, i * nv + (j + 1) % nv
            faces.append((a0, a1, a1 + nv, a0 + nv))
    verts.append((L / 2 + 0.001, 0, 0)); verts.append((-L / 2 - 0.001, 0, -droop * R))
    nN, nT = len(verts) - 2, len(verts) - 1
    for j in range(nv):
        faces.append((nN, (j + 1) % nv, j)); b0 = (nu - 1) * nv
        faces.append((nT, b0 + j, b0 + (j + 1) % nv))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = new_obj(name, me, mat, parent)
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    return ob, (lambda u: R * max(((u ** a) * ((1 - u) ** b)) / mx, tail_r))

def fin(name, pts, thick, mat, parent, loc, rot=(0, 0, 0), plane='XZ'):
    """Flat fin from a 2D outline (in its plane), given thickness, placed at loc with Euler rot (radians)."""
    if plane == 'XZ': v3 = [(p[0], 0, p[1]) for p in pts]
    else: v3 = [(p[0], p[1], 0) for p in pts]
    me = bpy.data.meshes.new(name); me.from_pydata(v3, [], [list(range(len(pts)))]); me.update()
    ob = new_obj(name, me, mat, parent); ob.location = loc; ob.rotation_euler = rot
    so = ob.modifiers.new('solid', 'SOLIDIFY'); so.thickness = thick; so.offset = 0
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return ob

def curve_pts(p0, p1, p2, n=10):        # quadratic bezier outline helper
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [k / n for k in range(n + 1)]]

def eye(parent, loc, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0), segments=24, ring_count=12)
    ob = bpy.context.object; ob.data.materials.append(mat); ob.parent = parent; ob.location = loc
    bpy.ops.object.shade_smooth(); return ob

EYE = None
def make_eye_mat():
    global EYE
    EYE = flat_mat('eye', (0.01, 0.01, 0.012), rough=0.08)

def shark(root, L, top, belly, R_frac=0.095, name='shark'):
    R = R_frac * L; mat = counter_mat(name, top, belly, R * 1.0, split=0.44); fm = flat_mat(name + '_fin', top, rough=0.5)
    _, rr = body(name + '_body', L, R, 0.8, 1.3, 0.82, 1.0, mat, root)
    x = lambda u: L / 2 - u * L
    # dorsal, pectorals, tail (heterocercal), small second dorsal and anal fin
    d = curve_pts((0, 0), (0.05 * L, 0.16 * L), (-0.13 * L, 0.14 * L)) + [(-0.09 * L, 0.02 * L), (-0.12 * L, 0)]
    fin(name + '_dorsal', d, 0.012 * L, fm, root, (x(0.36), 0, rr(0.36) * 0.9))
    p = [(0, 0), (0.02 * L, -0.04 * L), (-0.1 * L, -0.17 * L), (-0.07 * L, -0.02 * L), (-0.06 * L, 0)]
    for s in (1, -1):
        fin(name + f'_pec{s}', p, 0.01 * L, fm, root, (x(0.3), s * rr(0.3) * 0.7, -rr(0.3) * 0.45), (s * 0.95, 0, 0))
    tail = [(0.03 * L, 0), (-0.06 * L, 0.06 * L), (-0.16 * L, 0.2 * L), (-0.1 * L, 0.05 * L), (-0.06 * L, 0), (-0.11 * L, -0.12 * L), (0.0, -0.03 * L)]
    fin(name + '_tail', tail, 0.012 * L, fm, root, (x(0.93), 0, 0))
    fin(name + '_d2', [(0, 0), (-0.02 * L, 0.035 * L), (-0.05 * L, 0)], 0.006 * L, fm, root, (x(0.72), 0, rr(0.72) * 0.85))
    for s in (1, -1): eye(root, (x(0.07), s * rr(0.07) * 0.7, rr(0.07) * 0.3), 0.012 * L, EYE)
    # gill slits
    gm = flat_mat(name + '_gill', tuple(c * 0.45 for c in top))
    for s in (1, -1):
        for k in range(5):
            u = 0.16 + k * 0.022
            fin(f'{name}_gill{s}{k}', [(0, -rr(u) * 0.25), (0.004 * L, rr(u) * 0.3), (0.008 * L, -rr(u) * 0.25)], 0.002 * L, gm, root,
                (x(u), s * rr(u) * 0.78, 0), (0, 0, s * 0.25))
    return R

def cetacean(root, L, top, belly, R_frac, a, name, beak=False, patch=None, dorsal=0.1, throat=False):
    R = R_frac * L; mat = counter_mat(name, top, belly, R * 0.9, split=0.42 if not throat else 0.36, patch=patch)
    _, rr = body(name + '_body', L, R, a, 1.25, 1.0, 0.86, mat, root, droop=0.3); fm = flat_mat(name + '_fin', top, rough=0.45)
    x = lambda u: L / 2 - u * L
    if beak:
        bk = bpy.data.meshes.new(name + '_beak')
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=R * 0.32, radius2=R * 0.18, depth=0.1 * L)
        bm.to_mesh(bk); bm.free(); ob = new_obj(name + '_beak', bk, mat, root)
        ob.rotation_euler = (0, math.pi / 2, 0); ob.location = (L / 2 + 0.01 * L, 0, -R * 0.25)
        sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    if dorsal:
        hgt = dorsal * L
        d = curve_pts((0.02 * L, 0), (0.0, hgt * 0.8), (-0.06 * L, hgt)) + [(-0.05 * L, hgt * 0.4), (-0.08 * L, 0)]
        fin(name + '_dorsal', d, 0.012 * L, fm, root, (x(0.42 if not throat else 0.72), 0, rr(0.42 if not throat else 0.72) * 0.82))
    p = [(0, 0), (-0.05 * L, -0.11 * L), (-0.08 * L, -0.1 * L), (-0.05 * L, 0)]
    for s in (1, -1):
        fin(name + f'_flip{s}', p, 0.012 * L, fm, root, (x(0.25), s * rr(0.25) * 0.8, -rr(0.25) * 0.4), (s * 1.0, 0.25, 0))
    fl = [(0.02 * L, 0), (-0.06 * L, 0.11 * L), (-0.09 * L, 0.12 * L), (-0.05 * L, 0.02 * L), (-0.07 * L, 0),
          (-0.05 * L, -0.02 * L), (-0.09 * L, -0.12 * L), (-0.06 * L, -0.11 * L)]
    fin(name + '_fluke', fl, 0.01 * L, fm, root, (x(0.95), 0, -0.3 * R * ((0.95 - 0.55) / 0.45) ** 2), plane='XY')
    for s in (1, -1): eye(root, (x(0.12 if not throat else 0.18), s * rr(0.12) * 0.82, -rr(0.12) * 0.2), max(0.01 * L, 0.03) if not throat else 0.004 * L, EYE)
    if throat:   # blue whale throat grooves: thin dark lines under the head
        gm = flat_mat(name + '_groove', tuple(c * 0.55 for c in belly))
        for k in range(-6, 7):
            yy = k * R * 0.11
            fin(f'{name}_gr{k}', [(0, 0), (-0.35 * L, 0), (-0.35 * L, 0.004 * L), (0, 0.004 * L)], 0.002 * L, gm, root,
                (x(0.03), yy, -rr(0.2) * 0.83 + abs(k) * R * 0.02), plane='XY')
    return R

def diver(root):
    suit = flat_mat('suit', (0.02, 0.025, 0.03), rough=0.6); tank = flat_mat('tank', (0.95, 0.72, 0.05), rough=0.3)
    skin = flat_mat('skin', (0.78, 0.55, 0.42), rough=0.5); mask = flat_mat('mask', (0.15, 0.6, 0.85), rough=0.05)
    def cyl(name, r, depth, loc, rot, mat):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=(0, 0, 0), vertices=20)
        ob = bpy.context.object; ob.data.materials.append(mat); ob.parent = root; ob.location = loc; ob.rotation_euler = rot
        bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = r * 0.6; bv.segments = 4
        bpy.ops.object.shade_smooth(); return ob
    Y = math.pi / 2
    cyl('torso', 0.17, 0.62, (0.05, 0, 0), (0, Y, 0), suit)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, 0)); h = bpy.context.object; h.parent = root
    h.location = (0.48, 0, 0.03); h.data.materials.append(suit); bpy.ops.object.shade_smooth()
    cyl('mask', 0.07, 0.05, (0.58, 0, 0.0), (0, Y, 0), mask)
    cyl('tank', 0.09, 0.62, (0.05, 0, 0.21), (0, Y, 0), tank)
    for s in (1, -1):
        cyl(f'leg{s}', 0.075, 0.82, (-0.66, s * 0.09, -0.02), (0, Y + 0.05, s * 0.05), suit)
        fin(f'flipper{s}', [(0, -0.09), (-0.32, -0.13), (-0.32, 0.13), (0, 0.09)], 0.02, tank, root, (-1.06, s * 0.1, -0.04), plane='XY')
        cyl(f'arm{s}', 0.055, 0.6, (0.62, s * 0.2, -0.1), (0, Y - 0.15, s * 0.12), suit)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, 0, 0)); hd = bpy.context.object; hd.parent = root
        hd.location = (0.93, s * 0.23, -0.14); hd.data.materials.append(skin); bpy.ops.object.shade_smooth()
    return 0.2

# ------------------------------------------------------------------ build scene
make_eye_mat()
GAP = 0.28
xs, prev = [], None
for c in CREATURES:
    xs.append(0.0 if prev is None else prev[0] + prev[1] / 2 + GAP * c['L'] + c['L'] / 2); prev = (xs[-1], c['L'])
for c, x0 in zip(CREATURES, xs):
    root = bpy.data.objects.new(c['key'], None); S.collection.objects.link(root)
    L, k = c['L'], c['key']
    if k == 'diver': R = diver(root)
    elif k == 'dolphin': R = cetacean(root, L, (0.33, 0.38, 0.45), (0.78, 0.8, 0.84), 0.1, 0.55, 'dolphin', beak=True, dorsal=0.09)
    elif k == 'white': R = shark(root, L, (0.3, 0.34, 0.4), (0.92, 0.92, 0.9), 0.1, 'white')
    elif k == 'orca': R = cetacean(root, L, (0.015, 0.015, 0.02), (0.95, 0.95, 0.95), 0.11, 0.42, 'orca',
                                    patch=((0.3 * L, 0.09 * L, 0.03 * L), 0.055 * L, (0.95, 0.95, 0.95)), dorsal=0.17)
    elif k == 'megalodon': R = shark(root, L, (0.22, 0.25, 0.3), (0.85, 0.85, 0.82), 0.115, 'megalodon')
    else: R = cetacean(root, L, (0.2, 0.28, 0.38), (0.36, 0.44, 0.52), 0.065, 0.32, 'blue', dorsal=0.012, throat=True)
    c['R'] = R; c['x'] = x0; c['z'] = 0.6 + R * 1.2 if k != 'diver' else 0.9
    root.location = (x0, 0, c['z'])
    # gentle swim: bob + pitch, phase per creature
    ph = len(c['name'])
    for fr in range(1, 60 * FPS, FPS):
        tt = fr / FPS
        root.location = (x0, 0, c['z'] + 0.05 * L * math.sin(0.9 * tt + ph) * 0.3)
        root.rotation_euler = (0, 0.03 * math.sin(0.9 * tt + ph + 1), 0)
        root.keyframe_insert('location', frame=fr); root.keyframe_insert('rotation_euler', frame=fr)

# seabed with animated caustics
me = bpy.data.meshes.new('bed'); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=200, y_segments=60, size=1); bm.to_mesh(me); bm.free()
bed = bpy.data.objects.new('bed', me); S.collection.objects.link(bed); bed.scale = (700, 260, 1); bed.location = (xs[-1] / 2, 120, 0)
m = bpy.data.materials.new('sand'); nt = m.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '4D'; vo.feature = 'DISTANCE_TO_EDGE'
vo.inputs['Scale'].default_value = 0.7; nt.links.new(tc.outputs['Generated'], vo.inputs['Vector'])
vmap = nt.nodes.new('ShaderNodeMapping'); vmap.inputs['Scale'].default_value = (700 * 2, 260 * 2, 1)
nt.links.new(tc.outputs['Generated'], vmap.inputs['Vector']); nt.links.new(vmap.outputs[0], vo.inputs['Vector'])
vo.inputs['W'].default_value = 0; vo.inputs['W'].keyframe_insert('default_value', frame=1)
vo.inputs['W'].default_value = 25; vo.inputs['W'].keyframe_insert('default_value', frame=60 * FPS)
cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.08
cr.inputs['To Min'].default_value = 1.0; cr.inputs['To Max'].default_value = 0.0
nt.links.new(vo.outputs['Distance'], cr.inputs['Value'])
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (0.40, 0.38, 0.30, 1); mix.inputs['B'].default_value = (0.55, 0.62, 0.55, 1)
nt.links.new(cr.outputs[0], mix.inputs['Factor'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.3; nt.links.new(nz.outputs['Fac'], bmp.inputs['Height'])
bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(mix.outputs['Result'], bs.inputs['Base Color']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
bs.inputs['Roughness'].default_value = 0.9
fogged(m, bs.outputs[0], nt); bed.data.materials.append(m)

# light + world
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun)
sun.data.energy = 3.2; sun.data.color = (0.75, 0.92, 1.0); sun.data.angle = 0.12; sun.rotation_euler = (0.35, -0.25, 0.3)
W_ = bpy.data.worlds.new('w'); S.world = W_; wn = W_.node_tree
bg = wn.nodes['Background']; bg.inputs['Color'].default_value = FOG + (1,); bg.inputs['Strength'].default_value = 1.0

# ------------------------------------------------------------------ camera timeline
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
cam.data.lens = 35; cam.data.clip_end = 3000
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
TAN = math.tan(math.atan(18 / 35))      # half horizontal fov for 36 mm sensor
S['fogk'] = 10.0
INTRO, BEAT, MOVE, OUTRO = 3.5, 6.0, 2.4, 7.0
def shot(fr, tx, tz, width, elev=0.07):
    d = width / 2 / TAN
    cam.location = (tx, -d, tz + elev * d); tgt.location = (tx, 0, tz)
    S['fogk'] = d * 1.15 + 4
    cam.keyframe_insert('location', frame=fr); tgt.keyframe_insert('location', frame=fr); S.keyframe_insert('["fogk"]', frame=fr)
REVEAL, SHOTS = [], []
c0 = CREATURES[0]; first = (c0['x'] - 0.1, c0['z'], 4.2)
shot(1, *first); REVEAL.append(1)
t = INTRO + BEAT - 1.5; cur = first
for c in CREATURES[1:]:
    shot(int(t * FPS), *cur)                                   # hold, then glide to the next creature
    nxt = (c['x'] - 0.12 * c['L'], c['z'], c['L'] * 1.75)
    shot(int((t + MOVE) * FPS), *nxt); REVEAL.append(int((t + MOVE * 0.55) * FPS))
    cur = (nxt[0], nxt[1], nxt[2] * 1.04); t += BEAT
shot(int(t * FPS), *cur)
x_lo, x_hi = CREATURES[0]['x'] - 1.5, CREATURES[-1]['x'] + CREATURES[-1]['L'] / 2 + 2
wide = ((x_lo + x_hi) / 2, CREATURES[-1]['z'], (x_hi - x_lo) * 1.12)
FINAL = int((t + 3.2) * FPS); shot(FINAL, *wide); shot(int((t + OUTRO) * FPS), wide[0], wide[1], wide[2] * 1.05)
END = int((t + OUTRO) * FPS)
S.frame_start, S.frame_end = 1, END

# ------------------------------------------------------------------ labels (screen positions for post.py)
labels = []
for fr in range(1, END + 1):
    S.frame_set(fr); row = []
    for c in CREATURES:
        top = Vector((c['x'] + 0.05 * c['L'], 0, c['z'] + c['R'] * 1.35 + 0.08 * c['L'] + 0.25))
        p = world_to_camera_view(S, cam, top)
        a = world_to_camera_view(S, cam, Vector((c['x'] - c['L'] / 2, 0, c['z'])))
        b = world_to_camera_view(S, cam, Vector((c['x'] + c['L'] / 2, 0, c['z'])))
        row.append([round(p.x, 4), round(1 - p.y, 4), round(p.z, 2), round(abs(b.x - a.x), 4)])
    labels.append(row)
json.dump(dict(fps=FPS, end=END, reveal=REVEAL, final=FINAL,
               creatures=[{k: c[k] for k in ('key', 'name', 'L', 'sub')} for c in CREATURES], labels=labels),
          open(os.path.join(OUT, 'labels.json'), 'w'))

# ------------------------------------------------------------------ render
R_ = S.render; R_.engine = 'CYCLES'; R_.resolution_x, R_.resolution_y = RES; R_.resolution_percentage = 100
S.cycles.samples = SAMPLES; S.cycles.use_adaptive_sampling = True; S.cycles.use_denoising = True
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2
R_.use_persistent_data = True; R_.image_settings.file_format = 'PNG'
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
print('frames', END, 'reveal', REVEAL, 'final', FINAL, flush=True)
if STILLS:
    for fr in STILLS:
        S.frame_set(fr); R_.filepath = os.path.join(OUT, f'still_{fr:05d}.png'); bpy.ops.render.render(write_still=True)
else:
    R_.filepath = os.path.join(OUT, 'f_'); bpy.ops.render.render(animation=True)
