from __future__ import annotations

import html

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --bg: #0B1220; --panel: #121B2E; --panel-2: #16213A; --line: #1F2B47;
  --text: #E6EAF2; --muted: #8B98B3; --teal: #14B8A6; --teal-2: #5EEAD4;
}
html, body, .stApp, [data-testid="stSidebar"], .stMarkdown, label, input, textarea, button {
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.stApp {
  background:
    radial-gradient(900px 480px at 90% -8%, rgba(20,184,166,.14), transparent 60%),
    radial-gradient(700px 400px at -5% 105%, rgba(56,189,248,.08), transparent 60%),
    var(--bg);
}
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1440px; }

/* sidebar */
[data-testid="stSidebar"] { background: #0D1525; border-right: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: 12px; margin: 4px 0 18px; }
.brand-mark {
  width: 38px; height: 38px; border-radius: 11px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #14B8A6, #38BDF8); color: #04121A; font-weight: 700; letter-spacing: -.5px;
}
.brand-name { font-weight: 700; font-size: 1.15rem; color: var(--text); line-height: 1.1; }
.brand-sub { font-size: .75rem; color: var(--muted); }
.side-label { font-size: .7rem; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin: 14px 0 6px; font-weight: 600; }
[data-testid="stSidebar"] div[role="radiogroup"] { gap: 6px; }
[data-testid="stSidebar"] div[role="radiogroup"] > label {
  padding: 10px 12px; border-radius: 10px; border: 1px solid transparent; width: 100%; transition: .15s;
}
[data-testid="stSidebar"] div[role="radiogroup"] > label:hover { background: rgba(148,163,184,.08); }
[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
  background: rgba(20,184,166,.12); border-color: rgba(20,184,166,.45);
}
[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child { display: none; }

/* hero */
.hero { margin: 0 0 1.4rem; }
.eyebrow { font-size: .72rem; letter-spacing: .16em; text-transform: uppercase; color: var(--teal-2); font-weight: 600; margin-bottom: .35rem; }
.hero h1 {
  font-size: 2.1rem; font-weight: 700; letter-spacing: -.02em; margin: 0 0 .35rem; padding: 0;
  background: linear-gradient(90deg, #F1F5F9, #5EEAD4); -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { color: var(--muted); max-width: 780px; margin: 0; font-size: .98rem; line-height: 1.55; }

/* cards */
div[class*="st-key-card"] {
  background: linear-gradient(180deg, rgba(22,33,58,.72), rgba(18,27,46,.72));
  border: 1px solid var(--line); border-radius: 18px; padding: 1.1rem 1.25rem;
}
.card-title { font-size: .76rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); margin: 0 0 .7rem; }

/* result cards */
.res { background: var(--panel-2); border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px; margin-bottom: 10px; }
.res.primary { border-color: rgba(20,184,166,.55); background: linear-gradient(135deg, rgba(20,184,166,.16), rgba(22,33,58,.9)); }
.res .label { font-size: .7rem; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
.res .value { font-family: 'JetBrains Mono', monospace; font-size: 1.15rem; font-weight: 600; color: var(--text); word-break: break-word; }
.res.primary .value { color: var(--teal-2); }

.steps {
  font-family: 'JetBrains Mono', monospace; font-size: .84rem; color: #CBD5E1; background: #0C1424;
  border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px; line-height: 1.75;
}
.chip {
  display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: .75rem; color: var(--muted);
  background: rgba(148,163,184,.08); border: 1px solid var(--line); margin-top: 6px;
}

/* widgets */
[data-testid="stMetric"] { background: var(--panel-2); border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px; }
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stMetricValue"] { font-size: 1.2rem; font-weight: 600; }
[data-testid="stNumberInput"] input { font-family: 'JetBrains Mono', monospace; }
[data-testid="stFileUploaderDropzone"] { background: rgba(20,184,166,.05); border: 1px dashed rgba(20,184,166,.4); border-radius: 12px; }
[data-testid="stImage"] img { border-radius: 12px; }
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _e(text: str) -> str:
    return html.escape(str(text)).replace("\n", "<br>")


def brand() -> None:
    st.sidebar.markdown(
        '<div class="brand"><div class="brand-mark">VL</div><div>'
        '<div class="brand-name">VectorLab</div><div class="brand-sub">Linear algebra toolkit</div></div></div>',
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
