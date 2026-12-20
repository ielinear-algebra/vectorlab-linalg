# VectorLab

An interactive web app for a Linear Algebra final project, built with Python and Streamlit.

## Features

**Vector Operations**
- Addition, subtraction, scalar multiplication, dot product, cross product, magnitude, angle between two vectors, and vector projection
- Interactive component input with 2D and 3D modes
- The cross product always uses 3D vectors and shows the parallelogram it spans
- Plotly graphs that can be rotated, zoomed and hovered
- Formula, step by step calculation and a result summary

**Geometric Transformations**
- Rotation, scaling, reflection, shearing and translation
- Upload your own image or use the built-in sample
- Shows the original image, the parameters, the 3 x 3 transformation matrix and the transformed image

## Project structure

```
vectorlab-linalg/
├── app.py                 # Streamlit interface and navigation
├── vector_ops.py          # vector math
├── plots.py               # Plotly 2D and 3D figures
├── transformations.py     # transformation matrices and image warping
├── ui.py                  # styling and HTML helpers
├── requirements.txt
└── .streamlit/config.toml # theme
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

## Deploy

1. Push all files to a GitHub repository.
2. Open Streamlit Community Cloud, choose New app and connect the repository.
3. Set the main file path to `app.py` and deploy.
