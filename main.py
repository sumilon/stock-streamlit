"""
StockLens Pro — Production-Ready Stock Analyzer
================================================
Run:  streamlit run stock_app.py
Deps: pip install -r requirements.txt
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── curl_cffi (optional, improves reliability) ────────────────────────────────
try:
    from curl_cffi import requests as curl_requests
    _SESSION = curl_requests.Session(impersonate="chrome")
    USE_CURL = True
except ImportError:
    _SESSION = None
    USE_CURL = False

# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="StockLens Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════════════════════
# DESIGN TOKENS  (Python dict mirrors CSS variables for Plotly)
# ══════════════════════════════════════════════════════════════════════════════
C = {
    "bg":           "#F7F8FA",
    "surface":      "#FFFFFF",
    "surface2":     "#F0F3F8",
    "border":       "#E3E8F0",
    "border_light": "#EDF0F5",
    "text":         "#0C1322",
    "muted":        "#64748B",
    "faint":        "#A0AABF",
    "accent":       "#1D4ED8",
    "accent_soft":  "rgba(29,78,216,0.06)",
    "accent_med":   "rgba(29,78,216,0.14)",
    "up":           "#0D7A3E",
    "down":         "#BE1D2C",
    "up_bg":        "rgba(13,122,62,0.07)",
    "down_bg":      "rgba(190,29,44,0.07)",
    "plot_bg":      "#FFFFFF",
    "grid":         "#EFF2F8",
    "shadow":       "0 1px 3px rgba(12,19,34,0.06), 0 2px 8px rgba(12,19,34,0.04)",
}

# ══════════════════════════════════════════════════════════════════════════════
# GLOBAL CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600;9..40,700&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ── CSS Variables ── */
:root {
  --bg:           #F7F8FA;
  --surface:      #FFFFFF;
  --surface2:     #F0F3F8;
  --border:       #E3E8F0;
  --border-light: #EDF0F5;
  --text:         #0C1322;
  --muted:        #64748B;
  --faint:        #A0AABF;
  --accent:       #1D4ED8;
  --accent-soft:  rgba(29,78,216,0.06);
  --accent-med:   rgba(29,78,216,0.14);
  --up:           #0D7A3E;
  --down:         #BE1D2C;
  --up-bg:        rgba(13,122,62,0.07);
  --down-bg:      rgba(190,29,44,0.07);
  --shadow:       0 1px 3px rgba(12,19,34,0.06), 0 2px 8px rgba(12,19,34,0.04);
  --shadow-md:    0 4px 16px rgba(12,19,34,0.08);
  --font:         'DM Sans', sans-serif;
  --mono:         'JetBrains Mono', monospace;
  --radius:       10px;
  --page-px:      2.5rem;
}

/* ── Reset ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

/* ── App shell ── */
html, body,
[data-testid="stAppViewContainer"],
[data-testid="stApp"] {
  background: var(--bg) !important;
  font-family: var(--font) !important;
  color: var(--text) !important;
  -webkit-font-smoothing: antialiased;
}
[data-testid="stAppViewContainer"] > .main {
  background: var(--bg) !important;
}

/* ── Hide Streamlit chrome ── */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu, footer { display: none !important; }

/* ── Block container — zero default padding, full width ── */
.block-container {
  padding: 0 !important;
  max-width: 100% !important;
}

/* ── Streamlit's internal element wrappers: remove all horizontal padding ── */
[data-testid="stVerticalBlock"],
[data-testid="stVerticalBlockBorderWrapper"],
.stMainBlockContainer,
.main > .block-container {
  padding-left: 0 !important;
  padding-right: 0 !important;
}

/* ── All horizontal (column) blocks: consistent gutter ── */
[data-testid="stHorizontalBlock"] {
  gap: 16px !important;
}

/* ── Text inputs ── */
[data-testid="stTextInput"] input {
  background: var(--surface) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 8px !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
  font-size: 0.925rem !important;
  font-weight: 500 !important;
  padding: 0.6rem 1rem !important;
  transition: border-color .18s, box-shadow .18s !important;
  box-shadow: var(--shadow) !important;
  height: 42px !important;
}
[data-testid="stTextInput"] input:focus {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px var(--accent-soft) !important;
  outline: none !important;
}
[data-testid="stTextInput"] input::placeholder {
  color: var(--faint) !important;
  font-weight: 400 !important;
}
[data-testid="stTextInput"] label { display: none !important; }

/* ── Select boxes ── */
[data-testid="stSelectbox"] > div > div {
  background: var(--surface) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 8px !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
  font-size: 0.875rem !important;
  font-weight: 500 !important;
  box-shadow: var(--shadow) !important;
  min-height: 42px !important;
}
[data-testid="stSelectbox"] label {
  color: var(--muted) !important;
  font-size: 0.68rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  margin-bottom: 4px !important;
  font-family: var(--font) !important;
}

/* ── Primary button ── */
.stButton > button {
  background: var(--accent) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 8px !important;
  font-family: var(--font) !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  padding: 0 1.4rem !important;
  height: 42px !important;
  transition: background .18s, box-shadow .15s, transform .1s !important;
  box-shadow: 0 2px 8px rgba(29,78,216,0.22) !important;
  white-space: nowrap !important;
  width: 100% !important;
}
.stButton > button:hover {
  background: #1840C0 !important;
  box-shadow: 0 4px 14px rgba(29,78,216,0.30) !important;
  transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Tabs ── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
  background: var(--surface) !important;
  border-bottom: 1.5px solid var(--border) !important;
  gap: 0 !important;
  padding: 0 var(--page-px) !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
  background: transparent !important;
  border: none !important;
  color: var(--muted) !important;
  font-family: var(--font) !important;
  font-size: 0.875rem !important;
  font-weight: 500 !important;
  padding: 12px 18px !important;
  border-bottom: 2px solid transparent !important;
  margin-bottom: -1.5px !important;
  transition: color .15s !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
  color: var(--accent) !important;
  border-bottom: 2px solid var(--accent) !important;
  font-weight: 600 !important;
}
[data-testid="stTabs"] [data-baseweb="tab"]:hover { color: var(--text) !important; }
[data-testid="stTabs"] [data-baseweb="tab-panel"] { padding: 0 !important; }

/* ── Dataframes ── */
[data-testid="stDataFrame"] {
  border-radius: var(--radius) !important;
  overflow: hidden !important;
  border: 1px solid var(--border) !important;
  box-shadow: var(--shadow) !important;
}
[data-testid="stDataFrame"] table {
  background: var(--surface) !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
  font-size: 0.875rem !important;
  border-collapse: collapse !important;
}
[data-testid="stDataFrame"] th {
  background: var(--surface2) !important;
  color: var(--muted) !important;
  font-size: 0.68rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  padding: 10px 16px !important;
  border-bottom: 1px solid var(--border) !important;
}
[data-testid="stDataFrame"] td {
  padding: 10px 16px !important;
  border-bottom: 1px solid var(--border-light) !important;
  font-weight: 400 !important;
}
[data-testid="stDataFrame"] tr:last-child td { border-bottom: none !important; }
[data-testid="stDataFrame"] tr:hover td { background: var(--surface2) !important; }

/* ── Spinner ── */
[data-testid="stSpinner"] > div { border-top-color: var(--accent) !important; }

/* ── Alerts ── */
[data-testid="stAlert"] {
  border-radius: 8px !important;
  font-family: var(--font) !important;
  font-size: 0.875rem !important;
}

/* ── Plotly charts ── */
[data-testid="stPlotlyChart"] {
  border-radius: var(--radius) !important;
  overflow: hidden !important;
}

/* ── Loading overlay ── */
.slp-overlay {
  position: fixed; inset: 0; z-index: 9999;
  background: rgba(247,248,250,0.82);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 14px;
}
.slp-spinner {
  width: 40px; height: 40px;
  border: 3px solid var(--accent-med);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: slp-spin .7s linear infinite;
}
.slp-spin-label {
  font-family: var(--font); font-size: .875rem;
  font-weight: 500; color: var(--muted);
}
@keyframes slp-spin { to { transform: rotate(360deg); } }

/* ── Fade-in ── */
@keyframes slp-fadeup {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: translateY(0); }
}
.slp-fadein { animation: slp-fadeup .3s ease forwards; }

/* ══════════════════════════════════════════════════════════
   PAGE WRAPPER  — every section uses this for consistent px
   ══════════════════════════════════════════════════════════ */
.slp-section-wrap {
  padding: 0 var(--page-px);
}
.slp-nav-wrap {
  padding: 0 var(--page-px);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  height: 58px;
  display: flex; align-items: center;
  box-shadow: var(--shadow);
}
.slp-search-wrap {
  padding: 12px var(--page-px) 14px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.slp-header-wrap {
  padding: 18px var(--page-px) 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.slp-tab-wrap {
  padding: 24px var(--page-px) 36px;
}

/* ── Stat grid ── */
.slp-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(155px, 1fr));
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow);
}
.slp-tile {
  padding: 14px 18px;
  border-right: 1px solid var(--border-light);
  border-bottom: 1px solid var(--border-light);
}
.slp-tile-label {
  font-size: .64rem; font-weight: 700;
  letter-spacing: .09em; text-transform: uppercase;
  color: var(--faint); font-family: var(--font);
  margin-bottom: 5px;
}
.slp-tile-value {
  font-family: var(--mono); font-size: .9rem;
  font-weight: 600; color: var(--text);
}

/* ── Stat rows (card style) ── */
.slp-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 0 18px;
  box-shadow: var(--shadow);
}
.slp-row {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid var(--border-light);
}
.slp-row:last-child { border-bottom: none; }
.slp-row-label {
  font-size: .825rem; color: var(--muted);
  font-weight: 500; font-family: var(--font);
}
.slp-row-value {
  font-family: var(--mono); font-size: .875rem;
  font-weight: 600; color: var(--text);
}

/* ── Section heading ── */
.slp-section {
  font-size: .64rem; font-weight: 700;
  letter-spacing: .12em; text-transform: uppercase;
  color: var(--faint); font-family: var(--font);
  padding: 20px 0 8px;
}

/* ── Tags / pills ── */
.slp-tag {
  display: inline-block;
  font-size: .67rem; font-weight: 600;
  padding: 2px 8px; border-radius: 4px;
  font-family: var(--font); letter-spacing: .04em;
  white-space: nowrap; vertical-align: middle;
}
.slp-tag-accent {
  background: var(--accent-soft); color: var(--accent);
  border: 1px solid var(--accent-med);
}
.slp-tag-neutral {
  background: var(--surface2); color: var(--muted);
  border: 1px solid var(--border);
}

/* ── Change badge ── */
.slp-badge {
  display: inline-block;
  padding: 3px 10px; border-radius: 5px;
  font-family: var(--mono); font-size: .82rem; font-weight: 600;
}
.slp-badge-up   { background: var(--up-bg);   color: var(--up);   border: 1px solid rgba(13,122,62,0.22); }
.slp-badge-down { background: var(--down-bg); color: var(--down); border: 1px solid rgba(190,29,44,0.22); }

/* ── Quick stat (header right) ── */
.slp-quick { text-align: right; }
.slp-quick-label {
  font-size: .62rem; font-weight: 700; letter-spacing: .09em;
  text-transform: uppercase; color: var(--faint);
  font-family: var(--font); margin-bottom: 3px;
}
.slp-quick-value {
  font-family: var(--mono); font-size: .875rem;
  font-weight: 600; color: var(--text);
}

/* ── Navbar elements ── */
.slp-nav-logo {
  width: 30px; height: 30px;
  background: var(--accent); border-radius: 7px;
  display: flex; align-items: center; justify-content: center;
  font-size: 14px;
  box-shadow: 0 2px 8px rgba(29,78,216,0.28);
  flex-shrink: 0;
}
.slp-nav-title {
  font-family: var(--font); font-weight: 700;
  font-size: .975rem; color: var(--text);
  letter-spacing: -.2px; line-height: 1.1;
}
.slp-nav-sub {
  font-size: .58rem; color: var(--faint);
  font-weight: 500; letter-spacing: .09em; text-transform: uppercase;
}
.slp-nav-pill {
  font-size: .68rem; color: var(--faint);
  font-family: var(--mono);
  background: var(--surface2); padding: 4px 10px;
  border-radius: 5px; border: 1px solid var(--border);
}

/* ── Search hint ── */
.slp-search-hint {
  font-size: .62rem; font-weight: 700; letter-spacing: .11em;
  text-transform: uppercase; color: var(--faint);
  font-family: var(--font); margin-bottom: 8px;
}

/* ── Stock header typography ── */
.slp-sym {
  font-family: var(--font); font-weight: 700;
  font-size: 1.45rem; color: var(--text);
  letter-spacing: -.3px; line-height: 1;
}
.slp-name {
  font-size: .8rem; color: var(--muted);
  font-weight: 400; margin-bottom: 10px;
  font-family: var(--font);
}
.slp-price {
  font-family: var(--mono); font-size: 1.9rem;
  font-weight: 600; color: var(--text); letter-spacing: -.4px;
}
.slp-cur {
  font-size: .76rem; color: var(--muted);
  font-weight: 500; font-family: var(--font); margin-left: -2px;
}

/* ── Empty state ── */
.slp-empty {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  padding: 7rem 2rem 5rem; text-align: center;
}
.slp-empty-icon {
  width: 60px; height: 60px;
  background: var(--accent-soft);
  border: 1.5px solid var(--accent-med);
  border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  font-size: 26px; margin-bottom: 18px;
}
.slp-empty-title {
  font-family: var(--font); font-size: 1.15rem;
  font-weight: 700; color: var(--text); margin-bottom: 8px;
}
.slp-empty-sub {
  font-size: .85rem; color: var(--muted);
  line-height: 1.75; max-width: 440px; font-family: var(--font);
}

/* ── Footer ── */
.slp-footer {
  margin-top: 2rem;
  padding: 14px var(--page-px);
  border-top: 1px solid var(--border);
  display: flex; justify-content: space-between;
  align-items: center; flex-wrap: wrap; gap: 8px;
  background: var(--surface);
}
.slp-footer span {
  font-size: .7rem; color: var(--faint);
}
.slp-footer .mono { font-family: var(--mono); }
.slp-footer .sans { font-family: var(--font); }

/* ── Responsive: tighter padding on narrow screens ── */
@media (max-width: 768px) {
  :root { --page-px: 1.25rem; }
  .slp-price { font-size: 1.45rem !important; }
  .slp-quick { display: none; }
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def _v(val):
    """Return val if non-empty/non-NaN, else None."""
    if val is None:
        return None
    try:
        f = float(val)
        if f != f:  # NaN check
            return None
        return val
    except (TypeError, ValueError):
        s = str(val).strip()
        return s if s and s != "—" and s.lower() != "none" else None


def fmt(val, prefix="", suffix="", dec=2, big=False):
    v = _v(val)
    if v is None:
        return "—"
    try:
        n = float(v)
    except (TypeError, ValueError):
        return str(v)
    if big:
        for div, lbl in [(1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")]:
            if abs(n) >= div:
                return f"{prefix}{n/div:.{dec}f}{lbl}{suffix}"
    return f"{prefix}{n:,.{dec}f}{suffix}"


def pct(val):
    v = _v(val)
    if v is None:
        return "—"
    try:
        return f"{float(v)*100:.2f}%"
    except (TypeError, ValueError):
        return "—"


def get_ticker(sym):
    return yf.Ticker(sym, session=_SESSION) if USE_CURL else yf.Ticker(sym)


# ── HTML component builders — CSS classes only, no style= leakage ─────────────

def tile(label, value, color_class=""):
    val_style = f' style="color:var(--{color_class});"' if color_class else ""
    return (
        f'<div class="slp-tile">'
        f'<div class="slp-tile-label">{label}</div>'
        f'<div class="slp-tile-value"{val_style}>{value}</div>'
        f'</div>'
    )


def stat_row_html(label, value, color_class=""):
    val_style = f' style="color:var(--{color_class});"' if color_class else ""
    return (
        f'<div class="slp-row">'
        f'<span class="slp-row-label">{label}</span>'
        f'<span class="slp-row-value"{val_style}>{value}</span>'
        f'</div>'
    )


def card(rows_html):
    return f'<div class="slp-card">{rows_html}</div>'


def section(title):
    return f'<div class="slp-section">{title}</div>'


def quick_stat(label, value):
    return (
        f'<div class="slp-quick">'
        f'<div class="slp-quick-label">{label}</div>'
        f'<div class="slp-quick-value">{value}</div>'
        f'</div>'
    )


def overlay(msg="Fetching market data…"):
    return (
        f'<div class="slp-overlay">'
        f'<div class="slp-spinner"></div>'
        f'<div class="slp-spin-label">{msg}</div>'
        f'</div>'
    )


def H(html):
    """Shorthand for st.markdown with unsafe_allow_html=True."""
    st.markdown(html, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# DATA FETCHERS  (cached)
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data(ttl=120, show_spinner=False)
def load_fast_info(symbol: str) -> dict:
    t  = get_ticker(symbol)
    fi = t.fast_info
    keys = [
        "last_price", "previous_close", "open", "day_high", "day_low",
        "fifty_two_week_high", "fifty_two_week_low", "market_cap",
        "currency", "exchange", "quote_type", "last_volume",
        "ten_day_average_volume", "three_month_average_volume",
    ]
    out = {}
    for k in keys:
        try:
            out[k] = getattr(fi, k)
        except Exception:
            out[k] = None
    return out


@st.cache_data(ttl=180, show_spinner=False)
def load_history(symbol: str, period: str) -> pd.DataFrame:
    return get_ticker(symbol).history(period=period)


@st.cache_data(ttl=300, show_spinner=False)
def load_full_info(symbol: str) -> dict:
    try:
        return get_ticker(symbol).info or {}
    except Exception:
        return {}


# ══════════════════════════════════════════════════════════════════════════════
# NAVBAR
# ══════════════════════════════════════════════════════════════════════════════
H("""
<div class="slp-nav-wrap">
  <div class="slp-nav-logo">📊</div>
  <div style="margin-left:10px;">
    <div class="slp-nav-title">StockLens Pro</div>
    <div class="slp-nav-sub">Real-time Market Intelligence</div>
  </div>
  <div style="flex:1;"></div>
  <div class="slp-nav-pill">Data delayed · 15–20 min</div>
</div>
""")


# ══════════════════════════════════════════════════════════════════════════════
# SEARCH STRIP
# ══════════════════════════════════════════════════════════════════════════════
H('<div class="slp-search-wrap"><div class="slp-search-hint">Search Symbol</div></div>')

# Columns inherit search-strip background via CSS targeting
st.markdown("""
<style>
[data-testid="stHorizontalBlock"]:has([data-testid="stTextInput"]) {
  background: var(--surface);
  padding: 0 var(--page-px) 14px !important;
  gap: 10px !important;
  align-items: flex-end !important;
  border-bottom: 1px solid var(--border);
  margin-top: -2px !important;
}
</style>
""", unsafe_allow_html=True)

col_in, col_btn = st.columns([5, 1])
with col_in:
    symbol_input = st.text_input(
        "sym",
        placeholder="AAPL · TSLA · NVDA · RELIANCE.NS · TCS.NS · INFY.NS",
        key="sym_input",
        label_visibility="collapsed",
    )
with col_btn:
    clicked = st.button("Analyse →", key="analyse", use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
if "active_sym" not in st.session_state:
    st.session_state.active_sym = ""

if clicked and symbol_input.strip():
    st.session_state.active_sym = symbol_input.strip().upper()

sym = st.session_state.active_sym


# ══════════════════════════════════════════════════════════════════════════════
# EMPTY STATE
# ══════════════════════════════════════════════════════════════════════════════
if not sym:
    H("""
    <div class="slp-empty">
      <div class="slp-empty-icon">📈</div>
      <div class="slp-empty-title">Enter a stock symbol to begin</div>
      <div class="slp-empty-sub">
        Try <strong>AAPL</strong>, <strong>TSLA</strong>, <strong>NVDA</strong> for US stocks<br>
        or <strong>RELIANCE.NS</strong>, <strong>TCS.NS</strong>, <strong>INFY.NS</strong> for NSE
      </div>
    </div>
    """)
    if not USE_CURL:
        st.warning("💡 Install curl_cffi for reliable data: pip install curl_cffi")
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════════════════════════
ov = st.empty()
ov.markdown(overlay("Fetching market data…"), unsafe_allow_html=True)

fi   = load_fast_info(sym)
info = load_full_info(sym)

ov.empty()

# ── Validate ──────────────────────────────────────────────────────────────────
price = fi.get("last_price") or 0
if not price:
    st.error(f"**{sym}** not found. Please check the symbol and try again.")
    st.session_state.active_sym = ""
    st.stop()

prev        = fi.get("previous_close") or price
chg         = price - prev
chgp        = (chg / prev * 100) if prev else 0
is_up       = chg >= 0
cur         = fi.get("currency")   or ""
exch        = fi.get("exchange")   or ""
qtype       = fi.get("quote_type") or ""
name        = info.get("longName") or sym
arrow       = "▲" if is_up else "▼"
badge_class = "slp-badge-up" if is_up else "slp-badge-down"


# ══════════════════════════════════════════════════════════════════════════════
# STOCK HEADER
# ══════════════════════════════════════════════════════════════════════════════
tags_html = ""
if exch:  tags_html += f'<span class="slp-tag slp-tag-accent">{exch}</span> '
if qtype: tags_html += f'<span class="slp-tag slp-tag-neutral">{qtype}</span> '
if cur:   tags_html += f'<span class="slp-tag slp-tag-neutral">{cur}</span>'

quick_pairs = [
    ("Prev Close", fmt(prev)),
    ("Day High",   fmt(fi.get("day_high"))),
    ("Day Low",    fmt(fi.get("day_low"))),
    ("Volume",     fmt(fi.get("last_volume"), big=True)),
]
quick_html = "".join(
    quick_stat(l, v)
    for l, v in quick_pairs
    if _v(v) is not None and v != "—"
)

badge_html = (
    f'<span class="slp-badge {badge_class}">'
    f'{arrow} {fmt(abs(chg))} ({fmt(abs(chgp))}%)'
    f'</span>'
)

H(f"""
<div class="slp-header-wrap slp-fadein">
  <div style="display:flex;align-items:flex-end;justify-content:space-between;
              flex-wrap:wrap;gap:12px;">
    <div>
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;flex-wrap:wrap;">
        <span class="slp-sym">{sym}</span>
        {tags_html}
      </div>
      <div class="slp-name">{name}</div>
      <div style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;">
        <span class="slp-price">{fmt(price)}</span>
        <span class="slp-cur">{cur}</span>
        {badge_html}
      </div>
    </div>
    <div style="display:flex;gap:24px;flex-wrap:wrap;padding-bottom:2px;">
      {quick_html}
    </div>
  </div>
</div>
""")


# ══════════════════════════════════════════════════════════════════════════════
# KEY STATISTICS
# ══════════════════════════════════════════════════════════════════════════════
ks_candidates = [
    ("Market Cap",    fmt(fi.get("market_cap"), big=True),                    ""),
    ("Open",          fmt(fi.get("open")),                                    ""),
    ("Avg Vol (10D)", fmt(fi.get("ten_day_average_volume"), big=True),        ""),
    ("Avg Vol (3M)",  fmt(fi.get("three_month_average_volume"), big=True),    ""),
    ("P/E (TTM)",     fmt(info.get("trailingPE")),                            ""),
    ("Forward P/E",   fmt(info.get("forwardPE")),                             ""),
    ("EPS (TTM)",     fmt(info.get("trailingEps")),                           ""),
    ("Beta",          fmt(info.get("beta")),                                  ""),
    ("50D MA",        fmt(info.get("fiftyDayAverage")),                       ""),
    ("200D MA",       fmt(info.get("twoHundredDayAverage")),                  ""),
]
ks_tiles = "".join(
    tile(l, v, c)
    for l, v, c in ks_candidates
    if v and v != "—"
)

if ks_tiles:
    H(f"""
    <div class="slp-section-wrap slp-fadein" style="padding-top:20px;">
      <div class="slp-section">Key Statistics</div>
      <div class="slp-grid">{ks_tiles}</div>
    </div>
    """)


# ══════════════════════════════════════════════════════════════════════════════
# TABS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("<div style='margin-top:18px;'></div>", unsafe_allow_html=True)

tab_fund, tab_chart, tab_fin, tab_about = st.tabs([
    "  Fundamentals  ",
    "  Chart  ",
    "  Financials  ",
    "  Company  ",
])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — FUNDAMENTALS
# ══════════════════════════════════════════════════════════════════════════════
with tab_fund:
    H('<div class="slp-tab-wrap">')
    if not info:
        st.warning("Fundamental data unavailable for this ticker.")
    else:
        col_a, col_b = st.columns(2, gap="large")

        with col_a:
            val_rows = [
                ("Market Cap",     fmt(info.get("marketCap"), big=True),                    ""),
                ("Enterprise Val", fmt(info.get("enterpriseValue"), big=True),              ""),
                ("P/E (TTM)",      fmt(info.get("trailingPE")),                             ""),
                ("Forward P/E",    fmt(info.get("forwardPE")),                              ""),
                ("P/B Ratio",      fmt(info.get("priceToBook")),                            ""),
                ("P/S (TTM)",      fmt(info.get("priceToSalesTrailing12Months")),           ""),
                ("EV/EBITDA",      fmt(info.get("enterpriseToEbitda")),                     ""),
                ("EV/Revenue",     fmt(info.get("enterpriseToRevenue")),                    ""),
            ]
            rows_html = "".join(stat_row_html(l, v, c) for l, v, c in val_rows if v != "—")
            if rows_html:
                H(section("Valuation") + card(rows_html))

            div_rows = [
                ("Dividend Rate",  fmt(info.get("dividendRate")),                           ""),
                ("Dividend Yield", pct(info.get("dividendYield")),                          ""),
                ("Payout Ratio",   pct(info.get("payoutRatio")),                            ""),
                ("5Y Avg Yield",   fmt(info.get("fiveYearAvgDividendYield"), suffix="%"),   ""),
            ]
            rows_html = "".join(stat_row_html(l, v, c) for l, v, c in div_rows if v != "—")
            if rows_html:
                H(section("Dividends") + card(rows_html))

        with col_b:
            earn_rows = [
                ("EPS (TTM)",       fmt(info.get("trailingEps")),                           ""),
                ("Forward EPS",     fmt(info.get("forwardEps")),                            ""),
                ("EPS Growth",      pct(info.get("earningsGrowth")),                        ""),
                ("Revenue Growth",  pct(info.get("revenueGrowth")),                         ""),
                ("PEG Ratio",       fmt(info.get("pegRatio")),                              ""),
                ("Qtr Earn Growth", pct(info.get("earningsQuarterlyGrowth")),               ""),
            ]
            rows_html = "".join(stat_row_html(l, v, c) for l, v, c in earn_rows if v != "—")
            if rows_html:
                H(section("Earnings & Growth") + card(rows_html))

            ps_rows = [
                ("52W High",   fmt(info.get("fiftyTwoWeekHigh")),                           "up"),
                ("52W Low",    fmt(info.get("fiftyTwoWeekLow")),                            "down"),
                ("50D MA",     fmt(info.get("fiftyDayAverage")),                            ""),
                ("200D MA",    fmt(info.get("twoHundredDayAverage")),                       ""),
                ("Beta",       fmt(info.get("beta")),                                       ""),
                ("Avg Volume", fmt(info.get("averageVolume"), big=True),                    ""),
                ("Float",      fmt(info.get("floatShares"), big=True),                      ""),
            ]
            rows_html = "".join(stat_row_html(l, v, c) for l, v, c in ps_rows if v != "—")
            if rows_html:
                H(section("Price Statistics") + card(rows_html))

    H('</div>')


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — CHART  (st.fragment so controls don't rerun entire page)
# ══════════════════════════════════════════════════════════════════════════════
with tab_chart:

    @st.fragment
    def render_chart(sym: str):
        H('<div class="slp-tab-wrap">')

        ctrl_l, ctrl_m, ctrl_r = st.columns([3, 1, 1])
        with ctrl_l:
            H(f'<div style="font-family:var(--font);font-size:.95rem;font-weight:600;'
              f'color:var(--text);padding-top:26px;">{sym} · Price Chart</div>')
        with ctrl_m:
            period_map   = {"1M": "1mo", "3M": "3mo", "6M": "6mo",
                            "1Y": "1y",  "2Y": "2y",  "5Y": "5y"}
            period_label = st.selectbox("Time Period", list(period_map.keys()),
                                        index=3, key="period_sel")
            period = period_map[period_label]
        with ctrl_r:
            chart_type = st.selectbox("Chart Type", ["Candlestick", "Line", "Area"],
                                      key="chart_sel")

        chart_ov = st.empty()
        chart_ov.markdown(overlay("Loading chart…"), unsafe_allow_html=True)
        hist = load_history(sym, period)
        chart_ov.empty()

        if hist.empty:
            st.warning("No historical data available for this period.")
            H('</div>')
            return

        # Build Plotly figure
        fig = make_subplots(
            rows=2, cols=1, shared_xaxes=True,
            row_heights=[0.78, 0.22], vertical_spacing=0.015,
        )

        ACCENT = C["accent"]; UP = C["up"]; DOWN = C["down"]
        UP_BG  = C["up_bg"]; DOWN_BG = C["down_bg"]

        if chart_type == "Candlestick":
            fig.add_trace(go.Candlestick(
                x=hist.index,
                open=hist["Open"], high=hist["High"],
                low=hist["Low"],   close=hist["Close"],
                name="Price",
                increasing_line_color=UP, decreasing_line_color=DOWN,
                increasing_fillcolor=UP,  decreasing_fillcolor=DOWN,
                line=dict(width=1),
            ), row=1, col=1)
        elif chart_type == "Line":
            fig.add_trace(go.Scatter(
                x=hist.index, y=hist["Close"], name="Close",
                line=dict(color=ACCENT, width=2), mode="lines",
            ), row=1, col=1)
        else:  # Area
            fig.add_trace(go.Scatter(
                x=hist.index, y=hist["Close"], name="Close",
                line=dict(color=ACCENT, width=2),
                fill="tozeroy", fillcolor="rgba(29,78,216,0.07)",
                mode="lines",
            ), row=1, col=1)

        if len(hist) >= 20:
            fig.add_trace(go.Scatter(
                x=hist.index, y=hist["Close"].rolling(20).mean(),
                name="MA 20",
                line=dict(color="#D97706", width=1.5, dash="dot"),
                opacity=0.9,
            ), row=1, col=1)
        if len(hist) >= 50:
            fig.add_trace(go.Scatter(
                x=hist.index, y=hist["Close"].rolling(50).mean(),
                name="MA 50",
                line=dict(color="#7C3AED", width=1.5, dash="dot"),
                opacity=0.9,
            ), row=1, col=1)

        if "Volume" in hist.columns:
            vc = [UP_BG  if float(c) >= float(o) else DOWN_BG
                  for c, o in zip(hist["Close"], hist["Open"])]
            vl = [UP     if float(c) >= float(o) else DOWN
                  for c, o in zip(hist["Close"], hist["Open"])]
            fig.add_trace(go.Bar(
                x=hist.index, y=hist["Volume"], name="Volume",
                marker=dict(color=vc, line=dict(color=vl, width=0.4)),
                showlegend=False,
            ), row=2, col=1)

        ax = dict(
            gridcolor=C["grid"], gridwidth=1,
            tickfont=dict(color=C["muted"], size=11, family="JetBrains Mono"),
            showgrid=True, zeroline=False, showline=False,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor=C["plot_bg"],
            font=dict(family="DM Sans, sans-serif", color=C["muted"], size=12),
            margin=dict(l=0, r=0, t=10, b=0),
            height=480,
            legend=dict(
                orientation="h", x=0, y=1.04,
                bgcolor="rgba(0,0,0,0)",
                font=dict(size=12, color=C["muted"], family="DM Sans"),
                borderwidth=0,
            ),
            xaxis_rangeslider_visible=False,
            hovermode="x unified",
            hoverlabel=dict(
                bgcolor=C["surface"], font_color=C["text"],
                bordercolor=C["border"],
                font_family="JetBrains Mono", font_size=12,
            ),
            xaxis=ax, xaxis2=ax, yaxis=ax, yaxis2=ax,
        )
        st.plotly_chart(
            fig, use_container_width=True,
            config={
                "displayModeBar": True,
                "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
                "displaylogo": False,
            },
        )

        # Period summary tiles
        try:
            po = float(hist["Open"].iloc[0])
            pc = float(hist["Close"].iloc[-1])
            ph = float(hist["High"].max())
            pl = float(hist["Low"].min())
            pr = (pc - po) / po * 100 if po else 0
            va = float(hist["Volume"].mean()) if "Volume" in hist.columns else None

            summary_tiles = [
                tile("Period Open",  fmt(po),             ""),
                tile("Period Close", fmt(pc),             ""),
                tile("Period High",  fmt(ph),             "up"),
                tile("Period Low",   fmt(pl),             "down"),
                tile("Return",       fmt(pr, suffix="%"), "up" if pr >= 0 else "down"),
            ]
            if va:
                summary_tiles.append(tile("Avg Volume", fmt(va, big=True), ""))

            H(f'<div class="slp-grid" style="margin-top:14px;">{"".join(summary_tiles)}</div>')
        except Exception:
            pass

        H('</div>')

    render_chart(sym)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — FINANCIALS
# ══════════════════════════════════════════════════════════════════════════════
with tab_fin:
    H('<div class="slp-tab-wrap">')
    if not info:
        st.warning("Financial data unavailable for this ticker.")
    else:
        col1, col2 = st.columns(2, gap="large")

        with col1:
            H(section("Income Statement"))
            inc = [
                ("Revenue (TTM)",  fmt(info.get("totalRevenue"),      big=True)),
                ("Gross Profit",   fmt(info.get("grossProfits"),      big=True)),
                ("EBITDA",         fmt(info.get("ebitda"),            big=True)),
                ("Net Income",     fmt(info.get("netIncomeToCommon"), big=True)),
                ("Gross Margin",   pct(info.get("grossMargins"))),
                ("Op Margin",      pct(info.get("operatingMargins"))),
                ("Net Margin",     pct(info.get("profitMargins"))),
                ("EBITDA Margin",  pct(info.get("ebitdaMargins"))),
            ]
            st.dataframe(
                pd.DataFrame([(l, v) for l, v in inc if v != "—"], columns=["Metric", "Value"]),
                use_container_width=True, hide_index=True,
            )

            H(section("Cash Flow"))
            cf = [
                ("Operating Cash Flow", fmt(info.get("operatingCashflow"), big=True)),
                ("Free Cash Flow",      fmt(info.get("freeCashflow"),      big=True)),
                ("Return on Equity",    pct(info.get("returnOnEquity"))),
                ("Return on Assets",    pct(info.get("returnOnAssets"))),
            ]
            st.dataframe(
                pd.DataFrame([(l, v) for l, v in cf if v != "—"], columns=["Metric", "Value"]),
                use_container_width=True, hide_index=True,
            )

        with col2:
            H(section("Balance Sheet"))
            bal = [
                ("Total Assets",       fmt(info.get("totalAssets"),      big=True)),
                ("Total Debt",         fmt(info.get("totalDebt"),        big=True)),
                ("Cash & Equivalents", fmt(info.get("totalCash"),        big=True)),
                ("Cash per Share",     fmt(info.get("totalCashPerShare"))),
                ("Debt / Equity",      fmt(info.get("debtToEquity"))),
                ("Current Ratio",      fmt(info.get("currentRatio"))),
                ("Quick Ratio",        fmt(info.get("quickRatio"))),
                ("Book Value / Share", fmt(info.get("bookValue"))),
            ]
            st.dataframe(
                pd.DataFrame([(l, v) for l, v in bal if v != "—"], columns=["Metric", "Value"]),
                use_container_width=True, hide_index=True,
            )

            H(section("Analyst Targets"))
            rec = info.get("recommendationKey", "")
            tgt = [
                ("Target (Mean)",   fmt(info.get("targetMeanPrice"))),
                ("Target (High)",   fmt(info.get("targetHighPrice"))),
                ("Target (Low)",    fmt(info.get("targetLowPrice"))),
                ("Recommendation",  rec.upper() if rec else "—"),
                ("No. of Analysts", str(info.get("numberOfAnalystOpinions", "—"))),
            ]
            st.dataframe(
                pd.DataFrame([(l, v) for l, v in tgt if v != "—"], columns=["Metric", "Value"]),
                use_container_width=True, hide_index=True,
            )

    H('</div>')


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — COMPANY
# ══════════════════════════════════════════════════════════════════════════════
with tab_about:
    H('<div class="slp-tab-wrap">')

    about_text = info.get("longBusinessSummary", "")
    if about_text:
        H(section("About"))
        H(f"""
        <div style="background:var(--surface);border:1px solid var(--border);
                    border-radius:var(--radius);padding:18px 22px;
                    font-size:.875rem;line-height:1.85;color:var(--muted);
                    font-family:var(--font);box-shadow:var(--shadow);
                    margin-bottom:4px;">
          {about_text}
        </div>
        """)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        H(section("Company Details"))
        details = [
            ("Company",   info.get("longName", "—")),
            ("Industry",  info.get("industry", "—")),
            ("Sector",    info.get("sector", "—")),
            ("Country",   info.get("country", "—")),
            ("Exchange",  info.get("exchange", "—")),
            ("Currency",  info.get("currency", "—")),
            ("Employees", f"{info['fullTimeEmployees']:,}"
            if info.get("fullTimeEmployees") else "—"),
        ]
        st.dataframe(
            pd.DataFrame([(l, v) for l, v in details if v and v != "—"],
                         columns=["Field", "Value"]),
            use_container_width=True, hide_index=True,
        )

    with col2:
        H(section("Contact & Links"))
        web   = info.get("website", "")
        ir    = info.get("irWebsite", "")
        addr  = ", ".join(filter(None, [
            info.get("address1"), info.get("city"),
            info.get("state"),    info.get("country"),
        ]))
        phone = info.get("phone", "")

        link_rows = []
        if addr:  link_rows.append(("Address", addr))
        if phone: link_rows.append(("Phone",   phone))
        if web:   link_rows.append(("Website", web))
        if ir:    link_rows.append(("IR",      ir))

        if link_rows:
            rows_inner = ""
            for i, (lbl, val) in enumerate(link_rows):
                is_last  = (i == len(link_rows) - 1)
                border   = "none" if is_last else "1px solid var(--border-light)"
                val_html = (
                    f'<a href="{val}" target="_blank" rel="noopener noreferrer"'
                    f' style="color:var(--accent);text-decoration:none;'
                    f'font-size:.875rem;font-weight:500;font-family:var(--font);">'
                    f'{val}</a>'
                    if str(val).startswith("http")
                    else f'<span style="color:var(--text);font-size:.875rem;'
                         f'font-family:var(--font);">{val}</span>'
                )
                rows_inner += (
                    f'<div style="display:flex;justify-content:space-between;'
                    f'align-items:flex-start;padding:11px 0;'
                    f'border-bottom:{border};gap:16px;">'
                    f'<span style="color:var(--faint);font-size:.68rem;font-weight:700;'
                    f'letter-spacing:.09em;text-transform:uppercase;'
                    f'font-family:var(--font);white-space:nowrap;padding-top:2px;">'
                    f'{lbl}</span>{val_html}</div>'
                )
            H(f'<div style="background:var(--surface);border:1px solid var(--border);'
              f'border-radius:var(--radius);padding:4px 18px;box-shadow:var(--shadow);">'
              f'{rows_inner}</div>')
        else:
            st.info("No contact information available.")

    H('</div>')


# ══════════════════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════════════════
H("""
<div class="slp-footer">
  <span class="sans">
    © 2025 StockLens Pro &nbsp;·&nbsp; Powered by Yahoo Finance
    &nbsp;·&nbsp; Data delayed 15–20 min
  </span>
  <span class="mono">Not financial advice</span>
</div>
""")