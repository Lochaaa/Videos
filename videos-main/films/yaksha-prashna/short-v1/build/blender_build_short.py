"""Builds the Yaksha Prashna short in Blender 4.2 or newer.
Blender: Scripting tab > Open > this file > Run Script (the play button)."""
import bpy, json, math, os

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

font = bpy.data.fonts.load(os.path.join(HERE, "caption.ttf"))
cream, black = glow("Caption", color=(1, .93, .78, 1)), glow("Caption shadow", color=(0, 0, 0, 1))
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
sc.camera = cams[0]

def caption(text, t0, t1, y, size=.112):
    i = max(k for k in range(15) if t0 >= SHOTS[k][0] - .01)
    words, lines = text.split(), [""]
    if len(text) < 30: words = [text]          # short captions stay on one line
    for w in words:
        if len(lines[-1]) + len(w) > 25: lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    for mat, off, dz in ((black, .012, -4.01), (cream, 0, -4)):
        cu = bpy.data.curves.new("Caption", "FONT"); cu.body, cu.font, cu.size = "\n".join(lines), font, size
        cu.align_x = cu.align_y = "CENTER"; cu.materials.append(mat)
        ob = bpy.data.objects.new("Caption: " + text[:30], cu); sc.collection.objects.link(ob)
        ob.parent = cams[i]; ob.location = (off, y - off, dz)
        for f, hide in ((1, True), (int(t0 * FPS) + 1, False), (int(t1 * FPS) + 5, True)):
            ob.hide_render = ob.hide_viewport = hide
            ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)

with open(os.path.join(HERE, "captions.json"), encoding="utf8") as fh:
    for t0, t1, text in json.load(fh):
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
sc.render.filepath = os.path.join(HERE, "yaksha-prashna-blender.mp4")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "yaksha-prashna.blend"))
print("Done: yaksha-prashna.blend saved. Press Ctrl+F12 to render.")
