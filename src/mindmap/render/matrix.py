"""mat4 utilities (numpy = MATHEMATICAL matrices for column-vector use: clip = P @ V @ M @ p).

Upload rule: OpenGL uniforms expect COLUMN-major bytes, i.e. the transpose of a
row-major numpy array. Always use ``mb(M)`` for mat4 uniform writes; never
``M.tobytes()`` directly.
"""

from __future__ import annotations

import math

import numpy as np


def mb(m: np.ndarray) -> bytes:
    """Column-major bytes for GLSL 'uniform mat4' (upload of the mathematical m)."""
    return np.ascontiguousarray(m.T, dtype="f4").tobytes()


def perspective(fov_deg: float, aspect: float, near: float, far: float) -> np.ndarray:
    f = 1.0 / math.tan(math.radians(fov_deg) / 2.0)
    m = np.zeros((4, 4), dtype="f4")
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m


def look_at(eye, center, up=(0.0, 1.0, 0.0)) -> np.ndarray:
    eye = np.asarray(eye, dtype="f8")
    center = np.asarray(center, dtype="f8")
    up = np.asarray(up, dtype="f8")
    z = eye - center
    n = np.linalg.norm(z)
    z = z / n if n > 1e-9 else z
    x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-6:
        x = np.array([1.0, 0.0, 0.0])
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)
    m = np.eye(4, dtype="f4")
    m[0, :3] = x
    m[1, :3] = y
    m[2, :3] = z
    m[0, 3] = -float(x @ eye)
    m[1, 3] = -float(y @ eye)
    m[2, 3] = -float(z @ eye)
    return m


def trs(position=(0, 0, 0), rotation_euler=(0, 0, 0), scale=(1, 1, 1)) -> np.ndarray:
    """T @ Rz @ Ry @ Rx @ S (translation stays in column 3, unscaled)."""
    tx, ty, tz = position
    rx, ry, rz = rotation_euler
    sx, sy, sz = scale
    cx, sxr = math.cos(rx), math.sin(rx)
    cy, syr = math.cos(ry), math.sin(ry)
    cz, szr = math.cos(rz), math.sin(rz)
    rz_m = np.array([[cz, -szr, 0, 0], [szr, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    ry_m = np.array([[cy, 0, syr, 0], [0, 1, 0, 0], [-syr, 0, cy, 0], [0, 0, 0, 1]])
    rx_m = np.array([[1, 0, 0, 0], [0, cx, -sxr, 0], [0, sxr, cx, 0], [0, 0, 0, 1]])
    s = np.diag([sx, sy, sz, 1.0])
    t = np.eye(4)
    t[:3, 3] = (tx, ty, tz)
    return (t @ rz_m @ ry_m @ rx_m @ s).astype("f4")
