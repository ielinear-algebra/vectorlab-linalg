import numpy as np
import streamlit as st

import plots
import transformations as tf
import vector_ops as vo
from plots import AMBER, ROSE, SKY, TEAL, VIOLET

st.set_page_config(
    page_title="VectorLab | Linear Algebra",
    page_icon=":material/function:",
    layout="wide",
)

MENU_VECTOR = "Vector Operations and Visualization"
MENU_TRANSFORM = "Geometric Transformations"

OP_ADD = "Vector Addition"
OP_SUB = "Vector Subtraction"
OP_SCALAR = "Scalar Multiplication"
OP_DOT = "Dot Product"
OP_CROSS = "Cross Product"
OP_MAG = "Vector Magnitude"
OP_ANGLE = "Angle Between Two Vectors"
OP_PROJ = "Vector Projection"
VECTOR_OPS = [OP_ADD, OP_SUB, OP_SCALAR, OP_DOT, OP_CROSS, OP_MAG, OP_ANGLE, OP_PROJ]
ONE_VECTOR_OPS = {OP_SCALAR, OP_MAG}

DEFAULT_A = [3.0, 2.0, 1.0]
DEFAULT_B = [1.0, 4.0, 2.0]


# vectors

def vector_input(label: str, defaults: list, dim: int) -> np.ndarray:
    st.markdown(f"**Vector {label}**")
    values = []
    for i, col in enumerate(st.columns(dim)):
        axis = "xyz"[i]
        values.append(col.number_input(
            f"{label}{axis}", value=defaults[i], step=0.5, format="%.2f", key=f"{label}_{axis}",
        ))
    return vo.to_array(values)


def componentwise(a, b, sign: str) -> str:
    return "(" + ", ".join(f"{vo.fmt_number(x)} {sign} {vo.term(y)}" for x, y in zip(a, b)) + ")"


def calc_add(a, b, k):
    r = vo.add(a, b)
    return {
        "title": OP_ADD,
        "latex": rf"\vec{{A}}+\vec{{B}}={vo.vector_latex(a)}+{vo.vector_latex(b)}={vo.vector_latex(r)}",
        "steps": f"A + B = {componentwise(a, b, '+')} = {vo.fmt_vector(r)}",
        "summary": [("A + B", vo.fmt_vector(r))],
        "arrows": [plots.arrow(a, "A", SKY), plots.arrow(b, "B", AMBER), plots.arrow(r, "A + B", TEAL)],
        "lines": [plots.line([a, r], "B from the tip of A", AMBER), plots.line([b, r], "A from the tip of B", SKY)],
    }


def calc_sub(a, b, k):
    r = vo.subtract(a, b)
    return {
        "title": OP_SUB,
        "latex": rf"\vec{{A}}-\vec{{B}}={vo.vector_latex(a)}-{vo.vector_latex(b)}={vo.vector_latex(r)}",
        "steps": f"A - B = {componentwise(a, b, '-')} = {vo.fmt_vector(r)}",
        "summary": [("A - B", vo.fmt_vector(r))],
        "arrows": [plots.arrow(a, "A", SKY), plots.arrow(b, "B", AMBER), plots.arrow(r, "A - B", TEAL)],
        "lines": [plots.line([b, a], "A - B from the tip of B to the tip of A", TEAL)],
    }


def calc_scalar(a, b, k):
    r = vo.scalar_multiply(k, a)
    kk = vo.fmt_number(k)
    return {
        "title": OP_SCALAR,
        "latex": rf"{kk}\,\vec{{A}}={kk}{vo.vector_latex(a)}={vo.vector_latex(r)}",
        "steps": f"k * A = ({', '.join(f'{vo.term(k)} * {vo.term(x)}' for x in a)}) = {vo.fmt_vector(r)}",
        "summary": [("k * A", vo.fmt_vector(r))],
        "arrows": [plots.arrow(a, "A", SKY), plots.arrow(r, f"{kk} * A", TEAL)],
        "lines": [],
    }


def calc_dot(a, b, k):
    d = vo.dot_product(a, b)
    products = " + ".join(f"{vo.term(x)}*{vo.term(y)}" for x, y in zip(a, b))
    if abs(d) < 1e-9:
        relation = "Perpendicular (90 degree angle)"
    elif d > 0:
        relation = "Same direction (acute angle)"
    else:
        relation = "Opposite directions (obtuse angle)"
    arrows = [plots.arrow(a, "A", SKY), plots.arrow(b, "B", AMBER)]
    lines = []
    try:
        p = vo.projection(a, b)
        arrows.append(plots.arrow(p, "Projection of A onto B", ROSE))
        lines.append(plots.line([a, p], "Perpendicular line to B", ROSE))
    except ValueError:
        pass
    return {
        "title": OP_DOT,
        "latex": rf"\vec{{A}}\cdot\vec{{B}}=\sum A_iB_i={vo.fmt_number(d)}",
        "steps": f"A . B = {products} = {vo.fmt_number(d)}",
        "summary": [("A . B", vo.fmt_number(d)), ("Relationship", relation)],
        "arrows": arrows,
        "lines": lines,
    }


def calc_cross(a, b, k):
    r = vo.cross_product(a, b)
    area = vo.magnitude(r)
    ax, ay, az = a
    bx, by, bz = b
    steps = (
        f"i: {vo.term(ay)}*{vo.term(bz)} - {vo.term(az)}*{vo.term(by)}\n"
        f"j: {vo.term(az)}*{vo.term(bx)} - {vo.term(ax)}*{vo.term(bz)}\n"
        f"k: {vo.term(ax)}*{vo.term(by)} - {vo.term(ay)}*{vo.term(bx)}\n"
        f"A x B = {vo.fmt_vector(r)}"
    )
    out = {
        "title": OP_CROSS,
        "latex": (
            r"\vec{A}\times\vec{B}=\begin{vmatrix}\hat{i}&\hat{j}&\hat{k}\\"
            + rf"{vo.fmt_number(ax)}&{vo.fmt_number(ay)}&{vo.fmt_number(az)}\\"
            + rf"{vo.fmt_number(bx)}&{vo.fmt_number(by)}&{vo.fmt_number(bz)}\end{{vmatrix}}={vo.vector_latex(r)}"
        ),
        "steps": steps,
        "summary": [
            ("A x B", vo.fmt_vector(r)),
            ("|A x B| (parallelogram area)", vo.fmt_number(area)),
            ("(A x B) . A", vo.fmt_number(np.dot(r, a))),
            ("(A x B) . B", vo.fmt_number(np.dot(r, b))),
        ],
        "arrows": [plots.arrow(a, "A", SKY), plots.arrow(b, "B", AMBER), plots.arrow(r, "A x B", TEAL)],
        "lines": [],
        "mesh": plots.parallelogram(a, b),
    }
    if area < 1e-9:
        out["warning"] = "Both vectors are parallel, so the cross product is the zero vector."
    return out


def calc_mag(a, b, k):
    m = vo.magnitude(a)
    squares = " + ".join(f"{vo.term(x)}^2" for x in a)
    sq_sum = float(np.sum(a ** 2))
    arrows = [plots.arrow(a, "A", SKY)]
    summary = [("|A|", vo.fmt_number(m))]
    path = [np.zeros_like(a)]
    for i in range(len(a)):
        nxt = path[-1].copy()
        nxt[i] = a[i]
        path.append(nxt)
    lines = [plots.line(path, "Vector components", VIOLET)]
    try:
        u = vo.unit_vector(a)
        arrows.append(plots.arrow(u, "Unit vector", TEAL))
        summary.append(("Unit vector", vo.fmt_vector(u)))
    except ValueError:
        pass
    return {
        "title": OP_MAG,
        "latex": rf"|\vec{{A}}|=\sqrt{{{'+'.join(f'{vo.term(x)}^2' for x in a)}}}=\sqrt{{{vo.fmt_number(sq_sum)}}}={vo.fmt_number(m)}",
        "steps": f"|A| = sqrt({squares}) = sqrt({vo.fmt_number(sq_sum)}) = {vo.fmt_number(m)}",
        "summary": summary,
        "arrows": arrows,
        "lines": lines,
    }


def calc_angle(a, b, k):
    theta = vo.angle_between(a, b)
    d = vo.dot_product(a, b)
    na, nb = vo.magnitude(a), vo.magnitude(b)
    arc = vo.arc_points(a, b, 0.35 * min(na, nb))
    lines = [plots.line(arc, f"Angle = {vo.fmt_number(theta, 2)} degrees", ROSE, dash="solid", width=3)] if arc is not None else []
    return {
        "title": OP_ANGLE,
        "latex": (
            r"\theta=\arccos\left(\frac{\vec{A}\cdot\vec{B}}{|\vec{A}||\vec{B}|}\right)"
            rf"=\arccos\left(\frac{{{vo.fmt_number(d)}}}{{{vo.fmt_number(na)}\cdot{vo.fmt_number(nb)}}}\right)"
            rf"={vo.fmt_number(theta, 2)}^\circ"
        ),
        "steps": f"cos(theta) = {vo.fmt_number(d)} / ({vo.fmt_number(na)} * {vo.fmt_number(nb)}) = {vo.fmt_number(d / (na * nb))}",
        "summary": [
            ("Angle (degrees)", vo.fmt_number(theta, 2)),
            ("Angle (radians)", vo.fmt_number(np.radians(theta))),
            ("cos(theta)", vo.fmt_number(d / (na * nb))),
        ],
        "arrows": [plots.arrow(a, "A", SKY), plots.arrow(b, "B", AMBER)],
        "lines": lines,
    }


def calc_proj(a, b, k):
    p = vo.projection(a, b)
    d = vo.dot_product(a, b)
    bb = vo.dot_product(b, b)
    comp = vo.scalar_projection(a, b)
    return {
        "title": OP_PROJ,
        "latex": (
            r"\mathrm{proj}_{\vec{B}}\vec{A}=\frac{\vec{A}\cdot\vec{B}}{\vec{B}\cdot\vec{B}}\,\vec{B}"
            rf"=\frac{{{vo.fmt_number(d)}}}{{{vo.fmt_number(bb)}}}{vo.vector_latex(b)}={vo.vector_latex(p)}"
        ),
        "steps": f"proj_B(A) = ({vo.fmt_number(d)} / {vo.fmt_number(bb)}) * B = {vo.fmt_vector(p)}",
        "summary": [("proj_B(A)", vo.fmt_vector(p)), ("Scalar projection", vo.fmt_number(comp))],
        "arrows": [plots.arrow(a, "A", SKY), plots.arrow(b, "B", AMBER), plots.arrow(p, "Projection of A onto B", TEAL)],
        "lines": [plots.line([a, p], "Perpendicular line to B", ROSE)],
    }


CALCULATORS = {
    OP_ADD: calc_add,
    OP_SUB: calc_sub,
    OP_SCALAR: calc_scalar,
    OP_DOT: calc_dot,
    OP_CROSS: calc_cross,
    OP_MAG: calc_mag,
    OP_ANGLE: calc_angle,
    OP_PROJ: calc_proj,
}


def page_vectors() -> None:
    op = st.sidebar.selectbox("Operation", VECTOR_OPS)
    is_cross = op == OP_CROSS
    use_3d = st.sidebar.toggle("3D mode", value=False, disabled=is_cross)
    if is_cross:
        st.sidebar.caption("The cross product always uses 3D vectors.")
    dim = 3 if (is_cross or use_3d) else 2

    st.sidebar.divider()
    summary_slot = st.sidebar.container()

    st.title(op)
    left, right = st.columns([2, 3], gap="large")

    with left:
        a = vector_input("A", DEFAULT_A, dim)
        b = None
        k = 1.0
        if op not in ONE_VECTOR_OPS:
            b = vector_input("B", DEFAULT_B, dim)
        if op == OP_SCALAR:
            k = st.number_input("Scalar k", value=2.0, step=0.5, format="%.2f")

        result = None
        error = None
        try:
            result = CALCULATORS[op](a, b, k)
        except ValueError as exc:
            error = str(exc)
        except Exception:
            error = "An error occurred while calculating. Please check the vector inputs."

        if error:
            st.error(error)
        else:
            if result.get("warning"):
                st.warning(result["warning"])
            st.markdown("**Formula**")
            st.latex(result["latex"])
            st.markdown("**Calculation Steps**")
            st.code(result["steps"], language=None)

    with right:
        if result:
            fig = plots.build_figure(dim, result["arrows"], result["lines"], result.get("mesh"))
        else:
            fallback = [plots.arrow(a, "A", SKY)] + ([plots.arrow(b, "B", AMBER)] if b is not None else [])
            fig = plots.build_figure(dim, fallback)
        st.plotly_chart(fig, width="stretch")
        if dim == 3:
            st.caption("The 3D graph can be rotated by dragging, zoomed by scrolling, and hovered to view coordinates.")

    with summary_slot:
        st.subheader("Result Summary")
        if result:
            st.caption(result["title"])
            for label, value in result["summary"]:
                st.caption(label)
                st.code(value, language=None)
        else:
            st.caption("No result yet.")


# transformations

def page_transform() -> None:
    st.title(MENU_TRANSFORM)
    st.caption("Upload an image, choose a transformation, and adjust its parameters. The result is calculated using 3 x 3 matrix multiplication.")

    uploaded = st.sidebar.file_uploader("Upload image", type=["png", "jpg", "jpeg", "webp"])
    kind = st.sidebar.selectbox("Transformation type", tf.KINDS)
    show_frame = st.sidebar.checkbox("Show original image frame", value=True)
    if uploaded is None:
        st.sidebar.caption("No image uploaded. Using the sample image.")

    try:
        img = tf.load_image(uploaded) if uploaded is not None else tf.sample_image_array()
    except Exception:
        st.error("The image could not be read. Try another PNG or JPG file.")
        return

    left, right = st.columns([2, 5], gap="large")

    with left:
        st.subheader("Parameters")
        params = {}
        cards = []
        if kind == tf.ROTATION:
            theta = st.slider("Rotation angle (degrees, counterclockwise)", -360, 360, 45, 1)
            params = {"theta": theta}
            cards = [("Angle", f"{theta} deg")]
        elif kind == tf.SCALING:
            sx = st.slider("Scale factor x", 0.1, 3.0, 1.5, 0.1)
            sy = st.slider("Scale factor y", 0.1, 3.0, 1.5, 0.1)
            params = {"sx": sx, "sy": sy}
            cards = [("Scale x", f"{sx:.1f}"), ("Scale y", f"{sy:.1f}")]
        elif kind == tf.REFLECTION:
            axis = st.radio("Reflect across", tf.REFLECTIONS)
            params = {"axis": axis}
            cards = [("Across", axis)]
        elif kind == tf.SHEARING:
            direction = st.radio("Shear direction", tf.SHEARS, horizontal=True)
            kf = st.slider("Shear factor (k)", -2.0, 2.0, 0.5, 0.1)
            params = {"direction": direction, "k": kf}
            cards = [("Direction", direction), ("k", f"{kf:.1f}")]
        elif kind == tf.TRANSLATION:
            tx = st.slider("Horizontal translation tx (pixels, positive to the right)", -300, 300, 100, 5)
            ty = st.slider("Vertical translation ty (pixels, positive upward)", -300, 300, 50, 5)
            params = {"tx": tx, "ty": ty}
            cards = [("tx", f"{tx} px"), ("ty", f"{ty} px")]

        for col, (label, value) in zip(st.columns(len(cards)), cards):
            col.metric(label, value)

        m = tf.build_matrix(kind, **params)
        st.markdown("**Transformation matrix (3 x 3, homogeneous coordinates)**")
        st.latex("M=" + tf.symbolic_latex(kind, m, **params))
        st.latex("M=" + tf.matrix_latex(m))
        st.caption(
            "Result point = M x source point. Calculations use Cartesian coordinates "
            "with the origin at the image center and the y-axis pointing upward."
        )

    with right:
        h, w = img.shape[:2]
        try:
            out = tf.apply_to_image(img, m, show_frame)
        except ValueError as exc:
            st.error(str(exc))
            return
        oh, ow = out.shape[:2]
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Original image**")
            st.image(img)
            st.caption(f"{w} x {h} pixels")
        with c2:
            st.markdown("**Transformation result**")
            st.image(out)
            st.caption(f"Canvas {ow} x {oh} pixels, enlarged automatically to avoid cropping")


# main

st.sidebar.title("VectorLab")
st.sidebar.caption("Vector and geometric transformation visualization")
menu = st.sidebar.radio("Menu", [MENU_VECTOR, MENU_TRANSFORM])
st.sidebar.divider()

if menu == MENU_VECTOR:
    page_vectors()
else:
    page_transform()
