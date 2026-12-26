import numpy as np
import streamlit as st

import plots
import transformations as tf
import ui
import vector_ops as vo
from plots import AMBER, PURPLE, BLUE, ACCENT, GREEN

MENU_VECTOR = "Vector Operations"
MENU_TRANSFORM = "Geometric Transformations"

OP_ADD = "Vector addition"
OP_SUB = "Vector subtraction"
OP_SCALAR = "Scalar multiplication"
OP_DOT = "Dot product"
OP_CROSS = "Cross product"
OP_MAG = "Vector magnitude"
OP_ANGLE = "Angle between two vectors"
OP_PROJ = "Vector projection"
VECTOR_OPS = [OP_ADD, OP_SUB, OP_SCALAR, OP_DOT, OP_CROSS, OP_MAG, OP_ANGLE, OP_PROJ]
ONE_VECTOR_OPS = {OP_SCALAR, OP_MAG}

OP_INFO = {
    OP_ADD: "Adds two vectors component by component. On the graph, slide B so it starts at the tip of A. "
            "The result points to where B ends.",
    OP_SUB: "Subtracts B from A component by component. The result is the arrow that goes from the tip of B "
            "to the tip of A.",
    OP_SCALAR: "Stretches or shrinks a vector by a factor k. A negative k flips its direction, "
               "and k = 0 collapses it to the zero vector.",
    OP_DOT: "Multiplies matching components and sums them into one number. "
            "It tells you how much two vectors point the same way.",
    OP_CROSS: "Produces a 3D vector perpendicular to both inputs. Its length equals the area of the "
              "parallelogram the two vectors span.",
    OP_MAG: "The length of a vector, from the Pythagorean theorem. "
            "The unit vector points the same way with length 1.",
    OP_ANGLE: "The angle between two vectors, from 0 to 180 degrees, computed from their dot product and lengths.",
    OP_PROJ: "The shadow of A cast onto the line of B. The dashed line shows the perpendicular drop "
             "from the tip of A.",
}

DEFAULT_A = [3.0, 2.0, 1.0]
DEFAULT_B = [1.0, 4.0, 2.0]


# ---------------------------------------------------------------- vectors

def vector_input(label: str, defaults: list, dim: int) -> np.ndarray:
    st.markdown(f"**Vector {label}**")
    values = []
    for i, col in enumerate(st.columns(dim)):
        axis = "xyz"[i]
        values.append(col.number_input(
            f"{label}{axis}", value=defaults[i], step=0.5, format="%g", key=f"{label}_{axis}",
        ))
    return vo.to_array(values)


def componentwise(a, b, sign: str) -> str:
    return "(" + ", ".join(f"{vo.fmt_number(x)} {sign} {vo.term(y)}" for x, y in zip(a, b)) + ")"


def right_angle_marker(a, p):
    """Small square at the foot of the perpendicular from the tip of A to its projection p."""
    if np.linalg.norm(p) < 1e-9 or np.linalg.norm(a - p) < 1e-9:
        return []
    size = 0.08 * max(np.linalg.norm(a), 1e-9)
    pts = plots.right_angle(p, -p, a - p, size)
    return [] if pts is None else [plots.line(pts, "", PURPLE, "solid", 2)]


def calc_add(a, b, k):
    r = vo.add(a, b)
    return {
        "latex": [r"\vec{A}+\vec{B}=" + vo.vector_latex(a) + "+" + vo.vector_latex(b) + "=" + vo.vector_latex(r)],
        "steps": "A + B = " + componentwise(a, b, "+") + " = " + vo.fmt_vector(r),
        "summary": [("A + B", vo.fmt_vector(r))],
        "arrows": [plots.arrow(a, "A", BLUE), plots.arrow(b, "B", AMBER), plots.arrow(r, "A + B", ACCENT)],
        "lines": [plots.line([a, r], "B placed at tip of A", AMBER), plots.line([b, r], "A placed at tip of B", BLUE)],
    }


def calc_sub(a, b, k):
    r = vo.subtract(a, b)
    return {
        "latex": [r"\vec{A}-\vec{B}=" + vo.vector_latex(a) + "-" + vo.vector_latex(b) + "=" + vo.vector_latex(r)],
        "steps": "A - B = " + componentwise(a, b, "-") + " = " + vo.fmt_vector(r),
        "summary": [("A - B", vo.fmt_vector(r))],
        "arrows": [plots.arrow(a, "A", BLUE), plots.arrow(b, "B", AMBER), plots.arrow(r, "A - B", ACCENT)],
        "lines": [plots.line([b, a], "A - B drawn from tip of B to tip of A", ACCENT)],
    }


def calc_scalar(a, b, k):
    r = vo.scalar_multiply(k, a)
    kk = vo.fmt_number(k)
    parts = ", ".join(vo.term(k) + " * " + vo.term(x) for x in a)
    return {
        "latex": [kk + r"\,\vec{A}=" + kk + vo.vector_latex(a) + "=" + vo.vector_latex(r)],
        "steps": "k * A = (" + parts + ") = " + vo.fmt_vector(r),
        "summary": [("k * A", vo.fmt_vector(r))],
        "arrows": [plots.arrow(a, "A", BLUE), plots.arrow(r, kk + " * A", ACCENT)],
        "lines": [],
    }


def calc_dot(a, b, k):
    d = vo.dot_product(a, b)
    products = " + ".join(vo.term(x) + "*" + vo.term(y) for x, y in zip(a, b))
    if abs(d) < 1e-9:
        relation = "Perpendicular"
    elif d > 0:
        relation = "Same direction"
    else:
        relation = "Opposite direction"
    arrows = [plots.arrow(a, "A", BLUE), plots.arrow(b, "B", AMBER)]
    lines = []
    try:
        p = vo.projection(a, b)
        arrows.append(plots.arrow(p, "Projection of A onto B", PURPLE, label="proj"))
        lines.append(plots.line([a, p], "Perpendicular drop onto B", PURPLE))
        lines += right_angle_marker(a, p)
    except ValueError:
        pass
    return {
        "latex": [r"\vec{A}\cdot\vec{B}=\sum A_iB_i=" + vo.fmt_number(d)],
        "steps": "A . B = " + products + " = " + vo.fmt_number(d),
        "summary": [("A . B", vo.fmt_number(d)), ("Relationship", relation)],
        "arrows": arrows,
        "lines": lines,
    }


def calc_cross(a, b, k):
    r = vo.cross_product(a, b)
    area = vo.magnitude(r)
    ax, ay, az = a
    bx, by, bz = b
    steps = "\n".join([
        "i: " + vo.term(ay) + "*" + vo.term(bz) + " - " + vo.term(az) + "*" + vo.term(by),
        "j: " + vo.term(az) + "*" + vo.term(bx) + " - " + vo.term(ax) + "*" + vo.term(bz),
        "k: " + vo.term(ax) + "*" + vo.term(by) + " - " + vo.term(ay) + "*" + vo.term(bx),
        "A x B = " + vo.fmt_vector(r),
    ])
    row_a = "&".join(vo.fmt_number(x) for x in a)
    row_b = "&".join(vo.fmt_number(x) for x in b)
    out = {
        "latex": [
            r"\vec{A}\times\vec{B}=\begin{vmatrix}\hat{i}&\hat{j}&\hat{k}\\" + row_a + r"\\" + row_b + r"\end{vmatrix}",
            r"\vec{A}\times\vec{B}=" + vo.vector_latex(r),
        ],
        "steps": steps,
        "summary": [
            ("A x B", vo.fmt_vector(r)),
            ("Parallelogram area |A x B|", vo.fmt_number(area)),
            ("(A x B) . A", vo.fmt_number(np.dot(r, a))),
            ("(A x B) . B", vo.fmt_number(np.dot(r, b))),
        ],
        "arrows": [plots.arrow(a, "A", BLUE), plots.arrow(b, "B", AMBER), plots.arrow(r, "A x B", ACCENT)],
        "lines": [],
        "mesh": plots.parallelogram(a, b),
    }
    if area >= 1e-9:
        size = 0.1 * min(vo.magnitude(a), vo.magnitude(b), area)
        for vec in (a, b):
            pts = plots.right_angle(np.zeros(3), vec, r, size)
            if pts is not None:
                out["lines"].append(plots.line(pts, "", PURPLE, "solid", 2))
    if area < 1e-9:
        out["warning"] = "The vectors are parallel, so the cross product is the zero vector."
    return out


def calc_mag(a, b, k):
    m = vo.magnitude(a)
    sq_sum = float(np.sum(a ** 2))
    squares = " + ".join(vo.term(x) + "^2" for x in a)
    arrows = [plots.arrow(a, "A", BLUE)]
    summary = [("|A|", vo.fmt_number(m))]
    path = [np.zeros_like(a)]
    for i in range(len(a)):
        nxt = path[-1].copy()
        nxt[i] = a[i]
        path.append(nxt)
    lines = [plots.line(path, "Components of A", GREEN)]
    try:
        u = vo.unit_vector(a)
        arrows.append(plots.arrow(u, "Unit vector", ACCENT, label="unit"))
        summary.append(("Unit vector", vo.fmt_vector(u)))
    except ValueError:
        pass
    return {
        "latex": [r"|\vec{A}|=\sqrt{" + "+".join(vo.term(x) + "^2" for x in a) + r"}=\sqrt{"
                  + vo.fmt_number(sq_sum) + "}=" + vo.fmt_number(m)],
        "steps": "|A| = sqrt(" + squares + ") = sqrt(" + vo.fmt_number(sq_sum) + ") = " + vo.fmt_number(m),
        "summary": summary,
        "arrows": arrows,
        "lines": lines,
    }


def calc_angle(a, b, k):
    theta = vo.angle_between(a, b)
    d = vo.dot_product(a, b)
    na, nb = vo.magnitude(a), vo.magnitude(b)
    cos_t = d / (na * nb)
    arc = vo.arc_points(a, b, 0.35 * min(na, nb))
    lines = []
    if arc is not None:
        lines.append(plots.line(arc, "Angle = " + vo.fmt_number(theta, 2) + " degrees", PURPLE, dash="solid", width=3))
    return {
        "latex": [
            r"\theta=\arccos\left(\frac{\vec{A}\cdot\vec{B}}{|\vec{A}||\vec{B}|}\right)",
            r"\theta=\arccos\left(\frac{" + vo.fmt_number(d) + "}{" + vo.fmt_number(na) + r"\cdot " + vo.fmt_number(nb)
            + r"}\right)=" + vo.fmt_number(theta, 2) + r"^\circ",
        ],
        "steps": ("cos(theta) = " + vo.fmt_number(d) + " / (" + vo.fmt_number(na) + " * " + vo.fmt_number(nb)
                  + ") = " + vo.fmt_number(cos_t)),
        "summary": [
            ("Angle (degrees)", vo.fmt_number(theta, 2)),
            ("Angle (radians)", vo.fmt_number(np.radians(theta))),
            ("cos(theta)", vo.fmt_number(cos_t)),
        ],
        "arrows": [plots.arrow(a, "A", BLUE), plots.arrow(b, "B", AMBER)],
        "lines": lines,
    }


def calc_proj(a, b, k):
    p = vo.projection(a, b)
    d = vo.dot_product(a, b)
    bb = vo.dot_product(b, b)
    comp = vo.scalar_projection(a, b)
    return {
        "latex": [
            r"\mathrm{proj}_{\vec{B}}\vec{A}=\frac{\vec{A}\cdot\vec{B}}{\vec{B}\cdot\vec{B}}\,\vec{B}",
            r"\mathrm{proj}_{\vec{B}}\vec{A}=\frac{" + vo.fmt_number(d) + "}{" + vo.fmt_number(bb) + "}"
            + vo.vector_latex(b) + "=" + vo.vector_latex(p),
        ],
        "steps": ("proj_B(A) = (" + vo.fmt_number(d) + " / " + vo.fmt_number(bb) + ") * B = " + vo.fmt_vector(p)),
        "summary": [("proj_B(A)", vo.fmt_vector(p)), ("Scalar projection", vo.fmt_number(comp))],
        "arrows": [plots.arrow(a, "A", BLUE), plots.arrow(b, "B", AMBER),
                   plots.arrow(p, "Projection of A onto B", ACCENT, label="proj")],
        "lines": [plots.line([a, p], "Perpendicular drop onto B", PURPLE)] + right_angle_marker(a, p),
    }


CALCULATORS = {
    OP_ADD: calc_add, OP_SUB: calc_sub, OP_SCALAR: calc_scalar, OP_DOT: calc_dot,
    OP_CROSS: calc_cross, OP_MAG: calc_mag, OP_ANGLE: calc_angle, OP_PROJ: calc_proj,
}


def page_vectors() -> None:
    ui.brand()
    ui.side_label("Operation")
    op = st.sidebar.selectbox("Operation", VECTOR_OPS, label_visibility="collapsed")
    is_cross = op == OP_CROSS
    use_3d = st.sidebar.toggle("3D mode", value=False, disabled=is_cross)
    if is_cross:
        st.sidebar.caption("The cross product always uses 3D vectors.")
    dim = 3 if (is_cross or use_3d) else 2

    ui.side_label("Result")
    summary_slot = st.sidebar.container()

    ui.hero("Vector operations", op, OP_INFO[op])
    left, right = st.columns([5, 6], gap="large")

    with left:
        with st.container(key="card-inputs"):
            ui.card_title("Inputs")
            a = vector_input("A", DEFAULT_A, dim)
            b = None
            k = 1.0
            if op not in ONE_VECTOR_OPS:
                b = vector_input("B", DEFAULT_B, dim)
            if op == OP_SCALAR:
                k = st.number_input("Scalar k", value=2.0, step=0.5, format="%g")

        result = None
        error = None
        try:
            result = CALCULATORS[op](a, b, k)
        except ValueError as exc:
            error = str(exc)
        except Exception:
            error = "Something went wrong while calculating. Please check the vector inputs."

        if error:
            st.error(error)
        else:
            if result.get("warning"):
                st.warning(result["warning"])
            with st.container(key="card-formula"):
                ui.card_title("Formula")
                for line in result["latex"]:
                    st.latex(line)
            with st.container(key="card-steps"):
                ui.card_title("Step by step")
                ui.steps_card(result["steps"])

    with right:
        with st.container(key="card-plot"):
            ui.card_title("Visualization")
            if result:
                fig = plots.build_figure(dim, result["arrows"], result["lines"], result.get("mesh"))
            else:
                fallback = [plots.arrow(a, "A", BLUE)] + ([plots.arrow(b, "B", AMBER)] if b is not None else [])
                fig = plots.build_figure(dim, fallback)
            st.plotly_chart(fig, width="stretch", config=plots.PLOT_CONFIG)
            if dim == 3:
                ui.chip("Drag to rotate, scroll to zoom, hover to read coordinates")

    with summary_slot:
        if result:
            for i, (label, value) in enumerate(result["summary"]):
                ui.result_card(label, value, primary=(i == 0), sidebar=False)
        else:
            st.caption("No result yet.")


# ---------------------------------------------------------- transformations

def page_transform() -> None:
    ui.hero(
        "Geometric transformations",
        MENU_TRANSFORM,
        "Upload an image, choose a transformation and adjust its parameters in the sidebar. The result is "
        "computed by multiplying every pixel position by a 3 x 3 matrix.",
    )
    sb = st.sidebar
    ui.brand()

    ui.side_label("Image")
    uploaded = sb.file_uploader("Upload an image", type=["png", "jpg", "jpeg", "webp"], label_visibility="collapsed")
    if uploaded is None:
        sb.caption("No image uploaded, using the sample image.")
    ui.side_label("Transformation")
    kind = sb.selectbox("Transformation", tf.KINDS, label_visibility="collapsed")

    ui.side_label("Parameters")
    params = {}
    cards = []
    if kind == tf.ROTATION:
        theta = sb.slider("Rotation angle (degrees, counterclockwise)", -360, 360, 45, 1)
        params = {"theta": theta}
        cards = [("Angle", f"{theta}°")]
    elif kind == tf.SCALING:
        sx = sb.slider("Scale factor x", 0.1, 3.0, 1.5, 0.1)
        sy = sb.slider("Scale factor y", 0.1, 3.0, 1.5, 0.1)
        params = {"sx": sx, "sy": sy}
        cards = [("Scale x", f"{sx:.1f}"), ("Scale y", f"{sy:.1f}")]
    elif kind == tf.REFLECTION:
        axis = sb.radio("Reflect across", tf.REFLECTIONS)
        params = {"axis": axis}
        cards = [("Across", axis)]
    elif kind == tf.SHEARING:
        direction = sb.radio("Shear direction", tf.SHEARS, horizontal=True)
        kf = sb.slider("Shear factor (k)", -2.0, 2.0, 0.5, 0.1)
        params = {"direction": direction, "k": kf}
        cards = [("Direction", direction), ("k", f"{kf:.1f}")]
    elif kind == tf.TRANSLATION:
        tx = sb.slider("Horizontal shift tx (pixels, positive = right)", -300, 300, 100, 5)
        ty = sb.slider("Vertical shift ty (pixels, positive = up)", -300, 300, 50, 5)
        params = {"tx": tx, "ty": ty}
        cards = [("tx", f"{tx} px"), ("ty", f"{ty} px")]
    show_frame = sb.checkbox("Show original frame", value=True)

    try:
        img = tf.load_image(uploaded) if uploaded is not None else tf.sample_image_array()
    except Exception:
        st.error("This image could not be read. Try a different PNG or JPG file.")
        return

    m = tf.build_matrix(kind, **params)
    h, w = img.shape[:2]
    try:
        out = tf.apply_to_image(img, m, show_frame)
    except ValueError as exc:
        st.error(str(exc))
        return
    oh, ow = out.shape[:2]

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(key="card-original"):
            ui.card_title("Original")
            st.image(img)
            ui.chip(f"{w} x {h} px")
    with c2:
        with st.container(key="card-result"):
            ui.card_title("Transformed")
            st.image(out)
            ui.chip(f"Canvas {ow} x {oh} px, expanded automatically so nothing is cut off")

    p1, p2 = st.columns([1, 2], gap="medium")
    with p1:
        with st.container(key="card-params"):
            ui.card_title("Current parameters")
            for label, value in cards:
                st.metric(label, value)
    with p2:
        with st.container(key="card-matrix"):
            ui.card_title("Transformation matrix (3 x 3, homogeneous)")
            st.caption("General form")
            st.latex("M=" + tf.symbolic_latex(kind, m, **params))
            st.caption("With your values")
            st.latex("M=" + tf.matrix_latex(m))
            st.caption(
                "New point = M x old point. Calculations use Cartesian coordinates with the origin at the "
                "image center and the y axis pointing up."
            )
