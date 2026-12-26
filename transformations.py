"""Geometric transformation matrices and their application to images.

All matrices are built in Cartesian coordinates (y axis pointing up) with the
origin at the image center. When applied to an image they are converted to
pixel coordinates (y axis pointing down) automatically.
"""
from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

ROTATION = "Rotation"
SCALING = "Scaling"
REFLECTION = "Reflection"
SHEARING = "Shearing"
TRANSLATION = "Translation"
KINDS = [ROTATION, SCALING, REFLECTION, SHEARING, TRANSLATION]

REFLECT_X = "X-axis"
REFLECT_Y = "Y-axis"
REFLECT_DIAG = "Line y = x"
REFLECTIONS = [REFLECT_X, REFLECT_Y, REFLECT_DIAG]

SHEAR_H = "Horizontal"
SHEAR_V = "Vertical"
SHEARS = [SHEAR_H, SHEAR_V]

MAX_SIDE = 700
MAX_CANVAS_PIXELS = 12_000_000
FRAME_COLOR = (229, 48, 26, 255)


# ---------- matrices ----------

def build_matrix(kind: str, **p) -> np.ndarray:
    if kind == ROTATION:
        t = np.radians(p["theta"])
        c, s = np.cos(t), np.sin(t)
        return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    if kind == SCALING:
        return np.diag([p["sx"], p["sy"], 1.0]).astype(float)
    if kind == REFLECTION:
        axis = p["axis"]
        if axis == REFLECT_X:
            return np.diag([1.0, -1.0, 1.0])
        if axis == REFLECT_Y:
            return np.diag([-1.0, 1.0, 1.0])
        if axis == REFLECT_DIAG:
            return np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    if kind == SHEARING:
        k = p["k"]
        if p["direction"] == SHEAR_H:
            return np.array([[1.0, k, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
        return np.array([[1.0, 0.0, 0.0], [k, 1.0, 0.0], [0.0, 0.0, 1.0]])
    if kind == TRANSLATION:
        return np.array([[1.0, 0.0, p["tx"]], [0.0, 1.0, p["ty"]], [0.0, 0.0, 1.0]])
    raise ValueError("Unknown transformation type.")


def _fmt(x: float) -> str:
    x = round(float(x), 3) + 0.0
    return f"{x:g}"


def matrix_latex(m: np.ndarray) -> str:
    rows = [" & ".join(_fmt(v) for v in row) for row in m]
    return r"\begin{bmatrix}" + r"\\".join(rows) + r"\end{bmatrix}"


def symbolic_latex(kind: str, m: np.ndarray, **p) -> str:
    if kind == ROTATION:
        return (r"\begin{bmatrix}\cos\theta & -\sin\theta & 0\\ "
                r"\sin\theta & \cos\theta & 0\\ 0 & 0 & 1\end{bmatrix}")
    if kind == SCALING:
        return r"\begin{bmatrix}s_x & 0 & 0\\ 0 & s_y & 0\\ 0 & 0 & 1\end{bmatrix}"
    if kind == SHEARING:
        if p["direction"] == SHEAR_H:
            return r"\begin{bmatrix}1 & k & 0\\ 0 & 1 & 0\\ 0 & 0 & 1\end{bmatrix}"
        return r"\begin{bmatrix}1 & 0 & 0\\ k & 1 & 0\\ 0 & 0 & 1\end{bmatrix}"
    if kind == TRANSLATION:
        return r"\begin{bmatrix}1 & 0 & t_x\\ 0 & 1 & t_y\\ 0 & 0 & 1\end{bmatrix}"
    return matrix_latex(m)


# ---------- images ----------

def sample_image_array(w: int = 600, h: int = 400) -> np.ndarray:
    """Landscape-style sample image, deliberately asymmetric so every transformation is easy to see."""
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(30 + 120 * t), int(60 + 130 * t), int(140 + 90 * t)))
    d.ellipse((w - 150, 40, w - 80, 110), fill=(250, 204, 21))
    d.polygon([(0, 300), (150, 140), (300, 300)], fill=(51, 65, 85))
    d.polygon([(200, 300), (380, 100), (560, 300)], fill=(71, 85, 105))
    d.rectangle((0, 290, w, h), fill=(22, 101, 52))
    d.rectangle((60, 310, 140, 370), fill=(180, 83, 9))
    d.polygon([(50, 310), (100, 270), (150, 310)], fill=(127, 29, 29))
    d.rectangle((90, 335, 110, 370), fill=(250, 250, 250))
    # letter F as an orientation marker
    d.rectangle((20, 20, 34, 90), fill="white")
    d.rectangle((20, 20, 70, 34), fill="white")
    d.rectangle((20, 52, 56, 64), fill="white")
    d.rectangle((0, 0, w - 1, h - 1), outline="white", width=3)
    return np.array(img.convert("RGBA"))


def load_image(file) -> np.ndarray:
    img = Image.open(file)
    img = ImageOps.exif_transpose(img).convert("RGBA")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    return np.array(img)


def apply_to_image(img: np.ndarray, m: np.ndarray, show_frame: bool = True) -> np.ndarray:
    """Apply a 3x3 matrix (Cartesian coordinates, origin at the image center) to an RGBA image.

    The output canvas grows automatically so that both the original frame and the
    transformed image are fully visible.
    """
    h, w = img.shape[:2]
    cx, cy = w / 2.0, h / 2.0

    # pixel (u, v) -> Cartesian (x, y) = (u - cx, cy - v)
    c = np.array([[1.0, 0.0, -cx], [0.0, -1.0, cy], [0.0, 0.0, 1.0]])
    m_pix = np.linalg.inv(c) @ m @ c

    corners = np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], dtype=float)
    moved = m_pix @ corners
    allx = np.concatenate([corners[0], moved[0]])
    ally = np.concatenate([corners[1], moved[1]])
    min_x, max_x = np.floor(np.round(allx.min(), 6)), np.ceil(np.round(allx.max(), 6))
    min_y, max_y = np.floor(np.round(ally.min(), 6)), np.ceil(np.round(ally.max(), 6))
    out_w, out_h = int(max_x - min_x), int(max_y - min_y)

    if out_w * out_h > MAX_CANVAS_PIXELS:
        raise ValueError("The transformed image is too large to display. Try smaller parameter values.")

    shift = np.array([[1.0, 0.0, -min_x], [0.0, 1.0, -min_y], [0.0, 0.0, 1.0]])
    affine = (shift @ m_pix)[:2]
    out = cv2.warpAffine(
        img, affine, (out_w, out_h),
        flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0),
    )

    if show_frame:
        frame = (shift @ corners)[:2].T
        pts = np.round(frame).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(out, [pts], True, FRAME_COLOR, 2, cv2.LINE_AA)
    return out
