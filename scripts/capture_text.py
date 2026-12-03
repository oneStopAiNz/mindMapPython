"""Close-up render of the 3D topic text with the viewport's real transform
chain, to eyeball orientation + bevel cleanliness. Run:
    python scripts/capture_text.py tmp/text_check.png
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import moderngl
import numpy as np

from mindmap.app.viewport import FRAG_TEXT, VERT_LAMBERT
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.render.textgeom import build_text_mesh
from mindmap.render.typeface import TypeFace
from mindmap.spec_constants import CAMERA, TOPIC

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1] if len(sys.argv) > 1 else root / "tmp" / "text_check.png")
out.parent.mkdir(parents=True, exist_ok=True)

ctx = moderngl.create_standalone_context()
w, h = 900, 700
tex = ctx.texture((w, h), 4)
fbo = ctx.framebuffer(color_attachments=[tex],
                      depth_attachment=ctx.depth_renderbuffer((w, h)))
fbo.use()
ctx.enable(moderngl.DEPTH_TEST)

prog = ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_TEXT)
face = TypeFace(root / "src" / "mindmap" / "data" / "fonts" /
                "helvetiker_bold.typeface.json")

# camera at a 3/4 angle so the extruded sides + bevel fillets catch the lights
eye = np.array([-140.0, 235.0, -320.0], "f4")
view = look_at(eye, np.array([0.0, 150.0, 0.0], "f4"))
proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
mvp = proj @ view
prog["u_mvp"].write(mb(mvp))
prog["u_camera_pos"].write(eye.astype("f4").tobytes())
prog["uSpec"].value = 1.0
prog["uShin"].value = 42.0
# two neon point lights in front, like the topic lights in the real scene
pl_pos = [(-220.0, 260.0, -260.0), (220.0, 40.0, -260.0)]
pl_col = [(1.0, 0.25, 0.15), (0.15, 0.8, 1.0)]
while len(pl_pos) < 24:
    pl_pos.append((0.0, -9999.0, 0.0))
    pl_col.append((0.0, 0.0, 0.0))
prog["uPlCount"].value = 2
prog["uPlPos"].value = pl_pos
prog["uPlCol"].value = pl_col

ctx.clear(0.05, 0.05, 0.08, 1.0)

msgs = ["Components & Objects 8%"]
for i, msg in enumerate(msgs):
    mesh = build_text_mesh(face, msg)
    vb = ctx.buffer(mesh["position"].tobytes())
    nb = ctx.buffer(mesh["normal"].tobytes())
    # same chain as viewport.py, but 0.35 scale for a close-up inspection
    m_txt = (trs(position=(0.0, 150.0, 0.0))
             @ trs(rotation_euler=(0.0, math.pi, 0.0))
             @ trs(position=(0.0, 0.0, 26.0))
             @ np.diag([0.35, 0.35, 0.35, 1.0]))
    prog["u_model"].write(mb(m_txt))
    prog["uEm"].value = 0.18        # keep emissive low so shading/highlights read
    prog["u_color"].write(np.array([0.75, 0.78, 0.88], "f4").tobytes())
    vao = ctx.vertex_array(prog, [(vb, "3f", "in_position"),
                                  (nb, "3f", "in_normal")])
    vao.render(moderngl.TRIANGLES)
    vao.release(); vb.release(); nb.release()
print("GL error:", ctx.error)

data = np.frombuffer(tex.read(), np.uint8).reshape(h, w, 4)[::-1]
try:
    from PIL import Image
    Image.fromarray(np.dstack([data[..., 2], data[..., 1], data[..., 0]]), "RGB").save(out)
    print("saved", out)
except ImportError:
    print("PIL missing")
