# Vector Lab Linear Engineering

An interactive web app for the Linear Algebra final project at President University, built with Python and Streamlit.

## Pages

- **Home**: full screen landing page with an animated background, rotating team photos, a project overview, a live matrix demo and the team profiles. The navigation bar appears after scrolling past the first screen.
- **Vector Operations**: addition, subtraction, scalar multiplication, dot product, cross product, magnitude, angle between two vectors and vector projection. Every operation has a 2D or 3D Plotly graph, the formula and the calculation step by step. The cross product always uses 3D vectors.
- **Geometric Transformations**: upload an image, then rotate, scale, reflect, shear or translate it. The app shows the original image, the parameters, the 3 x 3 transformation matrix and the transformed image.

## Project structure

```
vectorlab-linalg/
├── app.py                 # entry point, top navigation
├── landing.py             # builds the Home page
├── landing.html           # Home page template (HTML, CSS, JavaScript)
├── team.py                # project name and team profiles (edit this)
├── tools.py               # Vector Operations and Geometric Transformations pages
├── vector_ops.py          # vector math
├── plots.py               # Plotly 2D and 3D figures
├── transformations.py     # transformation matrices and image warping
├── ui.py                  # styling for the tool pages
├── Photo/                 # team photos (jpg, png or webp)
├── assets/                # President University logo
├── vendor/                # tsParticles, GSAP and fonts (see vendor/SOURCES.md)
├── requirements.txt
└── .streamlit/config.toml # theme
```

## Team photos and logo

- Put the team photos in `Photo/`. Each photo is matched to a person by the first name or NIM in the file name (for example `ataya.jpg`). You can also set the exact file name in `team.py`. Without a match, photos are assigned in file name order.
- Put the logo in `assets/` with a file name that contains `president`, for example `assets/president_university_logo.png`.
- Role, bio and links for each person are filled in `team.py`.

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

1. Push all files, including `Photo/` and `assets/`, to a GitHub repository.
2. Open Streamlit Community Cloud, choose New app and connect the repository.
3. Set the main file path to `app.py` and deploy.

## Credits

Background particles: [tsParticles](https://github.com/tsparticles/tsparticles) (MIT). Motion: [GSAP](https://github.com/greensock/GSAP) (GreenSock standard no charge license). Fonts: Anton and Bricolage Grotesque from [google/fonts](https://github.com/google/fonts) (SIL Open Font License).
