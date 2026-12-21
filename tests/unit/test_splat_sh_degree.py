"""Config-selected spherical-harmonic degree for Gaussian splats (config/mindmap.json).

Covers:
  * config loading: defaults, file values, validation, MINDMAP_CONFIG override,
    and that the shipped config/mindmap.json is valid;
  * the packer: texel stride per degree, degree 3 unchanged, lower degrees keep
    the leading coefficients and zero the rest;
  * the numpy oracle (attr_cpu) with sh_degree: equal to full degree on a
    payload whose higher bands are zeroed (pure numpy, no GL);
  * GPU: the SH texture shrinks with the degree and a lower degree changes the
    rendered picture (GL 3.3 standalone context; `gpu`-marked so only the
    real-GPU leg runs them).
"""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap import config as cfgmod
from mindmap.render.matrix import look_at, perspective, trs
from mindmap.render.splatpack import SH_COEFFS, pack_sh, sh_stride

EYE = np.array([0.0, 2.0, 9.0])
VIEW = look_at(EYE, np.array([0.0, 0.0, 0.0]))
PROJ = perspective(60.0, 16 / 9, 1.0, 100.0)
MODEL = trs(position=(0.3, -0.2, 0.5), rotation_euler=(0.1, 0.4, 0.2),
            scale=(1.3, 1.1, 0.9))
FOCAL = (300.0, 300.0)
VPX = (640, 480)


def _payload(rng, n, with_sh=True):
    c = rng.uniform(-4, 4, (n, 3)).astype("f4")
    q = rng.normal(size=(n, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    return {"n": n, "has_sh": bool(with_sh), "center": c, "quat": q.astype("f2"),
            "scale": np.exp(rng.uniform(-6, -3, (n, 3))).astype("f2"),
            "color": rng.uniform(-0.5, 1.5, (n, 3)).astype("f2"),
            "alpha": rng.uniform(0.02, 1.0, n).astype("f4"),
            "sh": (rng.uniform(-1, 1, (n, 45)).astype("f2") if with_sh else None)}


def _write(tmp_path, body):
    p = tmp_path / "mindmap.json"
    p.write_text(json.dumps(body), encoding="utf-8")
    return p


# ------------------------------------------------------------------ config
def test_missing_file_defaults_to_full_degree(tmp_path):
    cfg = cfgmod.load_config(tmp_path / "absent.json")
    assert cfgmod.splat_sh_degree(cfg) == 3


def test_file_value_is_read(tmp_path):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"sh_degree": 1}}))
    assert cfgmod.splat_sh_degree(cfg) == 1


def test_partial_file_keeps_other_defaults(tmp_path):
    cfg = cfgmod.load_config(_write(tmp_path, {"other": {"x": 1}}))
    assert cfgmod.splat_sh_degree(cfg) == 3


@pytest.mark.parametrize("bad", [4, -1, 2.5, "2", True, None])
def test_invalid_degree_is_rejected(tmp_path, bad):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"sh_degree": bad}}))
    with pytest.raises(ValueError, match="sh_degree"):
        cfgmod.splat_sh_degree(cfg)


def test_top_level_must_be_an_object(tmp_path):
    with pytest.raises(ValueError, match="top level"):
        cfgmod.load_config(_write(tmp_path, [1, 2]))


def test_env_var_selects_the_file(tmp_path, monkeypatch):
    p = _write(tmp_path, {"splat": {"sh_degree": 0}})
    monkeypatch.setenv("MINDMAP_CONFIG", str(p))
    assert cfgmod.config_path() == p
    assert cfgmod.splat_sh_degree() == 0


def test_shipped_config_is_valid():
    assert cfgmod.DEFAULT_PATH.exists()
    assert cfgmod.splat_sh_degree(cfgmod.load_config(cfgmod.DEFAULT_PATH)) in cfgmod.SH_DEGREES


def test_frozen_config_resolves_beside_launcher(tmp_path, monkeypatch):
    """Packaged exes read config/mindmap.json beside the binary — regression
    for the onefile build silently losing lod_bundles (2026-12-22)."""
    import sys
    exe = tmp_path / "MindMapApp"
    exe.write_text("")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    assert cfgmod._default_path() == tmp_path / "config" / "mindmap.json"


def test_frozen_config_resolves_beside_mac_app(tmp_path, monkeypatch):
    import sys
    mac = tmp_path / "MindMapApp.app" / "Contents" / "MacOS"
    mac.mkdir(parents=True)
    exe = mac / "MindMapApp"
    exe.write_text("")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    assert cfgmod._default_path() == tmp_path / "config" / "mindmap.json"


# ------------------------------------------------------------------ packer
@pytest.mark.parametrize("deg,stride", [(0, 1), (1, 4), (2, 9), (3, 16)])
def test_stride_per_degree(deg, stride):
    assert sh_stride(deg) == stride
    assert SH_COEFFS.get(deg, 0) == stride - 1


def test_full_degree_packs_the_historic_layout():
    rng = np.random.default_rng(3)
    pl = _payload(rng, 50)
    got = pack_sh(pl, 3)
    # the pre-config layout: slot 0 unused, slots 1..15 = channel-major f_rest transposed
    ref = np.zeros((50, 16, 4), "f2")
    ref[:, 1:16, :3] = np.asarray(pl["sh"], "f2").reshape(50, 3, 15).transpose(0, 2, 1)
    assert got.shape == (50, 64)
    assert np.array_equal(got, ref.reshape(50, 64))
    assert np.array_equal(pack_sh(pl), got)              # default is full degree


@pytest.mark.parametrize("deg", [1, 2])
def test_lower_degree_keeps_leading_coefficients(deg):
    rng = np.random.default_rng(4)
    pl = _payload(rng, 40)
    full = pack_sh(pl, 3).reshape(40, 16, 4)
    low = pack_sh(pl, deg).reshape(40, sh_stride(deg), 4)
    k = SH_COEFFS[deg]
    assert np.array_equal(low[:, 1:1 + k], full[:, 1:1 + k])
    assert np.all(low[:, 0] == 0)


def test_degree_zero_and_no_sh_pack_zeros():
    rng = np.random.default_rng(5)
    pl = _payload(rng, 7)
    assert pack_sh(pl, 0).shape == (7, 4)
    assert not pack_sh(pl, 0).any()
    pl["sh"] = None
    assert not pack_sh(pl, 3).any()


# ------------------------------------------------------------------ oracle
def test_oracle_degree_equals_zeroed_higher_bands():
    """attr_cpu(sh_degree=d) must match full degree on a payload whose bands
    above d are zero: the GPU stores and evaluates only the configured bands."""
    from mindmap.render.splatattr import attr_cpu
    rng = np.random.default_rng(6)
    pl = _payload(rng, 300)
    for deg in (1, 2):
        keep_coeffs = SH_COEFFS[deg]
        zeroed = dict(pl)
        sh = np.asarray(pl["sh"]).reshape(300, 3, 15).copy()
        sh[:, :, keep_coeffs:] = 0.0
        zeroed["sh"] = sh.reshape(300, 45)
        a_deg, keep_a = attr_cpu(pl, MODEL, VIEW, PROJ @ VIEW, FOCAL, VPX, EYE,
                                 max_radius=120.0, sh_degree=deg)
        a_ref, keep_b = attr_cpu(zeroed, MODEL, VIEW, PROJ @ VIEW, FOCAL, VPX, EYE,
                                 max_radius=120.0, sh_degree=3)
        assert np.array_equal(keep_a, keep_b)
        assert np.allclose(a_deg[keep_a], a_ref[keep_a], atol=1e-5)


# ------------------------------------------------------------------ GPU
@pytest.fixture()
def ctx():
    moderngl = pytest.importorskip("moderngl")
    try:
        c = moderngl.create_standalone_context()
    except Exception:
        pytest.skip("no GL context available")
    yield c
    c.release()


def _render(ctx, rec):
    W, H = VPX
    tex = ctx.texture((W, H), 4)
    fbo = ctx.framebuffer(color_attachments=[tex])
    fbo.use()
    ctx.clear(0.0, 0.0, 0.0, 1.0)
    rec.draw(VIEW, PROJ @ VIEW, MODEL, (W, H), FOCAL, EYE, alpha_cut=0.0)
    ctx.finish()
    assert ctx.error == "GL_NO_ERROR"
    img = np.frombuffer(fbo.read(components=3), "u1").reshape(H, W, 3).astype(int)
    fbo.release()
    tex.release()
    return img


@pytest.mark.gpu
def test_gpu_records_shrink_with_degree(ctx):
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT
    from mindmap.render.splatgpu import SplatGpu
    prog = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    pl = _payload(np.random.default_rng(7), 20000)
    sizes = {}
    for deg in (3, 2, 1, 0):
        rec = SplatGpu(ctx, prog, pl, sh_degree=deg)
        assert rec.ready and rec.sh_stride == sh_stride(deg)
        sizes[deg] = rec.gpu_bytes
        rec.release()
    assert sizes[3] > sizes[2] > sizes[1] > sizes[0]


# gpu-marked like the sibling GPU suites: on software GL (llvmpipe in CI) the
# context CREATES fine but the indirect-draw path errors, which the skip-on-
# create fixture cannot catch — these belong to the real-GPU leg (-m gpu,
# e.g. inside the RunPod pod), not the headless matrix.
@pytest.mark.gpu
def test_lower_degree_changes_the_picture(ctx):
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT
    from mindmap.render.splatgpu import SplatGpu
    prog = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    pl = _payload(np.random.default_rng(8), 3000)
    imgs = {}
    for deg in (3, 1, 0):
        rec = SplatGpu(ctx, prog, pl, sh_degree=deg)
        imgs[deg] = _render(ctx, rec)
        rec.release()
    assert imgs[3].sum() > 0
    assert np.abs(imgs[3] - imgs[0]).sum() > 0      # SH bands visibly matter
    assert np.abs(imgs[3] - imgs[1]).sum() > 0
