"""
utils/charts.py — Plotly chart builders for RideIQ analytics.
BASE_LAYOUT never contains legend/xaxis/yaxis to avoid duplicate-kwarg errors.
Each chart calls update_layout(**BASE_LAYOUT) then update_legend/update_xaxes/update_yaxes separately.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.pricing import estimate_all_providers, SURGE_BY_TRAFFIC

# ── Shared theme ──────────────────────────────────────────────────────────────
BG         = "rgba(0,0,0,0)"
GRID       = "#131926"
FONT       = "Outfit, sans-serif"
FONT_COLOR = "#64748b"
TITLE_COLOR = "#cbd5e1"

# BASE_LAYOUT intentionally has NO legend / xaxis / yaxis keys.
BASE_LAYOUT = dict(
    paper_bgcolor=BG,
    plot_bgcolor=BG,
    font=dict(family=FONT, color=FONT_COLOR, size=12),
    margin=dict(l=4, r=4, t=48, b=4),
    hoverlabel=dict(bgcolor="#0f1929", font_color="#e2e8f0", font_family=FONT),
)

LEGEND_TOP = dict(
    orientation="h", yanchor="bottom", y=1.04,
    xanchor="right", x=1,
    bgcolor=BG, font=dict(color="#94a3b8", size=11),
    bordercolor="rgba(0,0,0,0)",
)

PROVIDER_COLORS = {
    "UberX":     "#e2e8f0",
    "Lyft":      "#f472b6",
    "Taxi":      "#fbbf24",
    "UberBlack": "#818cf8",
    "Lyft Lux":  "#a78bfa",
}

# Softer palette for stacked segments
STACK_COLORS = ["#1e3a5f", "#2d4f7c", "#22d3ee"]


def _title(text):
    return dict(text=text, font=dict(color=TITLE_COLOR, size=14, family=FONT), x=0, xanchor="left")


# ─────────────────────────────────────────────────────────────────────────────

def fare_comparison_bar(estimates) -> go.Figure:
    """Stacked bar: fare components per provider — Uber-app style."""
    providers = [e.provider for e in estimates]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Base + Distance",
        x=providers,
        y=[e.base_fare + e.distance_charge for e in estimates],
        marker=dict(color="#1e3a5f", cornerradius=4),
        hovertemplate="%{x}<br>Base + Distance: $%{y:.2f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Time Charge",
        x=providers,
        y=[e.time_charge for e in estimates],
        marker=dict(color="#2d4f7c", cornerradius=4),
        hovertemplate="%{x}<br>Time: $%{y:.2f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Fees & Surge",
        x=providers,
        y=[round(e.total_fare - e.base_fare - e.distance_charge - e.time_charge, 2) for e in estimates],
        marker=dict(color="#22d3ee", cornerradius=4),
        hovertemplate="%{x}<br>Fees & Surge: $%{y:.2f}<extra></extra>",
    ))

    fig.update_layout(**BASE_LAYOUT, barmode="stack", title=_title("Fare Breakdown"), showlegend=True)
    fig.update_layout(legend=LEGEND_TOP)
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#64748b"), linecolor="rgba(0,0,0,0)")
    fig.update_yaxes(tickprefix="$", gridcolor=GRID, tickfont=dict(color="#64748b"), linecolor="rgba(0,0,0,0)", zeroline=False)
    return fig


def time_comparison_bar(estimates) -> go.Figure:
    """Stacked bar: wait + ride time per provider."""
    providers = [e.provider for e in estimates]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Wait",
        x=providers,
        y=[e.wait_minutes for e in estimates],
        marker=dict(color="#1e3a5f", cornerradius=4),
        hovertemplate="%{x}<br>Wait: %{y:.0f} min<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Ride",
        x=providers,
        y=[e.duration_minutes for e in estimates],
        marker=dict(color="#22d3ee", cornerradius=4),
        hovertemplate="%{x}<br>Ride: %{y:.0f} min<extra></extra>",
    ))

    fig.update_layout(**BASE_LAYOUT, barmode="stack", title=_title("Door-to-Door Time (min)"), showlegend=True)
    fig.update_layout(legend=LEGEND_TOP)
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#64748b"), linecolor="rgba(0,0,0,0)")
    fig.update_yaxes(gridcolor=GRID, tickfont=dict(color="#64748b"), linecolor="rgba(0,0,0,0)", zeroline=False)
    return fig


def surge_impact_chart(distance_miles: float, hour: int) -> go.Figure:
    """Line chart: how surge/traffic level affects each provider's fare."""
    traffic_levels = ["low", "moderate", "high", "gridlock"]
    surge_vals     = [SURGE_BY_TRAFFIC[t] for t in traffic_levels]
    x_labels       = [f"{s}×" for s in surge_vals]

    fig = go.Figure()
    for provider, color in PROVIDER_COLORS.items():
        fares = [
            next(e for e in estimate_all_providers(distance_miles, t, hour) if e.provider == provider).total_fare
            for t in traffic_levels
        ]
        fig.add_trace(go.Scatter(
            x=x_labels, y=fares, name=provider,
            line=dict(color=color, width=2.5),
            mode="lines+markers",
            marker=dict(size=7, color=color, line=dict(color="#07090f", width=2)),
            hovertemplate=f"{provider}<br>Surge %{{x}}<br>${{y:.2f}}<extra></extra>",
        ))

    fig.update_layout(**BASE_LAYOUT, title=_title("Fare vs Surge Multiplier"), showlegend=True)
    fig.update_layout(legend=LEGEND_TOP)
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#64748b"), title_text="Surge level", title_font=dict(color="#334155", size=11))
    fig.update_yaxes(tickprefix="$", gridcolor=GRID, tickfont=dict(color="#64748b"), zeroline=False)
    return fig


def distance_vs_price_scatter(hour: int = 14, traffic: str = "moderate") -> go.Figure:
    """Line chart: how fare scales with distance, per provider."""
    distances = np.linspace(0.5, 25, 35)
    fig = go.Figure()

    for provider, color in PROVIDER_COLORS.items():
        fares = [
            next(e for e in estimate_all_providers(d, traffic, hour) if e.provider == provider).total_fare
            for d in distances
        ]
        fig.add_trace(go.Scatter(
            x=distances, y=fares, name=provider,
            mode="lines",
            line=dict(color=color, width=2.5),
            fill="tozeroy",
            fillcolor="rgba(0,0,0,0.03)",
            hovertemplate=f"{provider}<br>%{{x:.1f}} mi → $%{{y:.2f}}<extra></extra>",
        ))

    fig.update_layout(**BASE_LAYOUT, title=_title("Fare by Distance"), showlegend=True)
    fig.update_layout(legend=LEGEND_TOP)
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#64748b"), title_text="Distance (miles)", title_font=dict(color="#334155", size=11))
    fig.update_yaxes(tickprefix="$", gridcolor=GRID, tickfont=dict(color="#64748b"), zeroline=False)
    return fig


def avg_fare_by_hour(distance_miles: float = 5.0, traffic: str = "moderate") -> go.Figure:
    """Line chart: fare by hour of day — shows rush-hour surge clearly."""
    hours = list(range(0, 24))
    fig = go.Figure()

    # Rush-hour shading
    for shade_range, label in [((6, 9), "Morning rush"), ((16, 20), "Evening rush")]:
        fig.add_vrect(
            x0=shade_range[0], x1=shade_range[1],
            fillcolor="rgba(245,158,11,0.04)",
            layer="below", line_width=0,
            annotation_text=label,
            annotation_position="top left",
            annotation_font=dict(color="#78350f", size=10),
        )

    for provider, color in PROVIDER_COLORS.items():
        fares = [
            next(e for e in estimate_all_providers(distance_miles, traffic, h) if e.provider == provider).total_fare
            for h in hours
        ]
        fig.add_trace(go.Scatter(
            x=hours, y=fares, name=provider,
            mode="lines",
            line=dict(color=color, width=2),
            hovertemplate=f"{provider}<br>%{{x}}:00 → $%{{y:.2f}}<extra></extra>",
        ))

    tick_vals = list(range(0, 24, 3))
    tick_text = ["12am","3am","6am","9am","12pm","3pm","6pm","9pm"]

    fig.update_layout(**BASE_LAYOUT, title=_title(f"Fare by Hour of Day · {distance_miles:.0f}-mile trip"), showlegend=True)
    fig.update_layout(legend=LEGEND_TOP)
    fig.update_xaxes(tickvals=tick_vals, ticktext=tick_text, showgrid=False, tickfont=dict(color="#64748b"))
    fig.update_yaxes(tickprefix="$", gridcolor=GRID, tickfont=dict(color="#64748b"), zeroline=False)
    return fig