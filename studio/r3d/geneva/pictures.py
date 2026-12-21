"""12 own film pictures (Cycles): a glass-green ball bouncing, 12 pictures at 24 per second = 0.5 s per bounce, h = g(T/2)^2/2 = 0.307 m.
Writes $TC/pic/p_00.png.., the film strip texture strip.png (pictures upside down, as in a real projector) and smear_00.png (film without stops)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
from PIL import Image, ImageDraw
from kit3d import *
D = os.environ.get("TC", "/home/claude/gv"); P = f"{D}/pic"; os.makedirs(P, exist_ok=True)
if not os.path.exists(f"{P}/p_11.png"):
    sc = rk.scene(res=(528, 384), samples=12); sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    ck = lambda n, a, b, s: (lambda m: (lambda nt: (lambda c, tc: (setattr(c.inputs[1], "default_value", (*a, 1)), setattr(c.inputs[2], "default_value", (*b, 1)), setattr(c.inputs[3], "default_value", s), nt.links.new(tc.outputs["Object"], c.inputs[0]), nt.links.new(c.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])))(nt.nodes.new("ShaderNodeTexChecker"), nt.nodes.new("ShaderNodeTexCoord")))(m.node_tree) and m or m)(rk.material(n, a, 0, 0.25))
    f = rk.floor(ck("f", (0.02, 0.35, 0.5), (0.01, 0.03, 0.06), 0.5)); w = rk.floor(ck("w", (0.20, 0.06, 0.45), (0.05, 0.015, 0.13), 0.5)); w.rotation_euler.x = PI / 2; w.location.y = 0.35
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=64, ring_count=32); b = bpy.context.active_object; bpy.ops.object.shade_smooth(); b.data.materials.append(rk.material("b", (0.0, 0.62, 0.22), 0, 0.12))
    rk.area_light(sc, (-0.7, -1.0, 1.3), 22, 0.5, (0, 0, .2)); rk.area_light(sc, (0.9, -0.8, 0.9), 14, 0.5, (0, 0, .2)); rk.camera(sc, (0.12, -1.35, 0.34), (0, 0, 0.21), lens=62)
    f.scale = w.scale = (0.05,) * 3
    for i in range(12):
        s = i / 24; h = 9.81 * s * (0.5 - s) / 2; b.location = (-0.0, 0, 0.075 + h); sc.render.filepath = f"{P}/p_{i:02d}.png"; bpy.ops.render.render(write_still=True)
pics = [np.asarray(Image.open(f"{P}/p_{i:02d}.png").convert("RGB"), float) for i in range(12)]
# ---- strip: 1 frame = 35 x 19 mm -> 700 x 380 px; picture 22 x 16 mm; rounded perforations 2.80 x 1.98 mm every 4.75 mm
S = 20; W, H = 35 * S, 19 * S; st = Image.new("RGBA", (W, H * 12), (20, 17, 26, 255)); d = ImageDraw.Draw(st)
for i in range(12):
    y0 = H * (11 - i)                                       # picture i covers m = i..i+1 frames, m grows upwards
    im = Image.fromarray(pics[i].astype("uint8")).resize((22 * S, 16 * S), Image.LANCZOS).rotate(180); st.paste(im, ((W - 22 * S) // 2, y0 + int(1.5 * S)))
    for k in range(4):
        cy = y0 + (k + .5) * 4.75 * S
        for cx in (3.41 * S, W - 3.41 * S): d.rounded_rectangle((cx - 1.4 * S, cy - .99 * S, cx + 1.4 * S, cy + .99 * S), 0.5 * S, fill=(0, 0, 0, 0))
    for k in range(5):
        for cx in (0.95 * S,): d.rectangle((cx - 4, y0 + (k + .3) * H / 5, cx + 4, y0 + (k + .6) * H / 5), fill=(0, 190, 220, 255))
st.save(f"{D}/strip.png")
# ---- film without stops: every line of the screen shows the mean over one full frame height (picture + dark frame line, next picture follows)
bar = np.zeros((72, 528, 3)); lin = lambda a: (a / 255) ** 2.2
for i in range(12):
    a = np.concatenate([lin(pics[i]), bar, lin(pics[(i + 1) % 12]), bar]); n = 456; c = np.cumsum(np.concatenate([np.zeros((1,) + a.shape[1:]), a]), 0)
    s = np.stack([(c[y + n] - c[y]) / n for y in range(384)]); Image.fromarray((np.clip(s, 0, 1) ** (1 / 2.2) * 255).astype("uint8")).save(f"{P}/smear_{i:02d}.png")
sh = Image.new("RGB", (1056, 768)); [sh.paste(Image.open(f"{P}/{n}"), q) for n, q in (("p_00.png", (0, 0)), ("p_05.png", (528, 0)), ("smear_00.png", (0, 384)), ("smear_05.png", (528, 384)))]; sh.save(f"{D}/pics_check.jpg")
