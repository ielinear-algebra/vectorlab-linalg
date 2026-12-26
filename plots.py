"""Plotly figure builders for 2D and 3D vectors."""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

EPS = 1e-12

BLUE = "#2F5BEA"
AMBER = "#F5A524"
ACCENT = "#E5301A"
PURPLE = "#7C3AED"
GREEN = "#0E9F8E"
FONT = "Inter, system-ui, sans-serif"
INK = "#181825"
MUTED = "#59575C"
GRID = "rgba(24,24,37,0.08)"
ZERO_LINE = "rgba(24,24,37,0.38)"

GRID_3D = "#E6DED4"
ZERO_3D = "#8E8578"

PLOT_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


def arrow(vec, name: str, color: str, tail=None, label: str | None = None) -> dict:
    vec = np.asarray(vec, dtype=float)
    tail = np.zeros_like(vec) if tail is None else np.asarray(tail, dtype=float)
    return {"vec": vec, "name": name, "color": color, "tail": tail, "label": name if label is None else label}


def line(points, name: str = "", color: str = "#94A3B8", dash: str = "dash", width: int = 2) -> dict:
    return {"points": np.asarray(points, dtype=float), "name": name, "color": color, "dash": dash, "width": width}


def right_angle(p, d1, d2, size: float):
    """Three points drawing a small right-angle square at p, between directions d1 and d2."""
    p, d1, d2 = (np.asarray(v, dtype=float) for v in (p, d1, d2))
    n1, n2 = np.linalg.norm(d1), np.linalg.norm(d2)
    if n1 < EPS or n2 < EPS:
        return None
    d1, d2 = d1 / n1 * size, d2 / n2 * size
    return np.array([p + d1, p + d1 + d2, p + d2])


def _tip_text(label: str, tip) -> str:
    coords = ", ".join(f"{float(v) + 0.0:.3g}" for v in tip)
    return f"{label} ({coords})" if label else f"({coords})"


def parallelogram(a, b) -> np.ndarray:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    return np.array([np.zeros_like(a), a, a + b, b])


# ---------- 2D ----------

def _add_arrow_2d(fig: go.Figure, ar: dict) -> None:
    tail, vec = ar["tail"], ar["vec"]
    tip = tail + vec
    color, name = ar["color"], ar["name"]
    fig.add_trace(
        go.Scatter(
            x=[tail[0], tip[0]], y=[tail[1], tip[1]],
            mode="lines+markers+text",
            line=dict(color=color, width=3),
            marker=dict(size=[0, 8], color=color, line=dict(width=0)),
            text=["", _tip_text(ar["label"], tip)], textposition="top center",
            textfont=dict(color=color, size=13, family=FONT),
            name=name,
            hovertemplate=name + "<br>tip: (%{x:.4g}, %{y:.4g})<extra></extra>",
        )
    )
    if np.linalg.norm(vec) > EPS:
        fig.add_annotation(
            x=tip[0], y=tip[1], ax=tail[0], ay=tail[1],
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=3, arrowsize=1.3, arrowwidth=3,
            arrowcolor=color, text="",
        )


# ---------- 3D ----------

def _cone_mesh(tip, direction, length, color, n: int = 20) -> go.Mesh3d:
    d = direction / np.linalg.norm(direction)
    helper = np.array([1.0, 0.0, 0.0]) if abs(d[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(d, helper)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    radius = 0.32 * length
    base_center = tip - d * length
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = base_center + radius * (np.outer(np.cos(ang), u) + np.outer(np.sin(ang), v))
    verts = np.vstack([ring, tip, base_center])
    idx = list(range(n))
    nxt = [(k + 1) % n for k in range(n)]
    return go.Mesh3d(
        x=verts[:, 0], y=verts[:, 1], z=verts[:, 2],
        i=idx + idx, j=nxt + nxt, k=[n] * n + [n + 1] * n,
        color=color, opacity=1.0, flatshading=True,
        lighting=dict(ambient=0.9, diffuse=0.4),
        hoverinfo="skip", showlegend=False,
    )


def _add_arrow_3d(fig: go.Figure, ar: dict, cone_len: float) -> None:
    tail, vec = ar["tail"], ar["vec"]
    tip = tail + vec
    color, name = ar["color"], ar["name"]
    fig.add_trace(
        go.Scatter3d(
            x=[tail[0], tip[0]], y=[tail[1], tip[1]], z=[tail[2], tip[2]],
            mode="lines+markers+text",
            line=dict(color=color, width=7),
            marker=dict(size=[0, 3], color=color),
            text=["", _tip_text(ar["label"], tip)], textposition="top center",
            textfont=dict(color=color, size=13, family=FONT),
            name=name,
            hovertemplate=name + "<br>tip: (%{x:.4g}, %{y:.4g}, %{z:.4g})<extra></extra>",
        )
    )
    norm = np.linalg.norm(vec)
    if norm > EPS:
        fig.add_trace(_cone_mesh(tip, vec, min(cone_len, 0.4 * norm), color))


# ---------- builder ----------

def build_figure(dim: int, arrows: list, lines: list | None = None, mesh: np.ndarray | None = None) -> go.Figure:
    lines = lines or []
    pts = [np.zeros(dim)]
    for ar in arrows:
        pts += [ar["tail"], ar["tail"] + ar["vec"]]
    for ln in lines:
        pts += list(ln["points"])
    if mesh is not None:
        pts += list(mesh)
    pts = np.vstack(pts)

    lo, hi = float(pts.min()), float(pts.max())
    span = max(hi - lo, 2.0)
    pad = 0.14 * span + 0.3
    rng = [lo - pad, hi + pad]

    fig = go.Figure()

    if dim == 2:
        for ar in arrows:
            _add_arrow_2d(fig, ar)
        for ln in lines:
            p = ln["points"]
            fig.add_trace(go.Scatter(
                x=p[:, 0], y=p[:, 1], mode="lines",
                line=dict(color=ln["color"], width=ln["width"], dash=ln["dash"]),
                name=ln["name"], showlegend=bool(ln["name"]), hoverinfo="skip",
            ))
        axis = dict(range=rng, gridcolor=GRID, zeroline=True, zerolinecolor=ZERO_LINE, zerolinewidth=1.5,
                    showline=False, tickfont=dict(size=11, color=MUTED))
        fig.update_xaxes(title=dict(text="x", font=dict(color=MUTED)), **axis)
        fig.update_yaxes(title=dict(text="y", font=dict(color=MUTED)), scaleanchor="x", scaleratio=1, **axis)
    else:
        cone_len = 0.09 * (rng[1] - rng[0])
        if mesh is not None:
            fig.add_trace(go.Mesh3d(
                x=mesh[:, 0], y=mesh[:, 1], z=mesh[:, 2],
                i=[0, 0], j=[1, 2], k=[2, 3],
                color=ACCENT, opacity=0.2, name="Parallelogram",
                showlegend=True, hoverinfo="skip",
            ))
        for ar in arrows:
            _add_arrow_3d(fig, ar, cone_len)
        for ln in lines:
            p = ln["points"]
            fig.add_trace(go.Scatter3d(
                x=p[:, 0], y=p[:, 1], z=p[:, 2], mode="lines",
                line=dict(color=ln["color"], width=max(ln["width"] + 1, 3), dash=ln["dash"]),
                name=ln["name"], showlegend=bool(ln["name"]), hoverinfo="skip",
            ))
        axis = dict(range=rng, gridcolor=GRID_3D, zerolinecolor=ZERO_3D, showbackground=False,
                    showspikes=False, nticks=6, tickfont=dict(size=10, color=MUTED))
        fig.update_layout(scene=dict(
            xaxis=dict(title="x", **axis),
            yaxis=dict(title="y", **axis),
            zaxis=dict(title="z", **axis),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.5, y=1.4, z=1.0), projection=dict(type="orthographic")),
        ))

    fig.update_layout(
        template="plotly_white",
        font=dict(family=FONT, color=INK),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=580,
        margin=dict(l=10, r=10, t=20, b=80),
        legend=dict(orientation="h", yanchor="top", y=-0.14 if dim == 2 else -0.02, xanchor="center", x=0.5,
                    bgcolor="rgba(0,0,0,0)", font=dict(size=12)),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#E6DED4", font=dict(family=FONT, size=12, color=INK)),
    )
    return fig
