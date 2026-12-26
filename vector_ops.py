"""Pure vector operations (no Streamlit dependency)."""
from __future__ import annotations

import numpy as np

EPS = 1e-12


def to_array(components) -> np.ndarray:
    return np.asarray(components, dtype=float)


def _check_same_dim(a: np.ndarray, b: np.ndarray) -> None:
    if a.shape != b.shape:
        raise ValueError("Both vectors must have the same number of components.")


def _check_nonzero(v: np.ndarray, name: str) -> None:
    if np.linalg.norm(v) < EPS:
        raise ValueError(f"Vector {name} cannot be the zero vector for this operation.")


def add(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    _check_same_dim(a, b)
    return a + b


def subtract(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    _check_same_dim(a, b)
    return a - b


def scalar_multiply(k: float, a: np.ndarray) -> np.ndarray:
    return k * a


def dot_product(a: np.ndarray, b: np.ndarray) -> float:
    _check_same_dim(a, b)
    return float(np.dot(a, b))


def cross_product(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if a.size != 3 or b.size != 3:
        raise ValueError("The cross product is only defined for 3D vectors.")
    return np.cross(a, b)


def magnitude(a: np.ndarray) -> float:
    return float(np.linalg.norm(a))


def unit_vector(a: np.ndarray) -> np.ndarray:
    _check_nonzero(a, "A")
    return a / np.linalg.norm(a)


def angle_between(a: np.ndarray, b: np.ndarray) -> float:
    """Angle between two vectors in degrees (0 to 180)."""
    _check_same_dim(a, b)
    _check_nonzero(a, "A")
    _check_nonzero(b, "B")
    cos_theta = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    cos_theta = float(np.clip(cos_theta, -1.0, 1.0))
    return float(np.degrees(np.arccos(cos_theta)))


def scalar_projection(a: np.ndarray, b: np.ndarray) -> float:
    """Length of the projection of A onto B (signed)."""
    _check_same_dim(a, b)
    _check_nonzero(b, "B")
    return float(np.dot(a, b) / np.linalg.norm(b))


def projection(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Vector projection of A onto B."""
    _check_same_dim(a, b)
    _check_nonzero(b, "B")
    return (np.dot(a, b) / np.dot(b, b)) * b


def arc_points(a: np.ndarray, b: np.ndarray, radius: float, n: int = 40):
    """Points of an arc marking the angle between A and B (spherical interpolation)."""
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na < EPS or nb < EPS:
        return None
    ua, ub = a / na, b / nb
    theta = float(np.arccos(np.clip(np.dot(ua, ub), -1.0, 1.0)))
    if np.sin(theta) < 1e-9:
        return None
    t = np.linspace(0.0, 1.0, n)
    w1 = np.sin((1 - t) * theta) / np.sin(theta)
    w2 = np.sin(t * theta) / np.sin(theta)
    return radius * (w1[:, None] * ua + w2[:, None] * ub)


# ---------- display formatting ----------

def fmt_number(x: float, digits: int = 4) -> str:
    x = round(float(x), digits) + 0.0  # + 0.0 turns -0.0 into 0.0
    return f"{x:g}"


def fmt_vector(v: np.ndarray) -> str:
    return "(" + ", ".join(fmt_number(x) for x in v) + ")"


def vector_latex(v: np.ndarray) -> str:
    return r"\begin{pmatrix}" + r"\\".join(fmt_number(x) for x in v) + r"\end{pmatrix}"


def term(x: float) -> str:
    s = fmt_number(x)
    return f"({s})" if x < 0 else s
