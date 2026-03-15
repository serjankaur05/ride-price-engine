"""
app.py — RideIQ · Ride Price Comparison Engine
Route-based fare estimation across providers.
Uses published pricing structures — not live API data.
"""

import streamlit as st
import math, random, os, zipfile
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="RideIQ",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

html, body, [class*="css"] { font-family: 'Outfit', sans-serif; }
.stApp { background: #060810; color: #dde3ee; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #060810; }
::-webkit-scrollbar-thumb { background: #1e2535; border-radius: 4px; }

[data-testid="stSidebar"] {
    background: #080a12 !important;
    border-right: 1px solid #0f1420;
}
[data-testid="stSidebar"] label { color: #475569 !important; }
[data-testid="stSidebar"] .stMarkdown p { color: #475569; font-size: 13px; }
[data-testid="stSidebar"] .stRadio label { color: #94a3b8 !important; font-size: 14px; }

/* Input fields in sidebar */
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: #0d1120 !important;
    border-color: #1a2035 !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
}

/* Streamlit overrides */
.stSlider > div > div > div { background: #22d3ee !important; }
.stRadio [data-baseweb="radio"] div:first-child { border-color: #22d3ee !important; }

/* ── Topbar ── */
.topbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 16px 0 20px; border-bottom: 1px solid #0f1420; margin-bottom: 24px;
}
.logo { display: flex; align-items: center; gap: 12px; }
.logo-mark {
    width: 36px; height: 36px; background: #22d3ee; border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px; line-height: 1; flex-shrink: 0;
}
.logo-text { font-size: 22px; font-weight: 700; color: #f8fafc; letter-spacing: -0.03em; }
.logo-sub  { font-size: 11px; color: #1e293b; margin-top: 2px; }
.route-crumb {
    display: inline-flex; align-items: center; gap: 10px;
    background: #0d1120; border: 1px solid #131926;
    border-radius: 999px; padding: 7px 18px; font-size: 13px; color: #64748b;
}
.route-crumb strong { color: #cbd5e1; font-weight: 500; }
.route-dot {
    width: 6px; height: 6px; background: #22d3ee;
    border-radius: 50%; flex-shrink: 0;
}

/* ── Best Pick ── */
.best-pick {
    background: #0a0f1e;
    border: 1px solid #1a3050;
    border-radius: 20px; padding: 28px 32px;
    margin-bottom: 20px; position: relative; overflow: hidden;
}
.best-pick::after {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #22d3ee 0%, #818cf8 100%);
}
.best-pick-eyebrow {
    font-size: 10px; font-weight: 700; letter-spacing: 0.18em;
    text-transform: uppercase; color: #22d3ee; margin-bottom: 14px;
}
.best-pick-fare {
    font-size: 56px; font-weight: 700; color: #f8fafc;
    font-family: 'Space Mono', monospace; line-height: 1; letter-spacing: -0.03em;
}
.best-pick-range { font-size: 12px; color: #1e3a5f; margin-top: 8px; font-family: 'Space Mono', monospace; }
.best-pick-reason { font-size: 13px; color: #475569; margin-top: 12px; line-height: 1.6; }
.best-pick-stats {
    display: flex; gap: 28px; margin-top: 22px;
    padding-top: 20px; border-top: 1px solid #111d30;
}
.bps-item { display: flex; flex-direction: column; gap: 4px; }
.bps-label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.1em; color: #1e3a5f; }
.bps-val   { font-size: 17px; font-weight: 600; color: #7dd3fc; }

/* ── Score panel ── */
.score-panel {
    background: #080a12; border: 1px solid #0f1420;
    border-radius: 20px; padding: 24px 26px; height: 100%;
}
.score-panel-title {
    font-size: 10px; font-weight: 700; letter-spacing: 0.14em;
    text-transform: uppercase; color: #1e293b; margin-bottom: 4px;
}
.score-panel-sub { font-size: 12px; color: #1e293b; margin-bottom: 22px; }
.score-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.score-lbl { font-size: 11px; color: #334155; width: 44px; text-align: right; flex-shrink: 0; }
.score-track { flex: 1; height: 5px; background: #0d1120; border-radius: 99px; overflow: hidden; }
.score-fill  { height: 100%; border-radius: 99px; }
.score-num   { font-size: 10px; color: #334155; width: 22px; font-family: 'Space Mono', monospace; }
.score-note  { font-size: 10px; color: #0f1a2e; margin-top: 16px; line-height: 1.7; }

/* ── KPI strip ── */
.kpi-row { display: flex; gap: 10px; margin-bottom: 24px; }
.kpi {
    flex: 1; background: #08090f; border: 1px solid #0f1420;
    border-radius: 14px; padding: 14px 16px;
}
.kpi-lbl { font-size: 10px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: #0f1a2a; margin-bottom: 6px; }
.kpi-val { font-size: 20px; font-weight: 700; color: #f1f5f9; font-family: 'Space Mono', monospace; line-height: 1; }
.kpi-sub { font-size: 11px; color: #1e2d40; margin-top: 4px; }
.kpi-val-hi { color: #22d3ee; }

/* ── Tags ── */
.tags { display: flex; gap: 5px; flex-wrap: wrap; margin-bottom: 12px; }
.tag {
    font-size: 9px; font-weight: 700; letter-spacing: 0.08em;
    padding: 3px 10px; border-radius: 99px; border: 1px solid; text-transform: uppercase;
}
.tag-c { color: #4ade80; border-color: rgba(74,222,128,.25); background: rgba(74,222,128,.05); }
.tag-f { color: #38bdf8; border-color: rgba(56,189,248,.25); background: rgba(56,189,248,.05); }
.tag-v { color: #a78bfa; border-color: rgba(167,139,250,.25); background: rgba(167,139,250,.05); }
.tag-s { color: #f59e0b; border-color: rgba(245,158,11,.25); background: rgba(245,158,11,.05); }

/* ── Provider cards (Uber-style list rows) ── */
.pcard {
    background: #08090f; border: 1px solid #0f1420;
    border-radius: 16px; padding: 20px 22px; margin-bottom: 10px;
    display: flex; align-items: center; gap: 20px;
    position: relative; overflow: hidden;
}
.pcard-accent { position: absolute; left: 0; top: 0; bottom: 0; width: 3px; border-radius: 16px 0 0 16px; }
.pcard-icon  { font-size: 26px; flex-shrink: 0; width: 36px; text-align: center; }
.pcard-body  { flex: 1; min-width: 0; }
.pcard-name  { font-size: 15px; font-weight: 600; color: #e2e8f0; margin-bottom: 2px; }
.pcard-meta  { font-size: 12px; color: #334155; }
.pcard-tags  { display: flex; gap: 5px; flex-wrap: wrap; margin-top: 6px; }
.pcard-right { text-align: right; flex-shrink: 0; }
.pcard-fare  { font-size: 24px; font-weight: 700; color: #f8fafc; font-family: 'Space Mono', monospace; line-height: 1; }
.pcard-time  { font-size: 11px; color: #334155; margin-top: 4px; }

/* Score mini bars on list card */
.mini-bars { display: flex; flex-direction: column; gap: 5px; width: 100px; flex-shrink: 0; }
.mini-row  { display: flex; align-items: center; gap: 6px; }
.mini-lbl  { font-size: 9px; color: #1e293b; width: 26px; text-align: right; text-transform: uppercase; letter-spacing: .04em; }
.mini-track { flex: 1; height: 3px; background: #0d1120; border-radius: 99px; overflow: hidden; }
.mini-fill  { height: 100%; border-radius: 99px; }

/* ── Section header ── */
.sec { margin-top: 32px; margin-bottom: 16px; padding-bottom: 10px; border-bottom: 1px solid #0f1420; }
.sec-ey { font-size: 10px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; color: #22d3ee; margin-bottom: 3px; }
.sec-tt { font-size: 17px; font-weight: 600; color: #cbd5e1; }

/* ── Fare spread ── */
.spread-card {
    background: #08090f; border: 1px solid #0f1420;
    border-radius: 16px; padding: 24px 28px;
}
.spread-row { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }
.spread-label { font-size: 12px; color: #475569; width: 100px; text-align: right; flex-shrink: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.spread-track { flex: 1; height: 7px; background: #0d1120; border-radius: 99px; overflow: hidden; }
.spread-fill  { height: 100%; border-radius: 99px; }
.spread-fare  { font-size: 13px; font-family: 'Space Mono', monospace; color: #64748b; width: 56px; text-align: right; flex-shrink: 0; }
.spread-score { font-size: 10px; color: #22d3ee; width: 24px; text-align: right; flex-shrink: 0; font-family: 'Space Mono', monospace; }
.spread-hint  { font-size: 10px; color: #0f1a2a; margin-top: 8px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# IMPORTS (after page config)
# ─────────────────────────────────────────────────────────────────────────────
from utils.pricing import estimate_all_providers, PROVIDER_CONFIGS
from utils.scoring import score_all, rank_by_preference, tag_recommendations
from utils.charts import (
    fare_comparison_bar, time_comparison_bar,
    surge_impact_chart, distance_vs_price_scatter, avg_fare_by_hour,
)

# ─────────────────────────────────────────────────────────────────────────────
# DATASET LOADING
# ─────────────────────────────────────────────────────────────────────────────
DATASET_PATH = "data/rideprice.zip"

COL_SYNONYMS = {
    "distance": ["distance", "distance_miles", "trip_distance", "dist"],
    "source":   ["source", "pickup", "origin", "start", "cab_type_source"],
    "dest":     ["destination", "dest", "dropoff", "end", "target"],
    "price":    ["price", "fare", "fare_amount", "total_fare", "cost"],
    "cab_type": ["cab_type", "provider", "service", "ride_type", "type"],
    "surge":    ["surge_multiplier", "surge", "multiplier"],
    "hour":     ["hour", "pickup_hour", "hour_of_day"],
}


def _col(df, key):
    for c in COL_SYNONYMS.get(key, []):
        if c in df.columns:
            return c
    return None


@st.cache_data
def load_dataset(path: str) -> pd.DataFrame | None:
    if not os.path.exists(path):
        return None
    try:
        ext = os.path.splitext(path)[1].lower()
        if ext == ".zip":
            with zipfile.ZipFile(path) as z:
                csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                xlsxs = [n for n in z.namelist() if n.lower().endswith(".xlsx")]
                if csvs:
                    with z.open(csvs[0]) as f:
                        try:    df = pd.read_csv(f, encoding="utf-8")
                        except: df = pd.read_csv(f, encoding="latin-1")
                elif xlsxs:
                    with z.open(xlsxs[0]) as f:
                        xl = pd.ExcelFile(f)
                        df = pd.concat([xl.parse(s) for s in xl.sheet_names])
                else:
                    return None
        elif ext in (".xlsx", ".xls"):
            xl = pd.ExcelFile(path)
            df = pd.concat([xl.parse(s) for s in xl.sheet_names])
        else:
            try:    df = pd.read_csv(path, encoding="utf-8")
            except: df = pd.read_csv(path, encoding="latin-1")

        dc, pc = _col(df, "distance"), _col(df, "price")
        if dc: df = df[df[dc] > 0].dropna(subset=[dc])
        if pc: df = df[df[pc] > 0].dropna(subset=[pc])
        return df.reset_index(drop=True)
    except Exception as e:
        st.warning(f"Dataset error: {e}")
        return None


@st.cache_data
def build_route_map(df: pd.DataFrame) -> dict:
    sc, dc, distc = _col(df, "source"), _col(df, "dest"), _col(df, "distance")
    if not all([sc, dc, distc]):
        return {}
    grp = df.groupby([sc, dc])[distc].median().reset_index()
    return {
        (str(r[sc]).strip().lower(), str(r[dc]).strip().lower()): round(float(r[distc]), 2)
        for _, r in grp.iterrows()
    }


_df    = load_dataset(DATASET_PATH)
_rmap  = build_route_map(_df) if _df is not None else {}
_sc    = _col(_df, "source") if _df is not None else None
_dc    = _col(_df, "dest")   if _df is not None else None
_LOCS  = sorted(set(
    list(_df[_sc].dropna().unique()) + list(_df[_dc].dropna().unique())
)) if (_df is not None and _sc and _dc) else []

_FALLBACK = {
    ("downtown","airport"): 14.2, ("airport","downtown"): 14.2,
    ("downtown","midtown"): 3.8,  ("midtown","downtown"): 3.8,
    ("home","office"): 6.5,       ("office","home"): 6.5,
    ("station","hotel"): 2.1,     ("hotel","station"): 2.1,
}


def get_distance(pickup: str, dest: str) -> float:
    k = (pickup.strip().lower(), dest.strip().lower())
    if k in _rmap:       return _rmap[k]
    if k in _FALLBACK:   return _FALLBACK[k]
    rng = random.Random(hash(pickup.lower() + dest.lower()) % 10_000)
    return round(rng.uniform(1.5, 18.0), 2)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:6px 0 20px'>
        <div style='font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:#22d3ee;font-weight:700'>Fare Engine</div>
        <div style='font-size:22px;font-weight:700;color:#f8fafc;letter-spacing:-.02em;margin-top:3px'>RideIQ</div>
    </div>""", unsafe_allow_html=True)

    if _df is not None:
        st.markdown(f"<div style='font-size:11px;color:#4ade80;background:rgba(74,222,128,.06);border:1px solid rgba(74,222,128,.2);border-radius:6px;padding:6px 10px;margin-bottom:16px'>✦ {len(_df):,} trips loaded</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div style='font-size:11px;color:#f59e0b;background:rgba(245,158,11,.06);border:1px solid rgba(245,158,11,.2);border-radius:6px;padding:6px 10px;margin-bottom:16px'>No dataset · formula mode</div>", unsafe_allow_html=True)

    st.markdown("<div style='font-size:12px;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px'>Route</div>", unsafe_allow_html=True)

    if _LOCS:
        pickup      = st.selectbox("From", _LOCS, index=0, label_visibility="collapsed")
        destination = st.selectbox("To",   _LOCS, index=min(1, len(_LOCS)-1), label_visibility="collapsed")
        st.caption(f"From · **{pickup}** → **{destination}**")
    else:
        pickup      = st.text_input("From", value="Downtown",  label_visibility="collapsed", placeholder="Pickup")
        destination = st.text_input("To",   value="Airport", label_visibility="collapsed", placeholder="Destination")
        st.caption(f"**{pickup}** → **{destination}**")

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:12px;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px;margin-top:16px'>Conditions</div>", unsafe_allow_html=True)

    hour    = st.slider("Departure time", 0, 23, 17, format="%d:00")
    traffic = st.select_slider("Traffic", ["low","moderate","high","gridlock"], value="moderate")

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:12px;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px;margin-top:16px'>Sort by</div>", unsafe_allow_html=True)

    preference = st.radio(
        "Sort by", ["best_value","cheapest","fastest"], index=0,
        label_visibility="collapsed",
        format_func=lambda x: {"best_value":"💎  Best Value","cheapest":"🏆  Cheapest","fastest":"⚡  Fastest"}[x],
    )

    st.markdown("<hr style='border-color:#131926;margin:20px 0'>", unsafe_allow_html=True)

    use_custom = st.checkbox("Set custom distance")
    custom_dist = st.number_input("Miles", 0.1, 100.0, 10.0, 0.5) if use_custom else None

    st.markdown("<div style='font-size:10px;color:#1e293b;margin-top:12px;line-height:1.7'>Estimates use published pricing structures,<br>not live provider APIs.</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# COMPUTE
# ─────────────────────────────────────────────────────────────────────────────
distance  = custom_dist if use_custom and custom_dist else get_distance(pickup, destination)
estimates = estimate_all_providers(distance, traffic, hour)
ranked    = rank_by_preference(estimates, preference)
scores    = score_all(estimates)
tags      = tag_recommendations(estimates)

cheapest  = min(estimates, key=lambda e: e.total_fare)
fastest   = min(estimates, key=lambda e: e.total_time_minutes)
top       = ranked[0]
top_score = scores[top.provider]

avg_fare  = sum(e.total_fare for e in estimates) / len(estimates)
max_fare  = max(e.total_fare for e in estimates)
savings   = max_fare - cheapest.total_fare
hour_lbl  = f"{hour % 12 or 12}{'am' if hour < 12 else 'pm'}"

# Fare range for normalised bar
fare_range_pct = lambda f: round((f - cheapest.total_fare) / max(max_fare - cheapest.total_fare, 0.01) * 100)


# ─────────────────────────────────────────────────────────────────────────────
# TOPBAR
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class='topbar'>
  <div class='logo'>
    <div class='logo-mark'>🚕</div>
    <div>
      <div class='logo-text'>RideIQ</div>
      <div class='logo-sub'>Fare Comparison Engine</div>
    </div>
  </div>
  <div class='route-crumb'>
    <span class='route-dot'></span>
    <strong>{pickup}</strong>
    <span style='color:#1e293b'>→</span>
    <strong>{destination}</strong>
    <span style='color:#0f1420'>·</span>
    <span>{distance:.1f} mi · {hour_lbl} · {traffic}</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# BEST PICK HERO
# ─────────────────────────────────────────────────────────────────────────────

# Build a plain-English reason sentence
def best_pick_reason(est, score, pref):
    parts = []
    if score.is_cheapest:   parts.append("cheapest option")
    if score.is_fastest:    parts.append("fastest door-to-door")
    if score.is_best_value: parts.append("best price-to-time ratio")
    if not parts:
        if pref == "cheapest": parts.append("lowest fare for this route")
        elif pref == "fastest": parts.append("shortest total trip time")
        else: parts.append("strongest balance of price and time")
    reason_str = " · ".join(parts[:2])
    surge_note = f" Surge active ({est.surge_multiplier}x)." if est.surge_multiplier > 1.0 else ""
    return f"{reason_str.capitalize()}.{surge_note}"

reason = best_pick_reason(top, top_score, preference)
fare_lo = round(top.total_fare * 0.95, 2)
fare_hi = round(top.total_fare * 1.08, 2)

# Score bars HTML
def score_bar_html(label, pct, color):
    return f"""
    <div class='score-row'>
      <div class='score-row-label'>{label}</div>
      <div class='score-track'><div class='score-fill' style='width:{pct}%;background:{color}'></div></div>
      <div class='score-num'>{pct}</div>
    </div>"""

score_bars = (
    score_bar_html("Price",  top_score.price_score, "#4ade80") +
    score_bar_html("Speed",  top_score.speed_score, "#38bdf8") +
    score_bar_html("Value",  top_score.value_score, "#a78bfa")
)

tag_html_hero = ""
if top_score.is_cheapest:   tag_html_hero += "<span class='tag tag-c'>🏆 Cheapest</span>"
if top_score.is_fastest:    tag_html_hero += "<span class='tag tag-f'>⚡ Fastest</span>"
if top_score.is_best_value: tag_html_hero += "<span class='tag tag-v'>💎 Best Value</span>"
if top.surge_multiplier > 1: tag_html_hero += f"<span class='tag tag-s'>⚡ {top.surge_multiplier}x Surge</span>"

col_hero, col_scores = st.columns([3, 2])

with col_hero:
    st.markdown(f"""
    <div class='best-pick'>
      <div class='best-pick-label'>Recommended · {top.icon} {top.provider}</div>
      <div class='tags' style='margin-bottom:12px'>{tag_html_hero}</div>
      <div class='best-pick-fare'>${top.total_fare:.2f}</div>
      <div class='best-pick-range'>Typical range ${fare_lo:.2f} – ${fare_hi:.2f}</div>
      <div class='best-pick-reason' style='margin-top:10px'>{reason}</div>
      <div class='best-pick-stats'>
        <div class='bps-item'><div class='bps-label'>Ride</div><div class='bps-val'>{top.duration_minutes:.0f} min</div></div>
        <div class='bps-item'><div class='bps-label'>Wait</div><div class='bps-val'>{top.wait_minutes:.0f} min</div></div>
        <div class='bps-item'><div class='bps-label'>Door-to-door</div><div class='bps-val'>{top.total_time_minutes:.0f} min</div></div>
        <div class='bps-item'><div class='bps-label'>Category</div><div class='bps-val'>{top.category}</div></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

with col_scores:
    st.markdown(f"""
    <div class='score-panel'>
      <div class='score-panel-title'>Score Breakdown</div>
      <div class='score-panel-sub'>Relative to this route · 100 = best in field</div>
      {score_bars}
      <div class='score-note'>
        Value score = 60% price efficiency<br>+ 40% time efficiency
      </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# KPI ROW
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class='kpi-row'>
  <div class='kpi'>
    <div class='kpi-lbl'>Best Fare</div>
    <div class='kpi-val'>${cheapest.total_fare:.2f}</div>
    <div class='kpi-sub'>{cheapest.provider}</div>
  </div>
  <div class='kpi'>
    <div class='kpi-lbl'>Avg Fare</div>
    <div class='kpi-val'>${avg_fare:.2f}</div>
    <div class='kpi-sub'>across {len(estimates)} providers</div>
  </div>
  <div class='kpi'>
    <div class='kpi-lbl'>Quickest Wait</div>
    <div class='kpi-val'>{fastest.wait_minutes:.0f} min</div>
    <div class='kpi-sub'>{fastest.provider}</div>
  </div>
  <div class='kpi'>
    <div class='kpi-lbl'>Potential Saving</div>
    <div class='kpi-val'>${savings:.2f}</div>
    <div class='kpi-sub'>vs most expensive</div>
  </div>
  <div class='kpi'>
    <div class='kpi-lbl'>Surge Active</div>
    <div class='kpi-val'>{'Yes' if top.surge_multiplier > 1 else 'No'}</div>
    <div class='kpi-sub'>{top.surge_multiplier}x multiplier</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# ALL PROVIDERS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class='sec'>
  <div class='sec-ey'>All Options</div>
  <div class='sec-tt'>Compare Providers</div>
</div>
""", unsafe_allow_html=True)

CARD_ACCENTS = {
    "UberX": "#e2e8f0", "Lyft": "#f472b6", "Taxi": "#fbbf24",
    "UberBlack": "#818cf8", "Lyft Lux": "#a78bfa",
}


def mini_bar(label, pct, color):
    return f"""<div class='mini-row'>
      <div class='mini-lbl'>{label}</div>
      <div class='mini-track'><div class='mini-fill' style='width:{pct}%;background:{color}'></div></div>
    </div>"""


def list_card_tags(s, est):
    h = ""
    if s.is_cheapest:   h += "<span class='tag tag-c'>Cheapest</span>"
    if s.is_fastest:    h += "<span class='tag tag-f'>Fastest</span>"
    if s.is_best_value: h += "<span class='tag tag-v'>Best Value</span>"
    if est.surge_multiplier > 1: h += f"<span class='tag tag-s'>{est.surge_multiplier}x surge</span>"
    return h


cards_html = ""
for est in ranked:
    s = scores[est.provider]
    accent = CARD_ACCENTS.get(est.provider, "#22d3ee")
    tags_html = list_card_tags(s, est)
    bars = (
        mini_bar("Price", s.price_score, "#4ade80") +
        mini_bar("Speed", s.speed_score, "#38bdf8") +
        mini_bar("Value", s.value_score, "#a78bfa")
    )
    cards_html += f"""
    <div class='pcard'>
      <div class='pcard-accent' style='background:{accent}'></div>
      <div class='pcard-icon'>{est.icon}</div>
      <div class='pcard-body'>
        <div class='pcard-name'>{est.provider}</div>
        <div class='pcard-meta'>{est.category} &nbsp;·&nbsp; {est.duration_minutes:.0f} min ride + {est.wait_minutes:.0f} min wait = {est.total_time_minutes:.0f} min total</div>
        <div class='pcard-tags'>{tags_html}</div>
      </div>
      <div class='mini-bars'>{bars}</div>
      <div class='pcard-right'>
        <div class='pcard-fare'>${est.total_fare:.2f}</div>
        <div class='pcard-time'>est. fare</div>
      </div>
    </div>"""

st.markdown(cards_html, unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# FARE RANGE VISUALISER
# Build complete spread HTML as a single string, then render once
def _build_spread(estimates, scores, accents, range_fn):
    rows = []
    for est in sorted(estimates, key=lambda e: e.total_fare):
        s   = scores[est.provider]
        pct = max(4, range_fn(est.total_fare))
        acc = accents.get(est.provider, "#22d3ee")
        rows.append(
            f"<div class='spread-row'>"
            f"<div class='spread-label'>{est.icon} {est.provider}</div>"
            f"<div class='spread-track'><div class='spread-fill' style='width:{pct}%;background:{acc}'></div></div>"
            f"<div class='spread-fare'>${est.total_fare:.2f}</div>"
            f"<div class='spread-score'>{s.value_score}</div>"
            f"</div>"
        )
    inner = "".join(rows)
    return (
        "<div class='sec'>"
        "<div class='sec-ey'>Price Range</div>"
        "<div class='sec-tt'>Fare Spread</div>"
        "</div>"
        "<div class='spread-card'>"
        "<div style='display:flex;justify-content:space-between;font-size:10px;color:#0f1a2a;margin-bottom:14px'>"
        "<span>cheapest ←</span>"
        "<span style='color:#22d3ee'>score →</span>"
        "</div>"
        + inner +
        "<div class='spread-hint'>Score = value index 0–100 · 60% price + 40% time efficiency</div>"
        "</div>"
    )

st.markdown(_build_spread(estimates, scores, CARD_ACCENTS, fare_range_pct), unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# FARE BREAKDOWN TABLE (collapsible)
# ─────────────────────────────────────────────────────────────────────────────
with st.expander("Fare Breakdown — see what's inside each estimate"):
    rows = []
    for e in ranked:
        rows.append({
            "Provider": f"{e.icon}  {e.provider}",
            "Base": f"${e.base_fare:.2f}",
            "Distance": f"${e.distance_charge:.2f}",
            "Time": f"${e.time_charge:.2f}",
            "Fees": f"${e.service_fee:.2f}",
            "Surge": f"{e.surge_multiplier:.1f}×",
            "Total": f"${e.total_fare:.2f}",
            "Value Score": scores[e.provider].value_score,
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────────────────────────────────────
# ANALYTICS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class='sec'>
  <div class='sec-ey'>Analytics</div>
  <div class='sec-tt'>Pricing Intelligence</div>
</div>
""", unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1: st.plotly_chart(fare_comparison_bar(estimates),  use_container_width=True)
with c2: st.plotly_chart(time_comparison_bar(estimates),  use_container_width=True)

c3, c4 = st.columns(2)
with c3: st.plotly_chart(surge_impact_chart(distance, hour),          use_container_width=True)
with c4: st.plotly_chart(distance_vs_price_scatter(hour, traffic),    use_container_width=True)

st.plotly_chart(avg_fare_by_hour(distance, traffic), use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# DATASET SECTION (only if data loaded)
# ─────────────────────────────────────────────────────────────────────────────
if _df is not None:
    import plotly.express as px

    pc   = _col(_df, "price")
    dc   = _col(_df, "distance")
    cabc = _col(_df, "cab_type")
    sgc  = _col(_df, "surge")

    st.markdown("""
    <div class='sec'>
      <div class='sec-eyebrow'>Dataset</div>
      <div class='sec-title'>Real Trip Data</div>
    </div>
    """, unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Trips in dataset", f"{len(_df):,}")
    m2.metric("Avg fare",     f"${_df[pc].mean():.2f}"   if pc   else "—")
    m3.metric("Avg distance", f"{_df[dc].mean():.1f} mi" if dc   else "—")
    m4.metric("Providers",    str(_df[cabc].nunique())    if cabc else "—")

    d1, d2 = st.columns(2)

    if cabc and pc:
        avg_real = _df.groupby(cabc)[pc].mean().reset_index().sort_values(pc, ascending=False)
        fig_r = px.bar(avg_real, x=cabc, y=pc, color_discrete_sequence=["#22d3ee"],
                       labels={cabc: "Provider", pc: "Avg Fare ($)"})
        fig_r.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8", family="Outfit"),
            title=dict(text="Avg Fare by Provider (real data)", font=dict(color="#e2e8f0", size=14)),
            margin=dict(l=0, r=0, t=36, b=0),
        )
        fig_r.update_yaxes(tickprefix="$", gridcolor="#131926")
        fig_r.update_xaxes(showgrid=False)
        d1.plotly_chart(fig_r, use_container_width=True)

    if dc:
        fig_d = px.histogram(_df[_df[dc] <= 20], x=dc, nbins=40,
                             color_discrete_sequence=["#818cf8"],
                             labels={dc: "Distance (miles)"})
        fig_d.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8", family="Outfit"),
            title=dict(text="Trip Distance Distribution", font=dict(color="#e2e8f0", size=14)),
            margin=dict(l=0, r=0, t=36, b=0), bargap=0.05,
        )
        fig_d.update_yaxes(gridcolor="#131926")
        fig_d.update_xaxes(showgrid=False)
        d2.plotly_chart(fig_d, use_container_width=True)

    if sgc and pc and cabc:
        sample = _df.sample(min(2000, len(_df)), random_state=42)
        fig_s = px.scatter(sample, x=sgc, y=pc, color=cabc, opacity=0.4,
                           labels={sgc: "Surge Multiplier", pc: "Fare ($)", cabc: "Provider"},
                           color_discrete_sequence=["#22d3ee","#f472b6","#fbbf24","#818cf8","#a78bfa"])
        fig_s.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8", family="Outfit"),
            title=dict(text="Surge vs Actual Fare", font=dict(color="#e2e8f0", size=14)),
            margin=dict(l=0, r=0, t=36, b=0),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
        )
        fig_s.update_yaxes(tickprefix="$", gridcolor="#131926")
        fig_s.update_xaxes(showgrid=False)
        st.plotly_chart(fig_s, use_container_width=True)

    with st.expander("Raw data sample (100 rows)"):
        st.dataframe(_df.head(100), use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='margin-top:48px;padding-top:20px;border-top:1px solid #0f1420;display:flex;justify-content:space-between;align-items:center'>
  <div style='font-size:12px;font-weight:600;color:#1e293b;letter-spacing:-.01em'>RideIQ</div>
  <div style='font-size:11px;color:#131926'>Fare estimates use published pricing structures · not official provider APIs</div>
</div>
""", unsafe_allow_html=True)