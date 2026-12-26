"""Builds the Home page (a full screen HTML document) and renders it in Streamlit."""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import streamlit as st
from PIL import Image, ImageDraw, ImageOps

import team as team_cfg

ROOT = Path(__file__).parent
PHOTO_DIR = ROOT / "Photo"
ASSET_DIR = ROOT / "assets"
VENDOR = ROOT / "vendor"
TEMPLATE = ROOT / "landing.html"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
PHOTO_SIZE = (560, 700)  # 4:5 portrait


def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("</script", "<\\/script")


def _signature(paths: list[Path]) -> tuple:
    return tuple((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in paths)


def _photo_files() -> list[Path]:
    if not PHOTO_DIR.is_dir():
        return []
    return sorted(p for p in PHOTO_DIR.iterdir() if p.suffix.lower() in IMAGE_EXT)


def _logo_file() -> Path | None:
    if not ASSET_DIR.is_dir():
        return None
    for p in sorted(ASSET_DIR.iterdir()):
        if "president" in p.stem.lower() and p.suffix.lower() in IMAGE_EXT | {".svg"}:
            return p
    return None


def _initials(name: str) -> str:
    parts = [w for w in name.split() if w]
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


def _placeholder(idx: int) -> str:
    """Neutral avatar shown when a photo is missing."""
    tones = [("#FFD9CC", "#FF4627"), ("#FBE3D6", "#DD0100"), ("#F3D7CB", "#181825")]
    bg, fg = tones[idx % len(tones)]
    img = Image.new("RGB", PHOTO_SIZE, bg)
    d = ImageDraw.Draw(img)
    w, h = PHOTO_SIZE
    d.ellipse((w * 0.5 - 120, h * 0.28, w * 0.5 + 120, h * 0.28 + 240), fill=fg)
    d.ellipse((w * 0.5 - 230, h * 0.62, w * 0.5 + 230, h * 0.62 + 520), fill=fg)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _photo_uri(path: Path) -> str:
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    img = ImageOps.fit(img, PHOTO_SIZE, method=Image.LANCZOS, centering=(0.5, 0.32))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _match_photos(files: list[Path]) -> list[Path | None]:
    """Pick a photo for each team member (explicit name, then name match, then folder order)."""
    result: list[Path | None] = [None] * len(team_cfg.TEAM)
    used: set[Path] = set()
    for i, person in enumerate(team_cfg.TEAM):
        wanted = person.get("photo")
        if wanted:
            hit = next((f for f in files if f.name.lower() == wanted.lower()), None)
            if hit:
                result[i] = hit
                used.add(hit)
    for i, person in enumerate(team_cfg.TEAM):
        if result[i] is not None:
            continue
        first = person["name"].split()[0].lower()
        hit = next((f for f in files if f not in used and (first in f.stem.lower() or person["nim"] in f.stem)), None)
        if hit:
            result[i] = hit
            used.add(hit)
    rest = [f for f in files if f not in used]
    for i in range(len(result)):
        if result[i] is None and rest:
            result[i] = rest.pop(0)
    return result


@st.cache_data(show_spinner=False)
def _build_payload(photo_sig: tuple, logo_sig: tuple) -> dict:
    files = _photo_files()
    matched = _match_photos(files)
    people = []
    for i, person in enumerate(team_cfg.TEAM):
        f = matched[i]
        uri = _photo_uri(f) if f else _placeholder(i)
        people.append({
            "name": person["name"],
            "first": person["name"].split()[0],
            "initials": _initials(person["name"]),
            "nim": person["nim"],
            "role": person.get("role", ""),
            "bio": person.get("bio", ""),
            "links": person.get("links", {}),
            "photo": uri,
            "hasPhoto": f is not None,
        })
    logo = _logo_file()
    logo_uri = None
    if logo is not None:
        ext = logo.suffix.lower().lstrip(".")
        mime = "image/svg+xml" if ext == "svg" else "image/" + ("jpeg" if ext == "jpg" else ext)
        logo_uri = f"data:{mime};base64," + _b64(logo)
    return {
        "project": team_cfg.PROJECT_NAME,
        "course": team_cfg.COURSE,
        "university": team_cfg.UNIVERSITY,
        "team": people,
        "logo": logo_uri,
    }


def build_html() -> str:
    payload = _build_payload(_signature(_photo_files()), _signature([p for p in [_logo_file()] if p]))
    fonts_css = (
        "@font-face{font-family:'Anton';src:url(data:font/woff2;base64," + _b64(VENDOR / "fonts/Anton-Regular.woff2")
        + ") format('woff2');font-weight:400;font-display:swap}"
        "@font-face{font-family:'Bricolage';src:url(data:font/woff2;base64," + _b64(VENDOR / "fonts/BricolageGrotesque.woff2")
        + ") format('woff2');font-weight:400 800;font-display:swap}"
    )
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("/*__FONTS__*/", fonts_css)
    html = html.replace("/*__LIB_GSAP__*/", _read(VENDOR / "gsap.min.js"))
    html = html.replace("/*__LIB_SCROLLTRIGGER__*/", _read(VENDOR / "ScrollTrigger.min.js"))
    html = html.replace("/*__LIB_TSPARTICLES__*/", _read(VENDOR / "tsparticles.slim.bundle.min.js"))
    data = json.dumps(payload).replace("</", "<\\/")
    return html.replace("__DATA__", data)


def render_home() -> None:
    st.markdown(
        "<style>html,body,.stApp,[data-testid='stMain']{overflow:hidden !important}"
        "[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']{display:none !important}"
        ".block-container,[data-testid='stMainBlockContainer']{padding:0 !important;max-width:100% !important}</style>",
        unsafe_allow_html=True,
    )
    html = build_html()
    if hasattr(st, "iframe"):
        st.iframe(html, height=10)
    else:  # older Streamlit versions
        import streamlit.components.v1 as components

        components.html(html, height=10)
