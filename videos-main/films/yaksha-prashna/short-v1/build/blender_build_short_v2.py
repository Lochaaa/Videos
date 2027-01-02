"""Builds the Yaksha Prashna short in Blender 4.2 or newer.
Blender: Scripting tab > Open > this file > Run Script (the play button)."""
import bpy, json, math, os, random

def find_kit():
    """The kit folder, whether run from Blender's text editor or the command line."""
    spots = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(bpy.data.filepath)]
    spots += [os.path.dirname(bpy.path.abspath(t.filepath)) for t in bpy.data.texts if t.filepath]
    for p in spots:
        if os.path.isdir(os.path.join(p, "paintings")): return p
    raise Exception("Keep build_short.py inside the kit folder, next to 'paintings'.")

HERE = find_kit()
FPS, END = 24, 1596
DEPTH = 1.6          # 3D strength: raise for more depth, lower if faces bend
SWAY = 0.9           # how far the camera slides sideways
# scene start (seconds), zoom at start, zoom at end, slide direction
SHOTS = [(0, 1.15, 1.00, 1), (4.85, 1.02, 1.15, -1), (7.85, 1.00, 1.07, 1), (11.8, 1.00, 1.12, -1), (17.0, 1.16, 1.00, 1),
         (20.1, 1.00, 1.10, -1), (24.4, 1.12, 1.00, 1), (27.6, 1.00, 1.10, 1), (33.95, 1.10, 1.00, -1), (38.6, 1.02, 1.09, -1),
         (42.85, 1.01, 1.12, 1), (45.35, 1.09, 1.00, 1), (50.85, 1.22, 1.00, -1), (55.6, 1.00, 1.08, -1), (59.2, 1.08, 1.00, 1)]
# light rays: scene -> (left-right 0..1, top-bottom 0..1, strength); mist: scene -> strength
RAYS = {3: (.62, -.05, .5), 6: (.25, .05, .28), 7: (.52, .64, .7), 9: (.55, .1, .22), 11: (.85, -.05, .4), 13: (.507, .19, .75), 14: (.45, .15, .4), 15: (.52, .25, .3)}
MIST = {1: .34, 2: .26, 4: .16, 5: .24, 6: .26, 9: .34, 14: .12}
SPECKS = {1: 30, 3: 45, 6: 35, 7: 70, 8: 30, 9: 35, 10: 50, 11: 45, 12: 35, 13: 70, 14: 55, 15: 50}
TOP = {1, 3, 4, 5, 8}  # scenes with the caption at the top

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)      # clear the default cube, or an earlier build
sc.timeline_markers.clear()
if sc.sequence_editor: sc.sequence_editor_clear()
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, FPS
sc.frame_start, sc.frame_end = 1, END
sc.view_settings.view_transform = "Standard"     # keeps the painting's own colours
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = engine
        break
    except TypeError:
        pass

def glow(name, image=None, color=(1, 1, 1, 1)):
    """A material that shows its own colour, so no lights are needed."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    out, em = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    if image:
        t = n.new("ShaderNodeTexImage"); t.image = image
        m.node_tree.links.new(t.outputs["Color"], em.inputs["Color"])
    m.node_tree.links.new(em.outputs[0], out.inputs["Surface"])
    return m

class Nodes:
    """Small helper for building see-through glowing materials."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links; self.n.clear()
        if hasattr(self.m, "surface_render_method"): self.m.surface_render_method = "BLENDED"
    def math(self, op, a, b=0.):
        x = self.n.new("ShaderNodeMath"); x.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[k].default_value = v
            else: self.l.new(v, x.inputs[k])
        return x.outputs[0]
    def uv(self):
        t, s = self.n.new("ShaderNodeTexCoord"), self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(t.outputs["UV"], s.inputs[0]); return s.outputs[0], s.outputs[1]
    def noise(self, x, y, speed, detail=2.):
        c, t = self.n.new("ShaderNodeCombineXYZ"), self.n.new("ShaderNodeTexNoise")
        self.l.new(x, c.inputs[0]); self.l.new(y, c.inputs[1]); self.l.new(c.outputs[0], t.inputs["Vector"])
        t.noise_dimensions = "4D"; t.inputs["Scale"].default_value = 1; t.inputs["Detail"].default_value = detail
        t.inputs["W"].driver_add("default_value").driver.expression = f"frame*{speed / FPS:.5f}"
        return t.outputs[0]
    def clamp(self, v): return self.math("MINIMUM", self.math("MAXIMUM", v, 0.), 1.)
    def finish(self, strength, color, additive=True):
        out, tr = self.n.new("ShaderNodeOutputMaterial"), self.n.new("ShaderNodeBsdfTransparent")
        em = self.n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1)
        mix = self.n.new("ShaderNodeAddShader" if additive else "ShaderNodeMixShader")
        if additive: self.l.new(strength, em.inputs["Strength"])
        else: self.l.new(strength, mix.inputs[0])
        k = 0 if additive else 1
        self.l.new(tr.outputs[0], mix.inputs[k]); self.l.new(em.outputs[0], mix.inputs[k + 1]); self.l.new(mix.outputs[0], out.inputs[0])
        return self.m

def sheet(name, w, h, loc, mat, parent=None):
    """A flat rectangle."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
    for k, uv in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): (me.uv_layers.new() if k == 0 else me.uv_layers[0]).data[k].uv = uv
    ob = bpy.data.objects.new(name, me); me.materials.append(mat); sc.collection.objects.link(ob)
    ob.location, ob.parent = loc, parent
    return ob

def atmosphere(i, x0, depth_image):
    """Mist and light rays, hidden where the painting is near the camera."""
    g = Nodes(f"Atmosphere {i:02d}"); u, v = g.uv()
    t = g.n.new("ShaderNodeTexImage"); t.image = depth_image; far = g.math("SUBTRACT", 1., t.outputs[0])
    total = g.math("ADD", 0., 0.)
    if i in MIST:
        q = g.noise(g.math("MULTIPLY", u, 2.2), g.math("MULTIPLY", v, 6.), .12, 4.)
        q = g.clamp(g.math("MULTIPLY", g.math("SUBTRACT", q, .42), 3.))
        total = g.math("ADD", total, g.math("MULTIPLY", g.math("MULTIPLY", q, far), MIST[i] * .6))
    if i in RAYS:
        cu, cv, k = RAYS[i]
        x, y = g.math("MULTIPLY", g.math("SUBTRACT", u, cu), 9.), g.math("MULTIPLY", g.math("SUBTRACT", v, 1 - cv), 16.)
        d = g.math("SQRT", g.math("ADD", g.math("ADD", g.math("MULTIPLY", x, x), g.math("MULTIPLY", y, y)), .02))
        q = g.noise(g.math("MULTIPLY", g.math("DIVIDE", x, d), 5.), g.math("MULTIPLY", g.math("DIVIDE", y, d), 5.), .22)
        q = g.clamp(g.math("MULTIPLY", g.math("SUBTRACT", q, .45), 4.))
        fade = g.math("EXPONENT", g.math("MULTIPLY", d, -.17))
        total = g.math("ADD", total, g.math("MULTIPLY", g.math("MULTIPLY", q, fade), g.math("MULTIPLY", g.math("POWER", far, 2.2), k * .8)))
    sheet(f"Atmosphere {i:02d}", 9, 16, (x0, 0, DEPTH / 2 + .05), g.finish(total, (1, .76, .38) if i in RAYS and i not in (6, 9) else (.42, .66, .76)))

def ripples(x0):
    g = Nodes("Ripples"); u, v = g.uv()
    x, y = g.math("MULTIPLY", g.math("SUBTRACT", u, .5), 2.), g.math("MULTIPLY", g.math("SUBTRACT", v, .5), 2.)
    d = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", x, x), g.math("MULTIPLY", y, y)))
    w = g.n.new("ShaderNodeValue"); w.outputs[0].driver_add("default_value").driver.expression = f"frame*{5 / FPS:.4f}"
    q = g.math("POWER", g.clamp(g.math("SINE", g.math("SUBTRACT", g.math("MULTIPLY", d, 34.), w.outputs[0]))), 6.)
    sheet("Ripples", 8.4, 3.7, (x0 + .36, -4.2, DEPTH / 2 + .1), g.finish(g.math("MULTIPLY", g.math("MULTIPLY", q, g.clamp(g.math("SUBTRACT", 1., d))), .30), (1, .8, .42)))

def flash(cam, a, length, power):
    g = Nodes("Flash"); w = g.n.new("ShaderNodeValue"); o = w.outputs[0]
    for f, k in ((a, power), (a + length * .35, power * .32), (a + length, 0.)): o.default_value = k; o.keyframe_insert("default_value", frame=f)
    ob = sheet("Flash", 3, 5, (0, 0, -3), g.finish(o, (1, .86, .6)), cam)
    for f, hide in ((1, True), (a, False), (a + length + 1, True)): ob.hide_render = hide; ob.keyframe_insert("hide_render", frame=f)

rng = random.Random(7)
speck_mesh = bpy.data.meshes.new("Speck")
speck_mesh.from_pydata([(math.cos(k * math.pi / 8), math.sin(k * math.pi / 8), 0) for k in range(16)], [], [tuple(range(16))])
def specks(i, x0, a, b):
    for _ in range(SPECKS.get(i, 0)):
        ob = bpy.data.objects.new("Speck", speck_mesh); sc.collection.objects.link(ob)
        x, y, z = rng.uniform(-4, 4), rng.uniform(-8, 6.5), rng.uniform(1.2, 9); ob.scale = [rng.uniform(.012, .035)] * 3
        rise = rng.uniform(.15, .5) * (b - a) / FPS * (4 if i == 7 else 1)
        for f, dx, dy in ((a, 0, 0), (b, rng.uniform(-.5, .5), rise)): ob.location = (x0 + x + dx, y + dy, z); ob.keyframe_insert("location", frame=f)

font = bpy.data.fonts.load(os.path.join(HERE, "caption.ttf"))
cream, black = glow("Caption", color=(1, .93, .78, 1)), glow("Caption shadow", color=(0, 0, 0, 1))
speck_mesh.materials.append(glow("Speck", color=(1, .78, .36, 1)))
cams, starts = [], [s[0] for s in SHOTS] + [END / FPS]
for i, (t0, z0, z1, side) in enumerate(SHOTS, 1):
    x0, a, b = i * 40, int(t0 * FPS) + 1, int(starts[i] * FPS)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=180, y_subdivisions=320, size=1, location=(x0, 0, 0))
    o = bpy.context.object; o.name = f"Painting {i:02d}"; o.scale = (9, 16, 1)
    o.data.materials.append(glow(o.name, bpy.data.images.load(os.path.join(HERE, "paintings", f"{i:02d}.jpg"))))
    for p in o.data.polygons: p.use_smooth = True
    dimg = bpy.data.images.load(os.path.join(HERE, "depth", f"{i:02d}.png")); dimg.colorspace_settings.name = "Non-Color"
    tex = bpy.data.textures.new(f"Depth {i:02d}", "IMAGE"); tex.image = dimg; tex.extension = "EXTEND"
    d = o.modifiers.new("Depth", "DISPLACE"); d.texture, d.texture_coords, d.strength, d.mid_level = tex, "UV", DEPTH, .5
    cd = bpy.data.cameras.new(f"Camera {i:02d}"); cam = bpy.data.objects.new(cd.name, cd); sc.collection.objects.link(cam)
    cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 24, 50
    for f, z, s in ((a, z0, -side), (b, z1, side)):
        height = 16 * .92 / z * 50 / 24
        cam.location = (x0 + s * SWAY, 0, height); cam.keyframe_insert("location", frame=f)
        cam.rotation_euler = (0, math.atan2(s * SWAY, height), 0); cam.keyframe_insert("rotation_euler", frame=f)   # keep aiming at the centre
    mk = sc.timeline_markers.new(f"Scene {i:02d}", frame=a); mk.camera = cam; cams.append(cam)
    atmosphere(i, x0, dimg); specks(i, x0, a, b)
    if i == 4: ripples(x0)
    if i == 13: flash(cam, a, 22, 1.1)
    if i == 14: flash(cam, a, 14, .8)
sc.camera = cams[0]

g = Nodes("Caption shade"); u, v = g.uv()                     # soft dark patch behind the words
soft = lambda q: g.math("POWER", g.math("SINE", g.math("MULTIPLY", q, math.pi)), .9)
shade = g.finish(g.math("MULTIPLY", g.math("MULTIPLY", soft(u), soft(v)), .62), (.01, .02, .025), additive=False)

def caption(text, t0, t1, y, size=.112):
    i = max(k for k in range(15) if t0 >= SHOTS[k][0] - .01)
    words = text.split(); lines = [text]
    if len(text) > 29:                                        # two lines of similar length
        lines = min(([" ".join(words[:k]), " ".join(words[k:])] for k in range(1, len(words))), key=lambda l: max(map(len, l)))
    for mat, off, dz in ((None, 0, -4.02), (black, .005, -4.01), (cream, 0, -4)):
        if mat is None:
            ob = sheet("Caption shade", min(1.25, max(map(len, lines)) * size * .52 + .35), len(lines) * size * 1.3 + .22, (0, y, dz), shade, cams[i])
        else:
            cu = bpy.data.curves.new("Caption", "FONT"); cu.body, cu.font, cu.size = "\n".join(lines), font, size
            cu.align_x = cu.align_y = "CENTER"; cu.materials.append(mat)
            ob = bpy.data.objects.new("Caption: " + text[:30], cu); sc.collection.objects.link(ob)
            ob.parent = cams[i]; ob.location = (off, y - off, dz)
        for f, hide in ((1, True), (int(t0 * FPS) + 1, False), (int(t1 * FPS) + 5, True)):
            ob.hide_render = ob.hide_viewport = hide
            ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)

with open(os.path.join(HERE, "captions.json"), encoding="utf8") as fh:
    lines_ = json.load(fh)
    for n, (t0, t1, text) in enumerate(lines_):
        if n + 1 < len(lines_): t1 = min(t1, lines_[n + 1][0] - 7 / FPS)      # never overlap the next caption
        i = max(k for k in range(15) if t0 >= SHOTS[k][0] - .01) + 1
        caption(text, t0, t1, .62 if i in TOP else -.12 if i == 15 else -.56)
caption("YAKSHA", 63.1, 66.4, .05, .2)
caption("PRASHNA", 63.1, 66.4, -.13, .2)

se = sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
strips.new_sound("Sound", os.path.join(HERE, "sound.wav"), 1, 1)
sc.render.use_sequencer = True
sc.sync_mode = "AUDIO_SYNC"
r = sc.render.image_settings
if hasattr(r, "media_type"): r.media_type = "VIDEO"
r.file_format = "FFMPEG"
ff = sc.render.ffmpeg; ff.format, ff.codec, ff.constant_rate_factor, ff.audio_codec, ff.audio_bitrate = "MPEG4", "H264", "HIGH", "AAC", 256
sc.render.filepath = "//yaksha-prashna-blender.mp4"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "yaksha-prashna.blend"))
print("Done: yaksha-prashna.blend saved. Press Ctrl+F12 to render.")
