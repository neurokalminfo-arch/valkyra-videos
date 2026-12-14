# Motor 3D de Valkyra (Blender/bpy + Cycles por código). Decisión del usuario: todo en 3D con Blender/Python.
# Uso:
#   python3 engine/blender3d/scene3d.py <ep> --preview 1.0,6.5,12,20   -> preview_XX.png (fotogramas de prueba, sin texto)
#   python3 engine/blender3d/scene3d.py <ep> --frames                  -> frames3d/f_XXXX.png (vídeo, a FPS_R fps)
#   python3 engine/blender3d/scene3d.py <ep> --slides                  -> frames3d/s_XX.png (carrusel, 1 imagen por diapositiva)
#   python3 engine/blender3d/scene3d.py <ep> --cover                   -> frames3d/cover.png
# Luego: python3 engine/blender3d/compose.py <ep> (textos, subtítulos, audio y final.mp4 / slide_XX.jpg / cover.jpg)
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

FPS_R = 7.5
ep = os.path.abspath(sys.argv[1]); args = sys.argv[2:]
S = json.load(open(os.path.join(ep, 'script.json')))
OUT = os.path.join(ep, 'frames3d'); os.makedirs(OUT, exist_ok=True)

def hexc(h, a=1.0):
    h = h.lstrip('#'); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), a)

# ---------- paletas por cuenta ----------
PAL = {
 'calma':   dict(wall='#EADBC6', wall2='#E2CDB2', table='#B86F4E', floor='#8E5A40', accent='#8FA58A', key='#FFD9B0', rim='#FFC88A', world='#F3E6D3', ink='#3A2A22'),
 'italia':  dict(wall='#F0DFC2', wall2='#E6D0AA', table='#9C6B45', floor='#7A5236', accent='#B9B04A', key='#FFE0B0', rim='#FFD08A', world='#F6E9D0', ink='#3A2A22'),
 'libreta': dict(wall='#DCE3EA', wall2='#CBD5DF', table='#C9A27A', floor='#8C6C50', accent='#6E8FA8', key='#FFF1DC', rim='#BFD6FF', world='#E6ECF2', ink='#22303C'),
 'oficial': dict(wall='#141C2B', wall2='#0F1522', table='#3A2A22', floor='#1A1410', accent='#3FD0E0', key='#FFB766', rim='#3FD0E0', world='#0B1018', ink='#E9EEF5'),
}
acc = S.get('account', 'calma'); P = PAL.get(S.get('palette', acc), PAL['calma'])

# ---------- materiales ----------
_M = {}
def mat(name, color, rough=0.6, metal=0.0, emit=None, estr=0.0, trans=0.0, alpha=1.0):
    key = (name, color, rough, metal, emit, estr, trans, alpha)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(color); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = estr
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = 1.45
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    _M[key] = m; return m
def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def cyl(r, d, loc, m, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, vertices=verts); return smooth(setmat(bpy.context.object, m))
def sph(r, loc, m, sub=4):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16); return smooth(setmat(bpy.context.object, m))
def box(sx, sy, sz, loc, m, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    if bev: md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 4
    return setmat(o, m)
def tor(R, r, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=16); return smooth(setmat(bpy.context.object, m))
def cup_shell(r, h, loc, m, th=0.012):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2), vertices=48); o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data); top = [f for f in bm.faces if f.normal.z > 0.9]; bmesh.ops.delete(bm, geom=top, context='FACES'); bm.to_mesh(o.data); bm.free()
    md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = th; o.modifiers.new('sub', 'SUBSURF').levels = 1
    return smooth(setmat(o, m))
def group(name, parts, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc
    for p in parts: p.parent = e
    return e

# ---------- objetos (todos con base en z=0, centrados en 0,0) ----------
def mk_cup(c):
    col = c.get('color', '#F4EEE4'); m = mat('cup', col, 0.25)
    a = cup_shell(0.16, 0.2, (0, 0, 0.03), m); cof = cyl(0.148, 0.01, (0, 0, 0.19), mat('coffee', '#3B2416', 0.2))
    h = tor(0.065, 0.016, (0.17, 0, 0.13), m, rot=(math.pi / 2, 0, 0)); sau = cyl(0.27, 0.03, (0, 0, 0.015), m)
    return group('cup', [a, cof, h, sau])
def mk_mug(c):
    m = mat('mug', c.get('color', '#6E8FA8'), 0.35); a = cup_shell(0.15, 0.3, (0, 0, 0), m, 0.016); tea = cyl(0.138, 0.01, (0, 0, 0.25), mat('tea', '#7A4A24', 0.15))
    h = tor(0.08, 0.02, (0.16, 0, 0.15), m, rot=(math.pi / 2, 0, 0)); return group('mug', [a, tea, h])
def mk_ashtray(c):
    m = mat('ash', c.get('color', '#9AA3A8'), 0.15, 0.0, trans=0.0); b = cyl(0.26, 0.05, (0, 0, 0.025), m); rim = tor(0.24, 0.035, (0, 0, 0.06), m)
    ins = cyl(0.2, 0.01, (0, 0, 0.055), mat('ashin', '#5E6266', 0.8)); return group('ashtray', [b, rim, ins])
def mk_cig(c):
    pw = mat('paper', '#F7F4EE', 0.7); fl = mat('filter', '#D9944A', 0.6)
    ember = mat('ember_' + str(id(c)), '#3A1A0E', 0.8, emit='#FF5A1A', estr=8.0)
    p = cyl(0.022, 0.42, (0.06, 0, 0.022), pw, 24); p.rotation_euler = (0, math.pi / 2, 0)
    f = cyl(0.0225, 0.13, (-0.215, 0, 0.022), fl, 24); f.rotation_euler = (0, math.pi / 2, 0)
    e = cyl(0.0215, 0.02, (0.28, 0, 0.022), ember, 24); e.rotation_euler = (0, math.pi / 2, 0)
    g = group('cig', [p, f, e]); g['ember'] = ember.name; return g
def mk_pendant(c):
    gold = mat('gold', '#E7B54A', 0.18, 1.0); dark = mat('hole', '#1A120A', 0.9)
    bar = cyl(0.045, 0.55, (0, 0, 0.275), gold, 48); bev = bar.modifiers.new('b', 'BEVEL'); bev.width = 0.02; bev.segments = 4
    hole = cyl(0.014, 0.02, (0, 0, 0.552), dark, 24); ring = tor(0.035, 0.009, (0, 0, 0.6), gold, rot=(math.pi / 2, 0, 0))
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); cv = bpy.context.object; sp = cv.data.splines[0]
    pts = [(-0.035, 0, 0.62), (-0.35, 0, 2.6)]; cv.data.bevel_depth = 0.004
    sp.bezier_points[0].co = pts[0]; sp.bezier_points[1].co = pts[1]
    for bp in sp.bezier_points: bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cv.data.materials.append(gold)
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); cv2 = bpy.context.object; sp2 = cv2.data.splines[0]; cv2.data.bevel_depth = 0.004
    sp2.bezier_points[0].co = (0.035, 0, 0.62); sp2.bezier_points[1].co = (0.35, 0, 2.6)
    for bp in sp2.bezier_points: bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cv2.data.materials.append(gold)
    bpy.ops.object.light_add(type='POINT', location=(0.0, -0.25, 0.3)); L = bpy.context.object; L.data.color = hexc('#FFC870')[:3]; L.data.energy = 0; L.data.shadow_soft_size = 0.3
    g = group('pendant', [bar, hole, ring, cv, cv2, L]); g['light'] = L.name; return g
def mk_toast(c):
    pl = cyl(0.3, 0.025, (0, 0, 0.012), mat('plate', '#F4EEE4', 0.25)); t = box(0.3, 0.26, 0.05, (0, 0, 0.05), mat('toast', '#D49A5A', 0.8), 0.03)
    cr = box(0.24, 0.2, 0.004, (0, 0, 0.077), mat('tomato', '#C2452E', 0.5)); return group('toast', [pl, t, cr])
def mk_phone(c):
    b = box(0.2, 0.4, 0.025, (0, 0, 0.0125), mat('phone', c.get('color', '#23262F'), 0.3), 0.02)
    s = box(0.18, 0.37, 0.002, (0, 0, 0.026), mat('screen', '#101418', 0.2, emit=c.get('screen', '#9CC8FF'), estr=0 if c.get('down') else 2.0)); return group('phone', [b, s])
def mk_glass(c):
    g = cup_shell(0.11, 0.3, (0, 0, 0), mat('glass', '#DDEEF5', 0.05, trans=1.0), 0.008); w = cyl(0.1, 0.2, (0, 0, 0.11), mat('water', '#CFEAF5', 0.05, trans=0.35)); return group('glass', [g, w])
def mk_plant(c):
    pot = cyl(0.17, 0.3, (0, 0, 0.15), mat('pot', '#C9693F', 0.7)); soil = cyl(0.155, 0.01, (0, 0, 0.29), mat('soil', '#3A2618', 0.9))
    lv = mat('leaf', c.get('color', P['accent']), 0.55); ls = []
    for i, (x, y, z, r) in enumerate([(0, 0, 0.45, 0.14), (-0.1, 0.03, 0.55, 0.11), (0.1, -0.02, 0.58, 0.12), (0.02, 0.05, 0.7, 0.1), (-0.05, -0.05, 0.38, 0.1)]):
        s = sph(r, (x, y, z), lv); s.scale = (1, 0.8, 1.25); ls.append(s)
    return group('plant', [pot, soil] + ls)
def mk_candle(c):
    w = cyl(0.07, 0.22, (0, 0, 0.11), mat('wax', '#F3E9D8', 0.6)); f = sph(0.02, (0, 0, 0.255), mat('flame', '#FFD27A', 0.5, emit='#FFB24A', estr=25)); f.scale = (1, 1, 1.8)
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0.3)); L = bpy.context.object; L.data.color = hexc('#FFB24A')[:3]; L.data.energy = 6; L.data.shadow_soft_size = 0.05
    return group('candle', [w, f, L])
def mk_sphere(c):
    s = sph(c.get('r', 0.22), (0, 0, c.get('r', 0.22)), mat('orb', c.get('color', P['accent']), 0.35)); g = group('sphere', [s]); g['breath'] = 1; return g
def mk_keys(c):
    gm = mat('keym', '#C9CDD2', 0.25, 1.0); r = tor(0.06, 0.008, (0, 0, 0.008), gm)
    k1 = box(0.22, 0.05, 0.008, (0.15, 0.02, 0.006), mat('key1', '#E7B54A', 0.25, 1.0)); k2 = box(0.2, 0.045, 0.008, (0.12, -0.06, 0.006), gm); k2.rotation_euler = (0, 0, -0.4)
    return group('keys', [r, k1, k2])
def mk_notebook(c):
    cv = box(0.5, 0.65, 0.03, (0, 0, 0.015), mat('nb', c.get('color', '#C65A57'), 0.7), 0.01); pg = box(0.47, 0.62, 0.006, (0.0, 0, 0.033), mat('page', '#FBF7EE', 0.9))
    pen = cyl(0.012, 0.5, (0.32, 0, 0.012), mat('pen', '#22303C', 0.3), 16); pen.rotation_euler = (math.pi / 2, 0, 0.15); return group('notebook', [cv, pg, pen])
def mk_pack(c):
    b = box(0.16, 0.06, 0.24, (0, 0, 0.12), mat('pack', '#F2F0EA', 0.5), 0.008); t = box(0.162, 0.062, 0.06, (0, 0, 0.21), mat('packtop', c.get('color', '#B23A2E'), 0.5), 0.008)
    return group('pack', [b, t])
def mk_spray(c):
    # pulverizador de limpieza: botella con líquido, cabezal y gatillo (sin marca)
    bt = mat('spray', c.get('color', '#7FC4C9'), 0.15, trans=0.6); liq = mat('sprayliq', c.get('liquid', '#9FD8DC'), 0.1, trans=0.8)
    b = cyl(0.075, 0.34, (0, 0, 0.17), bt, 40); b.scale = (1.0, 0.7, 1.0)
    l = cyl(0.068, 0.22, (0, 0, 0.115), liq, 40); l.scale = (1.0, 0.68, 1.0)
    sh = sph(0.06, (0, 0, 0.335), bt); sh.scale = (1.2, 0.85, 0.6)
    nk = cyl(0.032, 0.08, (0, 0, 0.385), mat('spraytrig', c.get('trigger', '#22303C'), 0.4), 24)
    hd = box(0.15, 0.065, 0.065, (0.035, 0, 0.445), mat('spraycap', c.get('cap', '#F4EEE4'), 0.4), 0.015)
    tr = box(0.03, 0.045, 0.1, (0.06, 0, 0.38), mat('spraytrig', c.get('trigger', '#22303C'), 0.4), 0.01); tr.rotation_euler = (0, 0.12, 0)
    lb = box(0.11, 0.004, 0.12, (0, -0.054, 0.17), mat('label', '#FBF7EE', 0.8))
    return group('spray', [b, l, sh, nk, hd, tr, lb])
def mk_sponge(c):
    # esponja de dos capas (amarilla con estropajo verde)
    a = box(0.24, 0.15, 0.07, (0, 0, 0.035), mat('sponge', c.get('color', '#F2C94C'), 0.95), 0.02)
    b = box(0.24, 0.15, 0.02, (0, 0, 0.08), mat('scour', c.get('color2', '#4F9A5E'), 0.95), 0.008)
    return group('sponge', [a, b])
def mk_lamp(c):
    m = mat('lampbase', c.get('color', '#8FA58A'), 0.35); base = cyl(0.11, 0.04, (0, 0, 0.02), m); stem = cyl(0.018, 0.36, (0, 0, 0.2), mat('lampstem', '#C9A46A', 0.25, 1.0), 24)
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.12, depth=0.22, location=(0, 0, 0.47), vertices=48); sh = smooth(setmat(bpy.context.object, mat('shade', '#F6EEDD', 0.8, emit='#FFE2B0', estr=1.5 if c.get('on', True) else 0)))
    parts = [base, stem, sh]
    if c.get('on', True):
        bpy.ops.object.light_add(type='POINT', location=(0, 0, 0.42)); L = bpy.context.object; L.data.color = hexc('#FFD39A')[:3]; L.data.energy = 18; L.data.shadow_soft_size = 0.1; parts.append(L)
    return group('lamp', parts)
def mk_bowl(c):
    # bol con pipas (o snacks): cuenco abierto y montoncito de pipas alargadas
    m = mat('bowl', c.get('color', '#F4EEE4'), 0.3); b = cup_shell(0.2, 0.12, (0, 0, 0), m, 0.014); b.scale = (1, 1, 1)
    base = cyl(0.12, 0.02, (0, 0, 0.01), m)
    fill = sph(0.18, (0, 0, 0.075), mat('bowlfill', c.get('fill', '#3A3530'), 0.8)); fill.scale = (1, 1, 0.28)
    seed = mat('seed', c.get('seed', '#2B2724'), 0.6); stripe = mat('seed2', '#D8D2C4', 0.7); parts = [b, base, fill]
    import random; rnd = random.Random(7)
    for i in range(22):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0, 0.15); x, y = r * math.cos(a), r * math.sin(a)
        s = sph(0.022, (x, y, 0.105 + 0.02 * (1 - r / 0.15)), seed if i % 3 else stripe); s.scale = (1.0, 0.55, 0.35); s.rotation_euler = (rnd.uniform(-.3, .3), 0, rnd.uniform(0, 3.14)); parts.append(s)
    for (x, y, rz) in [(0.27, -0.08, 0.6), (0.31, 0.02, 2.0), (0.24, 0.12, 1.1)]:
        s = sph(0.022, (x, y, 0.008), seed); s.scale = (1.0, 0.55, 0.35); s.rotation_euler = (0, 0, rz); parts.append(s)
    return group('bowl', parts)
def mk_vermut(c):
    # vaso bajo de vermut: cristal, vermut rojo oscuro, hielo, rodaja de naranja y aceituna pinchada
    g = cup_shell(0.1, 0.22, (0, 0, 0), mat('glass', '#DDEEF5', 0.05, trans=1.0), 0.008)
    liq = cyl(0.09, 0.14, (0, 0, 0.075), mat('vermut', c.get('color', '#7A1E1A'), 0.08, trans=0.45))
    ice = box(0.07, 0.07, 0.06, (-0.02, 0.01, 0.15), mat('ice', '#EEF6FA', 0.05, trans=0.9), 0.012); ice.rotation_euler = (0.3, 0.2, 0.5)
    org = cyl(0.06, 0.012, (0.03, -0.04, 0.15), mat('orange', '#F08A24', 0.5), 32); org.rotation_euler = (math.pi / 2, 0, 0.6)
    pick = cyl(0.004, 0.24, (0.0, 0.02, 0.2), mat('pick', '#D9B98A', 0.6), 8); pick.rotation_euler = (0.25, -0.2, 0)
    ol = sph(0.022, (0.012, 0.0, 0.245), mat('olive', '#6E7A2E', 0.35)); ol.scale = (1, 1, 1.3)
    return group('vermut', [g, liq, ice, org, pick, ol])
def mk_olives(c):
    # cuenco de aceitunas con palillos
    b = cup_shell(0.13, 0.07, (0, 0, 0), mat('bowl', c.get('color', '#F4EEE4'), 0.3), 0.012)
    om = mat('olive', '#6E7A2E', 0.35); parts = [b]
    for x, y in [(-0.05, 0.0), (0.04, 0.03), (0.0, -0.05), (0.05, -0.03), (-0.03, 0.05), (0.0, 0.01)]:
        o = sph(0.028, (x, y, 0.065), om); o.scale = (1, 1, 1.25); o.rotation_euler = (0.9, 0, x * 20); parts.append(o)
    p = cyl(0.004, 0.16, (0.02, 0.0, 0.11), mat('pick', '#D9B98A', 0.6), 8); p.rotation_euler = (0.5, 0.3, 0); parts.append(p)
    return group('olives', parts)
def mk_laptop(c):
    # portátil abierto: base con teclado y tapa inclinada hacia atrás con pantalla (on: false = apagada)
    al = mat('laptop', c.get('color', '#9AA1AA'), 0.3, 0.6); kb = mat('keyb', '#1C2028', 0.6)
    base = box(0.6, 0.42, 0.025, (0, 0, 0.0125), al, 0.01); keys = box(0.52, 0.2, 0.004, (0, 0.06, 0.026), kb); pad = box(0.18, 0.1, 0.003, (0, -0.13, 0.026), mat('pad', '#7E858E', 0.35, 0.5))
    hinge = bpy.data.objects.new('hinge', None); bpy.context.collection.objects.link(hinge); hinge.location = (0, 0.2, 0.025)
    lid = box(0.6, 0.014, 0.4, (0, 0, 0.2), al, 0.008)
    scr = box(0.55, 0.003, 0.35, (0, -0.009, 0.2), mat('lscreen', '#0C1016', 0.2, emit=c.get('screen', '#8EC9FF'), estr=2.2 if c.get('on', True) else 0))
    lid.parent = hinge; scr.parent = hinge; hinge.rotation_euler = (math.radians(-c.get('tilt', 14)), 0, 0)
    g = group('laptop', [base, keys, pad]); hinge.parent = g; return g
def mk_tissues(c):
    # caja de pañuelos de papel con un pañuelo asomando (color de la caja, color2 de la franja)
    m = mat('tbox', c.get('color', '#E9DCC8'), 0.6); st = mat('tbox2', c.get('color2', '#8FA58A'), 0.6)
    b = box(0.34, 0.18, 0.13, (0, 0, 0.065), m, 0.01); band = box(0.345, 0.185, 0.035, (0, 0, 0.03), st, 0.008)
    slot = box(0.2, 0.05, 0.004, (0, 0, 0.131), mat('tslot', '#5A5048', 0.9))
    tw = mat('tissue', '#FBF9F5', 0.95); parts = [b, band, slot]
    for (x, y, z, r, sx, sy, sz) in [(0, 0, 0.17, 0.06, 1.2, 0.5, 1.0), (-0.03, 0.01, 0.21, 0.045, 1.0, 0.45, 1.1), (0.03, -0.01, 0.2, 0.04, 0.9, 0.4, 1.2)]:
        t = sph(r, (x, y, z), tw); t.scale = (sx, sy, sz); t.rotation_euler = (0.15, 0.1, 0.2); parts.append(t)
    return group('tissues', parts)
def mk_teapot(c):
    # tetera de cerámica: cuerpo redondo, tapa con pomo, pitorro y asa (color del cuerpo)
    m = mat('teapot', c.get('color', '#F4EEE4'), 0.25); b = sph(0.17, (0, 0, 0.15), m); b.scale = (1, 1, 0.85)
    base = cyl(0.11, 0.02, (0, 0, 0.01), m); lid = cyl(0.09, 0.03, (0, 0, 0.29), m); knob = sph(0.03, (0, 0, 0.32), mat('teaknob', c.get('knob', '#C9A46A'), 0.3, 0.6))
    sp = cyl(0.025, 0.2, (0.2, 0, 0.2), m, 24); sp.rotation_euler = (0, math.radians(-50), 0)
    h = tor(0.08, 0.016, (-0.19, 0, 0.17), m, (math.pi / 2, 0, 0))
    return group('teapot', [b, base, lid, knob, sp, h])
MK = dict(teapot=mk_teapot, tissues=mk_tissues, laptop=mk_laptop, bowl=mk_bowl, vermut=mk_vermut, olives=mk_olives, spray=mk_spray, sponge=mk_sponge, cup=mk_cup, mug=mk_mug, ashtray=mk_ashtray, cig=mk_cig, pendant=mk_pendant, toast=mk_toast, phone=mk_phone, glass=mk_glass,
          plant=mk_plant, candle=mk_candle, sphere=mk_sphere, keys=mk_keys, notebook=mk_notebook, pack=mk_pack, lamp=mk_lamp)

# ---------- decorados ----------
def window(x, z, w, h, kind):
    sky = {'morning': ('#FFE9B8', 3.0), 'day': ('#CFE6F5', 3.0), 'dusk': ('#FF9E6A', 3.0), 'night': ('#1B2A55', 1.5), 'rain': ('#9FB0C2', 2.2)}[kind]
    fr = box(w + 0.12, 0.06, h + 0.12, (x, 1.48, z), mat('frame', '#F4EEE4' if kind != 'night' else '#2A3346', 0.6))
    gl = box(w, 0.02, h, (x, 1.44, z), mat('sky_' + kind, sky[0], 1.0, emit=sky[0], estr=sky[1]))
    mul = box(0.04, 0.03, h, (x, 1.42, z), fr.data.materials[0]); mul2 = box(w, 0.03, 0.04, (x, 1.42, z), fr.data.materials[0])
    if kind == 'night':
        for i, (dx, dz) in enumerate([(-.3, .2), (.25, .35), (.1, -.25), (-.15, -.1), (.35, -.05)]):
            box(0.06, 0.01, 0.08, (x + dx * w, 1.425, z + dz * h), mat('win', '#FFD27A', 1, emit='#FFD27A', estr=4))
    if kind == 'rain':
        # lluvia: gotas y regueros en el cristal (tarde gris)
        import random; rnd = random.Random(11); dm = mat('drop', '#E8F0F7', 0.05, emit='#E8F0F7', estr=1.2)
        for i in range(70):
            dx, dz = rnd.uniform(-0.47, 0.47) * w, rnd.uniform(-0.47, 0.47) * h
            if i % 4 == 0: box(0.008, 0.008, rnd.uniform(0.08, 0.22), (x + dx, 1.428, z + dz), dm)
            else: d = sph(rnd.uniform(0.006, 0.013), (x + dx, 1.43, z + dz), dm); d.scale = (1, 0.4, 1.3)
def build_set(sc):
    st = sc.get('set', {}); kind = st.get('sky', 'day'); end = st.get('type') == 'end'
    W = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']
    bg.inputs[0].default_value = hexc('#06070A' if end else P['world']); bg.inputs[1].default_value = 0.05 if end else 0.35
    if not end:
        box(8, 0.1, 6, (0, 1.55, 2.2), mat('wall', st.get('wall', P['wall']), 0.9))
        # zócalo / franja
        box(8, 0.12, 0.5, (0, 1.5, 0.05), mat('wall2', st.get('wall2', P['wall2']), 0.9))
        box(8, 6, 0.1, (0, 0, -0.85), mat('floor', P['floor'], 0.8))
        tb = box(7.0, 4.4, 0.08, (0, 0.6, -0.04), mat('table', st.get('table', P['table']), 0.45), 0.02)
        if st.get('cloth'): box(7.05, 4.45, 0.004, (0, 0.6, 0.002), mat('cloth', st['cloth'], 0.9))
        if st.get('window', True): window(st.get('winX', 0.55), 1.25, 1.1, 1.2, kind)
    # luces
    key = P['key']; rim = P['rim']
    bpy.ops.object.light_add(type='AREA', location=(-1.6, -1.8, 2.4)); L = bpy.context.object; L.data.energy = 0 if end else 260; L.data.size = 2.0; L.data.color = hexc(key)[:3]
    L.rotation_euler = (math.radians(50), 0, math.radians(-40))
    bpy.ops.object.light_add(type='AREA', location=(1.8, 1.0, 1.8)); R = bpy.context.object; R.data.energy = 30 if end else 120; R.data.size = 1.2; R.data.color = hexc(rim)[:3]
    R.rotation_euler = (math.radians(-60), math.radians(30), math.radians(120))
    if end:
        bpy.ops.object.light_add(type='AREA', location=(0, -1.5, 1.6)); F = bpy.context.object; F.data.energy = 60; F.data.size = 1.5; F.data.color = hexc('#FFD9A0')[:3]; F.rotation_euler = (math.radians(70), 0, 0)
    objs = []
    for c in sc.get('props', []):
        o = MK[c['t']](c); o.location = (c.get('x', 0), c.get('y', 0), c.get('z', 0)); o.rotation_euler = (c.get('rx', 0), c.get('ry', 0), math.radians(c.get('rot', 0)))
        s = c.get('s', 1.0); o.scale = (s, s, s); o['base'] = (o.location.x, o.location.y, o.location.z); o['s0'] = s; objs.append((o, c))
    cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data); bpy.context.collection.objects.link(cam); bpy.context.scene.camera = cam
    cam_data.lens = sc.get('cam', {}).get('lens', 50); cam_data.sensor_width = 36; cam_data.sensor_fit = 'HORIZONTAL'
    return objs, cam

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def word_t(sc_t, w):
    if w is None: return None
    if isinstance(w, (int, float)): return sc_t['start'] + w
    wl = w.lower()
    for ww, t in sc_t['words']:
        if ww.lower().strip('.,¿?¡!:;') == wl: return t
    return sc_t['start']
def pose(objs, cam, sc, sc_t, t):
    u = (t - sc_t['start']) / max(0.01, sc_t['end'] - sc_t['start'])
    c = sc.get('cam', {}); tg = Vector(c.get('target', (0, 0.1, 0.25)))
    a = math.radians(c.get('orbit', [0, 0])[0] + (c.get('orbit', [0, 0])[1] - c.get('orbit', [0, 0])[0]) * ease(u))
    d0, d1 = c.get('dist', [3.2, 2.9]); d = d0 + (d1 - d0) * ease(u); h = c.get('h', 1.1)
    cam.location = tg + Vector((math.sin(a) * d, -math.cos(a) * d, h))
    cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for o, p in objs:
        bx, by, bz = o['base']; s0 = o['s0']; sc_ = s0; z = bz
        ti = word_t(sc_t, p.get('in')); to = word_t(sc_t, p.get('out'))
        if ti is not None: k = ease((t - ti) / 0.35); sc_ *= max(0.001, k); z += (1 - k) * 0.15
        if to is not None: k = ease((t - to) / 0.4); sc_ *= max(0.001, 1 - k)
        if p['t'] == 'sphere': sc_ *= 1 + 0.08 * math.sin((t - sc_t['start']) * 2 * math.pi / 4.0)
        o.scale = (sc_, sc_, sc_); o.location = (bx, by, z)
        if p.get('spin'): o.rotation_euler[2] = math.radians(p.get('rot', 0)) + (t - sc_t['start']) * p['spin']
        if p['t'] == 'cig':
            m = bpy.data.materials[o['ember']]; b = m.node_tree.nodes['Principled BSDF']
            tf = word_t(sc_t, p.get('off')); k = 0 if tf is None else ease((t - tf) / 0.8)
            b.inputs['Emission Strength'].default_value = 8.0 * (1 - k) * (0.85 + 0.15 * math.sin(t * 9))
        if p['t'] == 'pendant':
            L = bpy.data.objects[o['light']]; tr = word_t(sc_t, p.get('glow')); k = 1.0 if p.get('glow') is True else (0 if tr is None else ease((t - tr) / 0.6))
            L.data.energy = 25 * k
            tl = word_t(sc_t, p.get('rise'))
            if tl is not None: kk = ease((t - tl) / 0.9); o.location = (bx, by, z + 0.25 * kk); o.rotation_euler[2] = math.radians(p.get('rot', 0)) + kk * math.pi * 0.5

def setup_render(w, h, samples):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transmission_bounces = 4; sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items] else 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear()
def render_to(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

items = S.get('scenes') or S.get('slides')
if '--slides' in args or '--cover' in args and S.get('type') == 'carrusel':
    which = range(len(items)) if '--slides' in args else [0]
    for i in which:
        sc = items[i]; clear(); setup_render(810, 1440, 24); objs, cam = build_set(sc)
        fake = {'start': 0, 'end': 1, 'words': []}; pose(objs, cam, sc, fake, 0.95)
        render_to(os.path.join(OUT, f's_{i + 1:02d}.png' if '--slides' in args else 'cover.png')); print('ok slide', i + 1, flush=True)
    sys.exit(0)
T = json.load(open(os.path.join(ep, 'timing.json')))
def scene_at(t):
    for i, st in enumerate(T['scenes']):
        nxt = T['scenes'][i + 1]['start'] if i + 1 < len(T['scenes']) else T['duration'] + 1
        if t < nxt: return i
    return len(T['scenes']) - 1
if '--preview' in args:
    ts = [float(x) for x in args[args.index('--preview') + 1].split(',')]
    for j, t in enumerate(ts):
        i = scene_at(t); clear(); setup_render(540, 960, 12); objs, cam = build_set(items[i]); pose(objs, cam, items[i], T['scenes'][i], t)
        render_to(os.path.join(ep, f'preview_{j + 1:02d}.png')); print('ok preview', t, flush=True)
elif '--cover' in args:
    t = float(S.get('cover', {}).get('t', T['scenes'][0]['end_speech'])); i = scene_at(t)
    clear(); setup_render(810, 1440, 24); objs, cam = build_set(items[i]); pose(objs, cam, items[i], T['scenes'][i], t); render_to(os.path.join(OUT, 'cover.png'))
elif '--frames' in args:
    n = int(math.ceil(T['duration'] * FPS_R)) + 1; cur = None
    only = None
    if '--part' in args: a, b = args[args.index('--part') + 1].split('/'); only = (int(a), int(b))
    for f in range(n):
        if only and f % only[1] != only[0]: continue
        p = os.path.join(OUT, f'f_{f:04d}.png')
        if os.path.exists(p): continue
        t = f / FPS_R; i = scene_at(t)
        if cur != i: clear(); setup_render(540, 960, 10); objs, cam = build_set(items[i]); cur = i
        pose(objs, cam, items[i], T['scenes'][i], t); render_to(p); print('ok', f, '/', n, flush=True)
