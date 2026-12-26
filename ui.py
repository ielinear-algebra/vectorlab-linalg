"""Styling and small HTML helpers for the tool pages (warm light theme)."""
from __future__ import annotations

import html

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --bg: #FFFDF9; --card: #FAEEE7; --ink: #181825; --muted: #59575C;
  --a1: #FF4627; --a2: #DD0100; --line: rgba(24,24,37,.10);
}
html, body, .stApp, [data-testid="stSidebar"], .stMarkdown, label, input, textarea, button {
  font-family: 'Bricolage Grotesque', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.stApp {
  background:
    radial-gradient(900px 480px at 92% -8%, rgba(255,70,39,.10), transparent 60%),
    radial-gradient(700px 400px at -5% 105%, rgba(255,160,120,.12), transparent 60%),
    var(--bg);
}
header[data-testid="stHeader"] { background: rgba(255,253,249,.85); backdrop-filter: blur(10px); border-bottom: 1px solid var(--line); }
#MainMenu, footer { visibility: hidden; }
[data-testid="stAppDeployButton"], .stDeployButton, [data-testid="stToolbarActions"] { display: none; }
.block-container { padding-top: 4.2rem; padding-bottom: 3rem; max-width: 1440px; }

/* sidebar */
[data-testid="stSidebar"] { background: #FBF3EC; border-right: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: 12px; margin: 4px 0 18px; }
.brand-mark {
  width: 38px; height: 38px; border-radius: 11px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #FF4627, #DD0100); color: #fff; font-weight: 800; letter-spacing: -.3px;
}
.brand-name { font-weight: 800; font-size: 1.1rem; color: var(--ink); line-height: 1.1; }
.brand-sub { font-size: .75rem; color: var(--muted); }
.side-label { font-size: .7rem; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin: 14px 0 6px; font-weight: 700; }

/* hero */
.hero { margin: 0 0 1.5rem; }
.eyebrow { font-size: .74rem; letter-spacing: .16em; text-transform: uppercase; color: var(--a2); font-weight: 700; margin-bottom: .4rem; }
.hero h1 { font-size: 2.6rem; font-weight: 800; letter-spacing: -.03em; margin: 0 0 .4rem; padding: 0; color: var(--ink); line-height: 1.05; }
.hero p { color: var(--muted); max-width: 780px; margin: 0; font-size: 1.02rem; line-height: 1.6; }

/* cards */
div[class*="st-key-card"] {
  background: var(--card); border-radius: 26px; padding: 1.3rem 1.5rem; border: 1px solid rgba(24,24,37,.04);
}
.card-title { font-size: .74rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin: 0 0 .8rem; }

/* result cards */
.res { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 12px 16px; margin-bottom: 10px; }
.res.primary { border: 0; background: linear-gradient(180deg, #FF4627, #DD0100); box-shadow: 0 14px 26px -16px rgba(221,1,0,.7); }
.res .label { font-size: .7rem; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; font-weight: 600; }
.res .value { font-family: 'JetBrains Mono', monospace; font-size: 1.15rem; font-weight: 600; color: var(--ink); word-break: break-word; }
.res.primary .label { color: rgba(255,255,255,.8); }
.res.primary .value { color: #fff; }

.steps {
  font-family: 'JetBrains Mono', monospace; font-size: .84rem; color: var(--ink); background: #fff;
  border: 1px solid var(--line); border-radius: 14px; padding: 12px 14px; line-height: 1.75;
}
.chip {
  display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: .76rem; font-weight: 600; color: var(--muted);
  background: #fff; border: 1px solid var(--line); margin-top: 8px;
}

/* math */
.katex-display { overflow-x: auto; overflow-y: hidden; margin: .6em 0; padding-bottom: 4px; }
.katex-display > .katex { font-size: 1.08em; }

/* widgets */
[data-testid="stMetric"] { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 10px 14px; }
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stMetricValue"] { font-size: 1.2rem; font-weight: 700; }
[data-testid="stNumberInput"] input { font-family: 'JetBrains Mono', monospace; }
[data-testid="stFileUploaderDropzone"] { background: #fff; border: 1.5px dashed rgba(221,1,0,.4); border-radius: 14px; }
[data-testid="stImage"] img { border-radius: 14px; }
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _e(text: str) -> str:
    return html.escape(str(text)).replace("\n", "<br>")


def brand() -> None:
    st.sidebar.markdown(
        '<div class="brand"><div class="brand-mark">VL</div><div>'
        '<div class="brand-name">Vector Lab</div><div class="brand-sub">Linear Engineering</div></div></div>',
        unsafe_allow_html=True,
    )


def side_label(text: str) -> None:
    st.sidebar.markdown(f'<div class="side-label">{_e(text)}</div>', unsafe_allow_html=True)


def hero(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><div class="eyebrow">{_e(eyebrow)}</div><h1>{_e(title)}</h1><p>{_e(subtitle)}</p></div>',
        unsafe_allow_html=True,
    )


def card_title(text: str) -> None:
    st.markdown(f'<div class="card-title">{_e(text)}</div>', unsafe_allow_html=True)


def result_card(label: str, value: str, primary: bool = False, sidebar: bool = False) -> None:
    cls = "res primary" if primary else "res"
    target = st.sidebar if sidebar else st
    target.markdown(
        f'<div class="{cls}"><div class="label">{_e(label)}</div><div class="value">{_e(value)}</div></div>',
        unsafe_allow_html=True,
    )


def steps_card(text: str) -> None:
    st.markdown(f'<div class="steps">{_e(text)}</div>', unsafe_allow_html=True)


def chip(text: str) -> None:
    st.markdown(f'<span class="chip">{_e(text)}</span>', unsafe_allow_html=True)
