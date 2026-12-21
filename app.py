import html, json, os, re, urllib.parse, urllib.request
import numpy as np
from datetime import date
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import db, model

st.set_page_config("AcciTrend", "🚧", layout="wide")
YELLOW, RED, GREEN = "#FFC400", "#FF5A4E", "#3FB68B"
COLORS = {"Low": GREEN, "Medium": YELLOW, "High": RED}
APP_DIR = os.path.dirname(os.path.abspath(__file__))

FALLBACK_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Overpass:wght@400;600;800;900&display=swap');
h1,h2,h3,p,label,button,[data-testid="stMetricValue"]{font-family:Overpass,system-ui,sans-serif!important}
.block-container{padding-top:4.5rem;max-width:1300px}
.sign{background:#FFC400;color:#1F2429;border-radius:14px;padding:20px 26px;border:3px solid #1F2429;outline:4px solid #FFC400}
.sign h1{color:#1F2429;margin:0;padding:0;font-size:2.6rem;font-weight:900}
.sign-sub,.sign-meta-note{color:#262C33}
.sign-badge{display:inline-block;background:#1F2429;color:#FFC400;padding:4px 10px;border-radius:6px;font-weight:800;margin-top:6px}
.lane{height:5px;margin:16px 0;background:repeating-linear-gradient(90deg,#F5F7F8 0 38px,transparent 38px 66px)}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0}
.kpi-card,.lb-card,.insight-bar,.panel-card,.app-footer,[data-testid="stMetric"]{background:#2B3138;border:1px solid #3B434D;border-radius:10px;padding:14px 16px}
.kpi-card,.insight-bar,[data-testid="stMetric"]{border-left:5px solid #FFC400}
.kpi-value{font-size:1.8rem;font-weight:800}
.kpi-label,.lb-meta,.section-sub,.footer-meta,.insight-note{color:#AEB7C2;font-size:.85rem}
.lb-list{display:flex;flex-direction:column;gap:8px;margin-top:8px}
.lb-card{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.lb-right{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.risk-chip{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.78rem;font-weight:700;border:1px solid #8D98A5}
.risk-high{color:#FF8C82;border-color:#FF5A4E}
.risk-medium{color:#FFD95A;border-color:#FFC400}
.risk-low{color:#65D9AE;border-color:#3FB68B}
.app-footer{margin-top:28px;border-top:3px solid #FFC400;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
.state-card{background:#2B3138;border:1px dashed #4B5561;border-radius:10px;padding:20px;text-align:center}
.side-panel,.st-key-map_side_panel{background:#2B3138;border:1px solid #3B434D;border-top:4px solid #FFC400;border-radius:10px;padding:16px;margin-bottom:12px}
.st-key-map_side_panel .side-panel{background:transparent;border:none;padding:0;margin:0}
.side-stat-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:10px 0}
.side-stat,.side-mini-row{background:#242A30;border:1px solid #3B434D;border-radius:8px;padding:10px}
.side-mini-list{display:flex;flex-direction:column;gap:7px;margin-top:10px}
.side-mini-row{display:flex;justify-content:space-between;gap:8px}
.side-chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.side-kicker{color:#FFC400;font-size:.75rem;font-weight:800;text-transform:uppercase}
.side-title{font-size:1.3rem;font-weight:900}
.side-stat-val{font-size:1.4rem;font-weight:900}
.side-subtitle,.side-stat-label,.side-stat-note,.side-spark-sub{color:#AEB7C2;font-size:.82rem}
.profile-card{background:#2B3138;border:1px solid #3B434D;border-top:4px solid #FFC400;border-radius:10px;padding:16px;margin-bottom:12px}
.profile-card-b{border-top-color:#5CB8FF}
.profile-kicker{color:#FFC400;font-size:.75rem;font-weight:800;text-transform:uppercase}
.profile-kicker-b{color:#5CB8FF}
.profile-title{font-size:1.35rem;font-weight:900;margin:2px 0}
.profile-sub,.profile-note,.chart-card-sub{color:#AEB7C2;font-size:.82rem}
.caveat-box{background:#2B3138;border:1px solid #FFC400;border-radius:8px;padding:10px 12px;margin-top:10px;font-size:.84rem}
.caveat-tag{color:#FFC400;font-weight:900;margin-right:6px}
.report-list{display:flex;flex-direction:column;gap:8px;margin-top:8px}
.report-card{background:#2B3138;border:1px solid #3B434D;border-left:4px solid #FFC400;border-radius:10px;padding:12px 14px}
.report-card-verified{border-left-color:#3FB68B}
.report-top,.report-badges{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
.report-meta,.admin-sub{color:#AEB7C2;font-size:.82rem}
.cond-tag{border:1px solid #4B5561;border-radius:999px;padding:2px 9px;font-size:.76rem;font-weight:700}
.badge-active{color:#7CE0FF;border-color:#5CB8FF}
.badge-upcoming{color:#C7D0DA;border-color:#AEB7C2}
.badge-expired{color:#8D98A5;border-color:#6C7682}
.admin-box{background:#242A30;border:1px solid #3B434D;border-radius:10px;padding:12px;margin-top:12px}
"""

def load_styles():
    css_path = os.path.join(APP_DIR, "styles.css")
    try:
        with open(css_path, "r", encoding="utf-8") as fh:
            css = fh.read()
        st.html(f"<style>{css}</style>")
    except OSError:
        st.html(f"<style>{FALLBACK_CSS}</style>")

load_styles()

ACRONYMS = {"HSR", "KG", "KR", "RT", "MICO"}

def format_station(name):
    if not isinstance(name, str):
        return "Unknown"
    parts = name.strip().split()
    out = []
    for p in parts:
        if "." in p:
            segs = [s.upper() if len(s) == 1 else s.title() for s in p.split(".")]
            out.append(".".join(segs))
        elif p.upper() in ACRONYMS:
            out.append(p.upper())
        else:
            out.append(p.title())
    # Clean paired single-letter initials like "K R Puram" -> "K.R. Puram"
    return re.sub(r"\b([A-Z])\s+([A-Z])\b", r"\1.\2.", " ".join(out))

def risk_chip(level, label_text=None):
    lvl = level if level in COLORS else "Unknown"
    cls = lvl.lower()
    txt = label_text if label_text is not None else f"{lvl} risk"
    return (f'<span class="risk-chip risk-{cls}">'
            f'<span class="risk-dot"></span>{html.escape(txt)}</span>')

def empty_state(title, body, error=False):
    cls = "state-card state-card-error" if error else "state-card"
    st.html(f'<div class="{cls}"><div class="state-title">{html.escape(title)}</div>'
            f'<div class="state-body">{html.escape(body)}</div></div>')

def show(fig, height=420):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_family="Overpass", font_color="#F5F7F8",
                      margin=dict(l=8, r=8, t=34, b=8))
    st.plotly_chart(fig, width="stretch")

@st.cache_data(show_spinner="Searching…")
def locate(place):
    q = urllib.parse.urlencode({"q": f"{place}, Bengaluru, India", "format": "json", "limit": 1})
    req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + q,
                                 headers={"User-Agent": "AcciTrend-student-project"})
    hit = json.load(urllib.request.urlopen(req, timeout=15))
    return (float(hit[0]["lat"]), float(hit[0]["lon"])) if hit else None

def km(lat, lon, pts):
    a, b = np.radians(lat), np.radians(pts.lat)
    h = np.sin((b - a) / 2)**2 + np.cos(a) * np.cos(b) * np.sin(np.radians(pts.lon - lon) / 2)**2
    return 12742 * np.arcsin(np.sqrt(h))

if not os.path.exists("data/accidents.csv"):
    empty_state("No accident data found", "Run `python prepare.py` to generate data/accidents.csv.", error=True)
    st.stop()

data = pd.read_csv("data/accidents.csv")
first, last = int(data.year.min()), int(data.year.max())
risk_history = st.cache_data(model.build)(data)
scores, matrices, latest, importance, eval_target = st.cache_data(model.train)(data)
target = last + 1
coords = pd.read_csv("data/coords.csv") if os.path.exists("data/coords.csv") else None

st.html(
    f'<div class="sign">'
    f'<div class="sign-main">'
    f'<span class="sign-eyebrow">Historical Records · Bengaluru</span>'
    f'<h1>AcciTrend</h1>'
    f'<p class="sign-sub">Where Bengaluru’s road accidents concentrated across police station areas. '
    f'Historical records only, not live traffic conditions.</p>'
    f'</div>'
    f'<div class="sign-meta">'
    f'<span class="sign-badge">{first}–{last}</span>'
    f'<span class="sign-meta-note">{data.station.nunique()} stations · {last - first + 1} years</span>'
    f'</div>'
    f'</div>'
    f'<div class="lane"></div>'
)

st.sidebar.html(
    f'<div class="sidebar-brand">'
    f'<span class="sidebar-brand-mark">AT</span>'
    f'<div class="sidebar-brand-text">'
    f'<div class="sidebar-brand-title">AcciTrend</div>'
    f'<div class="sidebar-brand-sub">Bengaluru · {first}–{last}</div>'
    f'</div></div>'
)
page = st.sidebar.radio("Go to", ["Overview", "Hotspot map", "Station profile",
                                  "Risk forecast", "Model evaluation", "Road reports"])
year = st.sidebar.select_slider("Year", sorted(data.year.unique()), value=last)
if year == 2024:
    st.sidebar.warning("2024 records fatal crashes, not total deaths. Do not compare 2024 directly with earlier death counts.")

now = data[data.year == year].copy()
now_risk = risk_history[risk_history.year == year][["station", "risk", "score"]]
now = now.merge(now_risk, on="station", how="left")
now["risk"] = now["risk"].fillna("Unknown")
prev = data[data.year == year - 1]
fatal_label = "Fatal crashes" if year == 2024 else "Deaths"

if page == "Overview":
    total_acc = int(now.accidents.sum())
    total_fat = int(now.fatalities.sum())
    top = now.nlargest(1, "accidents").iloc[0]
    high_fc_count = int((latest.predicted == "High").sum())

    # Auto-written headline insight
    station_note = ""
    if len(prev):
        prev_acc = int(prev.accidents.sum())
        diff = total_acc - prev_acc
        pct = (diff / prev_acc * 100) if prev_acc else 0.0
        if diff < 0:
            insight_main = f"Accidents fell {abs(pct):.1f}% from {year - 1} ({prev_acc:,} to {total_acc:,})."
            delta_badge = f'<span class="delta-good">▼ {abs(diff):,} ({abs(pct):.1f}%) vs {year - 1}</span>'
        elif diff > 0:
            insight_main = f"Accidents rose {pct:.1f}% from {year - 1} ({prev_acc:,} to {total_acc:,})."
            delta_badge = f'<span class="delta-bad">▲ {diff:,} (+{pct:.1f}%) vs {year - 1}</span>'
        else:
            insight_main = f"Accidents held steady compared with {year - 1} ({total_acc:,})."
            delta_badge = f'<span class="delta-neutral">No change vs {year - 1}</span>'
        if len(now) != len(prev):
            station_note = f"Note: {len(now)} stations reported in {year} vs. {len(prev)} in {year - 1}."
    else:
        insight_main = (f"Baseline year {year}: {total_acc:,} recorded accidents across "
                        f"{len(now)} Bengaluru traffic police stations.")
        delta_badge = f'<span class="delta-neutral">Earliest year in dataset</span>'

    note_html = f'<div class="insight-note">{html.escape(station_note)}</div>' if station_note else ""
    st.html(
        f'<div class="insight-bar">'
        f'<div class="insight-content">'
        f'<span class="insight-tag">Insight</span>'
        f'<div><div class="insight-text">{html.escape(insight_main)}</div>{note_html}</div>'
        f'</div>'
        f'<span class="insight-pill">Showing {year} · {len(now)} stations</span>'
        f'</div>'
    )

    # Fatalities sub-label (never compare 2024 fatal crashes with 2023 deaths)
    if year == 2024:
        fatal_sub = '<span class="delta-neutral">Fatal crashes (not deaths)</span>'
    elif len(prev):
        prev_fat = int(prev.fatalities.sum())
        fdiff = total_fat - prev_fat
        fpct = (fdiff / prev_fat * 100) if prev_fat else 0.0
        if fdiff < 0:
            fatal_sub = f'<span class="delta-good">▼ {abs(fdiff):,} ({abs(fpct):.1f}%) vs {year - 1}</span>'
        elif fdiff > 0:
            fatal_sub = f'<span class="delta-bad">▲ {fdiff:,} (+{fpct:.1f}%) vs {year - 1}</span>'
        else:
            fatal_sub = f'<span class="delta-neutral">No change vs {year - 1}</span>'
    else:
        fatal_sub = '<span class="delta-neutral">Earliest year in dataset</span>'

    top_name = format_station(top.station)
    top_share = (int(top.accidents) / total_acc * 100) if total_acc else 0.0

    # Big headline KPI cards
    st.html(
        f'<div class="kpi-grid">'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Accidents in {year}</div>'
        f'<div class="kpi-value">{total_acc:,}</div>'
        f'<div class="kpi-sub">{delta_badge}</div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{html.escape(fatal_label)} in {year}</div>'
        f'<div class="kpi-value">{total_fat:,}</div>'
        f'<div class="kpi-sub">{fatal_sub}</div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Busiest station ({year})</div>'
        f'<div class="kpi-value kpi-station">{html.escape(top_name)}</div>'
        f'<div class="kpi-sub"><span class="delta-neutral">{int(top.accidents):,} accidents · {top_share:.1f}% share</span></div>'
        f'</div>'
        f'<div class="kpi-card kpi-danger">'
        f'<div class="kpi-label">High-risk forecast ({target})</div>'
        f'<div class="kpi-value">{high_fc_count}</div>'
        f'<div class="kpi-sub"><span class="delta-bad">Predicted High risk for {target}</span></div>'
        f'</div>'
        f'</div>'
    )

    left, right = st.columns([1.22, 1], gap="large")
    with left:
        st.html(
            f'<div class="section-head">'
            f'<h3 class="section-title">Top 10 hotspots in {year}</h3>'
            f'<p class="section-sub">Ranked by recorded accidents. Chips show each station’s '
            f'risk class for {year} (yearly thirds of accidents + 3 × {fatal_label.lower()}).</p>'
            f'</div>'
        )
        top10 = now.sort_values(["accidents", "fatalities"], ascending=False).head(10).reset_index(drop=True)
        max_acc = max(int(top10.accidents.max()), 1)
        cards = []
        for idx, row in top10.iterrows():
            rank = idx + 1
            rank_cls = f"lb-rank lb-rank-{rank}" if rank <= 3 else "lb-rank"
            card_cls = "lb-card lb-top1" if rank == 1 else "lb-card"
            pct_bar = max(6, round(int(row.accidents) / max_acc * 100))
            fat_word = ("fatal crash" if int(row.fatalities) == 1 else "fatal crashes") if year == 2024 else ("death" if int(row.fatalities) == 1 else "deaths")
            chip = risk_chip(row.risk, f"{row.risk} risk in {year}")
            cards.append(
                f'<div class="{card_cls}">'
                f'<div class="{rank_cls}">#{rank}</div>'
                f'<div class="lb-main">'
                f'<div class="lb-station">{html.escape(format_station(row.station))}</div>'
                f'<div class="lb-meta">{int(row.fatalities):,} {fat_word} in {year}</div>'
                f'<div class="lb-bar-track"><div class="lb-bar-fill" style="width:{pct_bar}%"></div></div>'
                f'</div>'
                f'<div class="lb-right">'
                f'<div class="lb-count-row"><span class="lb-count">{int(row.accidents):,}</span>'
                f'<span class="lb-unit">accidents</span></div>'
                f'{chip}'
                f'</div>'
                f'</div>'
            )
        st.html(f'<div class="lb-list">{"".join(cards)}</div>')

    with right:
        st.html(
            f'<div class="section-head">'
            f'<h3 class="section-title">Accidents by year ({first}–{last})</h3>'
            f'<p class="section-sub">Citywide totals across reported stations. '
            f'Selected year ({year}) is highlighted.</p>'
            f'</div>'
        )
        t = data.groupby("year", as_index=False).agg(accidents=("accidents", "sum"), stations=("station", "nunique"))
        sel = t[t.year == year]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=t.year, y=t.accidents, mode="lines+markers",
            name="Accidents",
            line=dict(color=YELLOW, width=3),
            marker=dict(size=8, color=YELLOW, line=dict(color="#1F2429", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(255, 196, 0, 0.14)",
            customdata=t.stations,
            hovertemplate="<b>%{x}</b><br>Accidents: %{y:,}<br>Stations: %{customdata}<extra></extra>"
        ))
        if len(sel):
            fig.add_trace(go.Scatter(
                x=sel.year, y=sel.accidents, mode="markers+text",
                name=f"Selected ({year})",
                marker=dict(size=14, color=RED, line=dict(color="#F5F7F8", width=2)),
                text=[f"{int(sel.accidents.iloc[0]):,}"],
                textposition="top center",
                textfont=dict(color="#F5F7F8", size=12, family="Overpass"),
                hovertemplate=f"<b>{year} (selected)</b><br>Accidents: %{{y:,}}<extra></extra>"
            ))
        fig.update_layout(
            showlegend=False,
            xaxis=dict(title="", dtick=1, range=[first - 0.35, last + 0.35],
                       gridcolor="rgba(255,255,255,0.06)", fixedrange=True),
            yaxis=dict(title="Total accidents", gridcolor="rgba(255,255,255,0.08)",
                       range=[0, float(t.accidents.max()) * 1.18], fixedrange=True),
            hovermode="closest"
        )
        show(fig, height=340)

        # Selected-year risk class breakdown card (always text + color, never forecast)
        rc = now["risk"].value_counts().to_dict()
        n_high, n_med, n_low = int(rc.get("High", 0)), int(rc.get("Medium", 0)), int(rc.get("Low", 0))
        n_tot = max(n_high + n_med + n_low, 1)
        p_high, p_med, p_low = n_high / n_tot * 100, n_med / n_tot * 100, n_low / n_tot * 100
        st.html(
            f'<div class="panel-card">'
            f'<div class="section-title" style="font-size:1.05rem;">Station risk mix in {year}</div>'
            f'<p class="section-sub">Historical risk classes for the {len(now)} stations recorded in {year}.</p>'
            f'<div class="dist-bar">'
            f'<div class="dist-seg dist-seg-high" style="width:{p_high:.1f}%">{n_high}</div>'
            f'<div class="dist-seg dist-seg-medium" style="width:{p_med:.1f}%">{n_med}</div>'
            f'<div class="dist-seg dist-seg-low" style="width:{p_low:.1f}%">{n_low}</div>'
            f'</div>'
            f'<div class="dist-legend">'
            f'<span>{risk_chip("High", f"High risk in {year}")} <strong>{n_high}</strong></span>'
            f'<span>{risk_chip("Medium", f"Medium risk in {year}")} <strong>{n_med}</strong></span>'
            f'<span>{risk_chip("Low", f"Low risk in {year}")} <strong>{n_low}</strong></span>'
            f'</div>'
            f'</div>'
        )

    if os.path.exists("data/causes.csv"):
        show(px.bar(pd.read_csv("data/causes.csv"), x="year", y="accidents", color="cause",
                    title="Recorded causes"))

elif page == "Hotspot map":
    st.html(
        f'<div class="section-head">'
        f'<h3 class="section-title">Hotspot map — Bengaluru ({year})</h3>'
        f'<p class="section-sub">Explore station-area concentration for {year} or switch to '
        f'{target} risk forecasts. Select a place or station to open its profile panel.</p>'
        f'</div>'
    )
    if coords is None:
        empty_state("No map locations found", "Run `python geocode.py` to generate data/coords.csv.", error=True)
    else:
        pts = now.merge(coords, on="station").merge(latest[["station", "predicted"]], on="station", how="left")
        pts["predicted"] = pts["predicted"].fillna("Unknown")
        pts["label"] = pts["station"].map(format_station)
        places = ["Silk Board", "Majestic", "MG Road", "Koramangala", "BTM Layout", "Marathahalli",
                  "Tin Factory", "Goraguntepalya", "Yeshwanthpur", "Banashankari", "Jayanagar",
                  "Bellandur", "Sarjapur Road", "Kumaraswamy Layout", "Nayandahalli", "Hebbal Flyover"]
        stations = {format_station(n): n for n in sorted(pts.station)}
        options = list(stations) + sorted(p for p in places if p not in stations)

        ctrl_l, ctrl_r = st.columns([1.45, 1], gap="medium")
        with ctrl_l:
            choice = st.selectbox("Choose a place or station", options, index=None,
                                  placeholder="Search or select a place or station…")
        with ctrl_r:
            mode = st.segmented_control("Map view", ["Heat map", "Risk forecast"], default="Heat map")
            mode = mode or "Heat map"

        query = stations.get(choice, choice)
        spot, near, dist_km = None, None, None
        lookup_issue = None
        if query:
            match = pts[pts.station == query]
            if len(match):
                near = match.iloc[0]
                spot = (float(near.lat), float(near.lon))
                dist_km = 0.0
            else:
                try:
                    spot = locate(query)
                    dist = km(*spot, pts) if spot else None
                    if dist is not None and dist.min() <= 10:
                        idx_min = dist.idxmin()
                        near = pts.loc[idx_min]
                        dist_km = float(dist.loc[idx_min])
                    else:
                        spot = None
                        lookup_issue = ("warning", "No nearby station found",
                                        "Try another Bengaluru landmark or choose a station name directly from the list.")
                except (OSError, ValueError):
                    lookup_issue = ("error", "Place search needs internet",
                                    "Could not reach the landmark lookup service. Station names in the dropdown still work offline.")

        map_col, side_col = st.columns([1.85, 1], gap="large")
        with map_col:
            map_top_margin = 0
            map_bottom_margin = 0
            if mode == "Risk forecast":
                fig = px.scatter_map(
                    pts, lat="lat", lon="lon", size="accidents", color="predicted",
                    color_discrete_map=COLORS,
                    category_orders={"predicted": ["High", "Medium", "Low"]},
                    hover_name="label",
                    hover_data={"accidents": ":,", "fatalities": ":,", "predicted": True,
                                "lat": False, "lon": False},
                    labels={"predicted": f"{target} forecast", "accidents": f"Accidents ({year})",
                            "fatalities": fatal_label},
                    size_max=28, zoom=10
                )
                map_top_margin = 48
                fig.update_layout(
                    legend=dict(
                        title=dict(text=f"{target} forecast: "),
                        bgcolor="rgba(0,0,0,0)",
                        orientation="h",
                        yanchor="bottom", y=1.02, xanchor="left", x=0
                    )
                )
            else:
                fig = px.density_map(
                    pts, lat="lat", lon="lon", z="accidents", radius=40,
                    hover_name="label",
                    hover_data={"accidents": ":,", "fatalities": ":,", "predicted": True,
                                "lat": False, "lon": False},
                    labels={"accidents": f"Accidents ({year})", "fatalities": fatal_label,
                            "predicted": f"{target} forecast"},
                    zoom=10, color_continuous_scale="Inferno"
                )
                map_bottom_margin = 62
                fig.update_layout(
                    coloraxis_colorbar=dict(
                        title=dict(text=f"Accidents ({year})", side="top"),
                        orientation="h",
                        yanchor="top", y=-0.04,
                        xanchor="center", x=0.5,
                        thickness=11,
                        len=0.88,
                        tickfont=dict(color="#AEB7C2", size=11)
                    )
                )
            if spot is not None and near is not None:
                fc_risk = near.predicted if isinstance(near.predicted, str) else "Unknown"
                shade = COLORS.get(fc_risk, "#FFFFFF")
                st_label = format_station(near.station)
                # Dark outer ring carries the label above the ring with below="" so basemap labels never hide it
                fig.add_scattermap(
                    lat=[spot[0]], lon=[spot[1]], mode="markers+text", showlegend=False,
                    below="",
                    hoverinfo="skip",
                    marker=dict(size=24, color="#1F2429", allowoverlap=True),
                    text=[f"{fc_risk} risk"],
                    textposition="top center",
                    textfont=dict(size=14, color="#F5F7F8", weight=700, family="Overpass")
                )
                fig.add_scattermap(
                    lat=[spot[0]], lon=[spot[1]], mode="markers",
                    name=f"Selected: {fc_risk} risk",
                    below="",
                    showlegend=(mode == "Heat map"),
                    marker=dict(size=15, color=shade, allowoverlap=True),
                    hovertext=[f"<b>{choice}</b><br>Station: {st_label}<br>"
                               f"Accidents ({year}): {int(near.accidents):,}<br>"
                               f"Forecast ({target}): {fc_risk} risk"],
                    hoverinfo="text"
                )
                if mode == "Heat map":
                    map_top_margin = 38
                    fig.update_layout(
                        legend=dict(
                            bgcolor="rgba(0,0,0,0)",
                            orientation="h",
                            yanchor="bottom", y=1.02, xanchor="left", x=0
                        )
                    )
                fig.update_layout(map_center=dict(lat=spot[0], lon=spot[1]), map_zoom=12.6)
            else:
                fig.update_layout(map_center=dict(lat=float(pts.lat.mean()), lon=float(pts.lon.mean())),
                                  map_zoom=10.3)
            fig.update_layout(map_style="carto-darkmatter", height=540,
                              margin=dict(l=0, r=0, t=map_top_margin, b=map_bottom_margin))
            st.plotly_chart(fig, width="stretch", config={"scrollZoom": True})
            st.caption(f"{len(pts)} of {len(now)} stations mapped for {year}. Points are approximate station-area locations.")

        with side_col:
            if lookup_issue is not None:
                kind, title_txt, body_txt = lookup_issue
                empty_state(title_txt, body_txt, error=(kind == "error"))
            elif near is not None:
                st_name = format_station(near.station)
                rank = int((now.accidents > near.accidents).sum()) + 1
                fc_risk = near.predicted if isinstance(near.predicted, str) else "Unknown"
                yr_risk = near.risk if isinstance(near.risk, str) else "Unknown"
                fat_count = int(near.fatalities)
                fat_word = ("fatal crash" if fat_count == 1 else "fatal crashes") if year == 2024 else ("death" if fat_count == 1 else "deaths")

                hist = data[data.station == near.station].sort_values("year")
                h_first, h_last = int(hist.year.min()), int(hist.year.max())
                avg_acc = round(float(hist.accidents.mean()))
                prev_row = hist[hist.year == year - 1]
                if len(prev_row):
                    pdiff = int(near.accidents) - int(prev_row.iloc[0].accidents)
                    if pdiff < 0:
                        acc_note = f"▼ {abs(pdiff)} vs {year - 1}"
                    elif pdiff > 0:
                        acc_note = f"▲ {pdiff} vs {year - 1}"
                    else:
                        acc_note = f"Same as {year - 1}"
                else:
                    acc_note = f"Avg {avg_acc:,}/yr"

                if dist_km is not None and dist_km > 0:
                    kicker = "Nearest station area"
                    sub_txt = f"Matched for {choice} ({dist_km:.1f} km away)"
                else:
                    kicker = "Selected station area"
                    sub_txt = f"Historical record for {year} · forecast for {target}"

                with st.container(key="map_side_panel"):
                    st.html(
                        f'<div class="side-panel">'
                        f'<div class="side-kicker">{html.escape(kicker)}</div>'
                        f'<h3 class="side-title">{html.escape(st_name)}</h3>'
                        f'<p class="side-subtitle">{html.escape(sub_txt)}</p>'
                        f'<div class="side-chips">'
                        f'{risk_chip(fc_risk, f"{fc_risk} risk forecast ({target})")}'
                        f'{risk_chip(yr_risk, f"{yr_risk} risk in {year}")}'
                        f'</div>'
                        f'<div class="side-stat-grid">'
                        f'<div class="side-stat">'
                        f'<div class="side-stat-label">Rank ({year})</div>'
                        f'<div class="side-stat-val">#{rank}</div>'
                        f'<div class="side-stat-note">of {len(now)} stations</div>'
                        f'</div>'
                        f'<div class="side-stat">'
                        f'<div class="side-stat-label">Accidents ({year})</div>'
                        f'<div class="side-stat-val">{int(near.accidents):,}</div>'
                        f'<div class="side-stat-note">{html.escape(acc_note)}</div>'
                        f'</div>'
                        f'<div class="side-stat">'
                        f'<div class="side-stat-label">{html.escape(fatal_label)} ({year})</div>'
                        f'<div class="side-stat-val">{fat_count:,}</div>'
                        f'<div class="side-stat-note">{html.escape(fat_word)}</div>'
                        f'</div>'
                        f'<div class="side-stat">'
                        f'<div class="side-stat-label">Yearly average</div>'
                        f'<div class="side-stat-val">{avg_acc:,}</div>'
                        f'<div class="side-stat-note">{h_first}–{h_last} ({len(hist)} yrs)</div>'
                        f'</div>'
                        f'</div>'
                        f'<div class="side-divider"></div>'
                        f'<div class="side-spark-title">{len(hist)}-year accident trend</div>'
                        f'<div class="side-spark-sub">Recorded accidents, {h_first}–{h_last}. '
                        f'Red dot marks {year}.</div>'
                        f'</div>'
                    )

                    # Compact Plotly sparkline embedded seamlessly inside the side panel card
                    years_list = sorted(int(y) for y in hist.year.unique())
                    tick_labels = (
                        [str(y) if i in (0, len(years_list) - 1) else f"'{str(y)[2:]}"
                         for i, y in enumerate(years_list)]
                        if len(years_list) >= 5 else [str(y) for y in years_list]
                    )
                    sp = go.Figure()
                    sp.add_trace(go.Scatter(
                        x=hist.year, y=hist.accidents, mode="lines+markers",
                        line=dict(color=YELLOW, width=2.8),
                        marker=dict(size=7, color=YELLOW, line=dict(color="#1F2429", width=1)),
                        fill="tozeroy",
                        fillcolor="rgba(255, 196, 0, 0.14)",
                        hovertemplate="<b>%{x}</b><br>Accidents: %{y:,}<extra></extra>",
                        showlegend=False
                    ))
                    sel_h = hist[hist.year == year]
                    if len(sel_h):
                        sp.add_trace(go.Scatter(
                            x=sel_h.year, y=sel_h.accidents, mode="markers+text",
                            marker=dict(size=12, color=RED, line=dict(color="#F5F7F8", width=1.8)),
                            text=[f"{int(sel_h.accidents.iloc[0]):,}"],
                            textposition="top center",
                            textfont=dict(color="#F5F7F8", size=11, family="Overpass"),
                            hovertemplate=f"<b>{year} (selected)</b><br>Accidents: %{{y:,}}<extra></extra>",
                            showlegend=False
                        ))
                    x_pad = 0.45 if len(hist) > 1 else 0.6
                    sp.update_layout(
                        height=175,
                        paper_bgcolor="rgba(0, 0, 0, 0)",
                        plot_bgcolor="rgba(0, 0, 0, 0)",
                        font_family="Overpass",
                        font_color="#AEB7C2",
                        margin=dict(l=30, r=10, t=22, b=24),
                        xaxis=dict(
                            title="", tickmode="array",
                            tickvals=years_list,
                            ticktext=tick_labels,
                            tickangle=0,
                            tickfont=dict(size=10, color="#AEB7C2"),
                            range=[h_first - x_pad, h_last + x_pad],
                            gridcolor="rgba(255,255,255,0.05)", fixedrange=True
                        ),
                        yaxis=dict(
                            title="",
                            tickfont=dict(size=10, color="#AEB7C2"),
                            range=[0, max(float(hist.accidents.max()), 1.0) * 1.28],
                            gridcolor="rgba(255,255,255,0.08)", nticks=4, fixedrange=True
                        ),
                        hovermode="closest"
                    )
                    st.plotly_chart(sp, width="stretch", config={"displayModeBar": False})
                    if len(hist) < (last - first + 1):
                        st.caption(f"Only {len(hist)} years recorded for {st_name} ({h_first}–{h_last}).")
            else:
                fc_counts = pts["predicted"].value_counts().to_dict()
                n_h = int(fc_counts.get("High", 0))
                n_m = int(fc_counts.get("Medium", 0))
                n_l = int(fc_counts.get("Low", 0))
                top3 = pts.sort_values(["accidents", "fatalities"], ascending=False).head(3)
                mini_rows = "".join(
                    f'<div class="side-mini-row">'
                    f'<span class="side-mini-name">#{i + 1} {html.escape(format_station(r.station))}</span>'
                    f'<span class="side-mini-val">{int(r.accidents):,}</span>'
                    f'</div>'
                    for i, (_, r) in enumerate(top3.iterrows())
                )
                st.html(
                    f'<div class="side-panel">'
                    f'<div class="side-kicker">Station panel</div>'
                    f'<h3 class="side-title">Pick a place to inspect</h3>'
                    f'<p class="side-subtitle">Choose a station or Bengaluru landmark from the dropdown '
                    f'above to view its rank, accidents in {year}, {target} risk forecast, and 7-year sparkline.</p>'
                    f'<div class="side-stat-grid">'
                    f'<div class="side-stat">'
                    f'<div class="side-stat-label">Mapped ({year})</div>'
                    f'<div class="side-stat-val">{len(pts)}</div>'
                    f'<div class="side-stat-note">of {len(now)} stations</div>'
                    f'</div>'
                    f'<div class="side-stat">'
                    f'<div class="side-stat-label">High forecast ({target})</div>'
                    f'<div class="side-stat-val">{n_h}</div>'
                    f'<div class="side-stat-note">mapped stations</div>'
                    f'</div>'
                    f'</div>'
                    f'<div class="side-chips">'
                    f'{risk_chip("High", f"High forecast: {n_h}")}'
                    f'{risk_chip("Medium", f"Medium: {n_m}")}'
                    f'{risk_chip("Low", f"Low: {n_l}")}'
                    f'</div>'
                    f'<div class="side-divider"></div>'
                    f'<div class="side-spark-title">Top 3 mapped in {year}</div>'
                    f'<div class="side-mini-list">{mini_rows}</div>'
                    f'</div>'
                )

elif page == "Station profile":
    COMPARE_BLUE = "#5CB8FF"
    st.html(
        f'<div class="section-head">'
        f'<h3 class="section-title">Station profile &amp; comparison ({year})</h3>'
        f'<p class="section-sub">Inspect one station’s multi-year record or compare two stations side by side '
        f'across accidents, severity, {year} risk class, and {target} risk forecast.</p>'
        f'</div>'
    )

    station_map = {format_station(s): s for s in sorted(data.station.unique())}
    station_labels = list(station_map.keys())
    ranked_yr = now.sort_values(["accidents", "fatalities"], ascending=False).station.tolist()
    default_a = format_station(ranked_yr[0]) if ranked_yr else station_labels[0]
    default_b = format_station(ranked_yr[1]) if len(ranked_yr) > 1 else None
    idx_a = station_labels.index(default_a) if default_a in station_labels else 0
    idx_b = station_labels.index(default_b) if (default_b in station_labels and default_b != default_a) else None

    c1, c2 = st.columns(2, gap="large")
    with c1:
        label_a = st.selectbox("Primary station", station_labels, index=idx_a)
    with c2:
        label_b = st.selectbox("Compare with", station_labels, index=idx_b,
                               placeholder="None — view single station")

    pick_a = station_map[label_a]
    pick_b = station_map[label_b] if label_b else None
    same_station = (pick_b == pick_a)
    if same_station:
        st.warning(f"Both selectors are set to {label_a}. Pick a different station in “Compare with” to compare side by side.")
        pick_b = None

    def render_station_card(st_code, slot_name, accent_cls=""):
        s_hist = data[data.station == st_code].sort_values("year")
        s_name = format_station(st_code)
        h_first, h_last = int(s_hist.year.min()), int(s_hist.year.max())
        yr_rows = now[now.station == st_code]
        fc_rows = latest[latest.station == st_code]
        fc_risk = str(fc_rows.predicted.iloc[0]) if len(fc_rows) else "Unknown"
        avg_acc = round(float(s_hist.accidents.mean()))
        peak_row = s_hist.loc[s_hist.accidents.idxmax()]
        if len(yr_rows):
            yr_row = yr_rows.iloc[0]
            yr_acc = int(yr_row.accidents)
            yr_fat = int(yr_row.fatalities)
            yr_risk = str(yr_row.risk)
            rank_val = int((now.accidents > yr_acc).sum()) + 1
            rank_str = f"#{rank_val}"
            rank_note = f"of {len(now)} stations"
            fat_str = f"{yr_fat:,}"
            fat_note = ("fatal crash" if yr_fat == 1 else "fatal crashes") if year == 2024 else ("death" if yr_fat == 1 else "deaths")
            acc_str = f"{yr_acc:,}"
            prev_r = s_hist[s_hist.year == year - 1]
            if len(prev_r):
                dlt = yr_acc - int(prev_r.iloc[0].accidents)
                if dlt < 0:
                    acc_note = f"▼ {abs(dlt)} vs {year - 1}"
                elif dlt > 0:
                    acc_note = f"▲ {dlt} vs {year - 1}"
                else:
                    acc_note = f"Same as {year - 1}"
            else:
                acc_note = f"Peak: {int(peak_row.accidents):,} ({int(peak_row.year)})"
            yr_chip = risk_chip(yr_risk, f"{yr_risk} risk in {year}")
        else:
            acc_str, acc_note = "—", f"Not recorded in {year}"
            rank_str, rank_note = "—", f"No {year} entry"
            fat_str, fat_note = "—", f"Not recorded in {year}"
            yr_chip = risk_chip("Unknown", f"No record in {year}")

        kicker_cls = "profile-kicker profile-kicker-b" if accent_cls else "profile-kicker"
        swatch_cls = "profile-swatch profile-swatch-b" if accent_cls else "profile-swatch"
        card_cls = f"profile-card {accent_cls}".strip()
        partial_note = (
            f'<div class="profile-note">Recorded in {len(s_hist)} of {last - first + 1} dataset years ({h_first}–{h_last}).</div>'
            if len(s_hist) < (last - first + 1) else ""
        )
        st.html(
            f'<div class="{card_cls}">'
            f'<div class="profile-head">'
            f'<div>'
            f'<div class="{kicker_cls}"><span class="{swatch_cls}"></span>{html.escape(slot_name)}</div>'
            f'<h3 class="profile-title">{html.escape(s_name)}</h3>'
            f'<p class="profile-sub">Records from {h_first}–{h_last} · Peak: {int(peak_row.accidents):,} in {int(peak_row.year)}</p>'
            f'</div>'
            f'</div>'
            f'<div class="side-chips">'
            f'{risk_chip(fc_risk, f"{fc_risk} risk forecast ({target})")}'
            f'{yr_chip}'
            f'</div>'
            f'<div class="side-stat-grid">'
            f'<div class="side-stat">'
            f'<div class="side-stat-label">Accidents ({year})</div>'
            f'<div class="side-stat-val">{acc_str}</div>'
            f'<div class="side-stat-note">{html.escape(acc_note)}</div>'
            f'</div>'
            f'<div class="side-stat">'
            f'<div class="side-stat-label">Rank ({year})</div>'
            f'<div class="side-stat-val">{rank_str}</div>'
            f'<div class="side-stat-note">{html.escape(rank_note)}</div>'
            f'</div>'
            f'<div class="side-stat">'
            f'<div class="side-stat-label">{html.escape(fatal_label)} ({year})</div>'
            f'<div class="side-stat-val">{fat_str}</div>'
            f'<div class="side-stat-note">{html.escape(fat_note)}</div>'
            f'</div>'
            f'<div class="side-stat">'
            f'<div class="side-stat-label">Yearly average</div>'
            f'<div class="side-stat-val">{avg_acc:,}</div>'
            f'<div class="side-stat-note">{h_first}–{h_last} ({len(s_hist)} yrs)</div>'
            f'</div>'
            f'</div>'
            f'{partial_note}'
            f'</div>'
        )
        return s_hist

    if pick_b:
        card_a, card_b = st.columns(2, gap="large")
        with card_a:
            hist_a = render_station_card(pick_a, "Station A")
        with card_b:
            hist_b = render_station_card(pick_b, "Station B", "profile-card-b")

        # Concise auto-written head-to-head comparison line
        row_a_yr = now[now.station == pick_a]
        row_b_yr = now[now.station == pick_b]
        if len(row_a_yr) and len(row_b_yr):
            aa, ab = int(row_a_yr.iloc[0].accidents), int(row_b_yr.iloc[0].accidents)
            fa, fb = int(row_a_yr.iloc[0].fatalities), int(row_b_yr.iloc[0].fatalities)
            adiff = aa - ab
            if adiff > 0:
                acc_cmp = f"{label_a} recorded {adiff:,} more {'accident' if adiff == 1 else 'accidents'} than {label_b} ({aa:,} vs {ab:,})"
            elif adiff < 0:
                acc_cmp = f"{label_b} recorded {abs(adiff):,} more {'accident' if abs(adiff) == 1 else 'accidents'} than {label_a} ({ab:,} vs {aa:,})"
            else:
                acc_cmp = f"{label_a} and {label_b} recorded the same number of accidents ({aa:,})"
            fword = "fatal crashes" if year == 2024 else "deaths"
            fdiff = fa - fb
            if fdiff > 0:
                fat_cmp = f"and {fdiff:,} more {fword} ({fa:,} vs {fb:,})."
            elif fdiff < 0:
                fat_cmp = f"and {abs(fdiff):,} more {fword} at {label_b} ({fb:,} vs {fa:,})."
            else:
                fat_cmp = f"with equal {fword} ({fa:,} each)."
            st.html(
                f'<div class="insight-bar">'
                f'<div class="insight-content">'
                f'<span class="insight-tag">Compare</span>'
                f'<div class="insight-text">In {year}, {html.escape(acc_cmp)} {html.escape(fat_cmp)}</div>'
                f'</div>'
                f'<span class="insight-pill">{year} head-to-head</span>'
                f'</div>'
            )
    else:
        hist_a = render_station_card(pick_a, "Selected station")
        hist_b = None

    # Side-by-side trend charts
    ch_l, ch_r = st.columns(2, gap="large")
    series = [(label_a, hist_a, YELLOW, "circle")]
    if hist_b is not None:
        series.append((label_b, hist_b, COMPARE_BLUE, "square"))

    with ch_l:
        st.html(
            f'<div class="chart-card-head">'
            f'<div class="chart-card-title">Accidents by year ({first}–{last})</div>'
            f'<div class="chart-card-sub">Dashed line highlights the selected year ({year}).</div>'
            f'</div>'
        )
        fig_acc = go.Figure()
        max_acc_all = 1.0
        for s_lbl, s_df, s_col, s_sym in series:
            max_acc_all = max(max_acc_all, float(s_df.accidents.max()))
            fig_acc.add_trace(go.Scatter(
                x=s_df.year, y=s_df.accidents, mode="lines+markers",
                name=s_lbl,
                line=dict(color=s_col, width=3),
                marker=dict(size=8, color=s_col, symbol=s_sym, line=dict(color="#1F2429", width=1.4)),
                fill="tozeroy" if len(series) == 1 else "none",
                fillcolor="rgba(255, 196, 0, 0.12)" if len(series) == 1 else None,
                hovertemplate=f"<b>{html.escape(s_lbl)}</b><br>%{{x}}: %{{y:,}} accidents<extra></extra>"
            ))
        fig_acc.add_vline(x=year, line_dash="dot", line_color="rgba(245, 247, 248, 0.45)", line_width=1.5)
        fig_acc.update_layout(
            height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_family="Overpass", font_color="#F5F7F8",
            margin=dict(l=8, r=8, t=50, b=8),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                        bgcolor="rgba(0,0,0,0)"),
            xaxis=dict(title="", dtick=1, range=[first - 0.35, last + 0.35],
                       gridcolor="rgba(255,255,255,0.06)", fixedrange=True),
            yaxis=dict(title="Accidents", range=[0, max_acc_all * 1.18],
                       gridcolor="rgba(255,255,255,0.08)", fixedrange=True),
            hovermode="x unified" if len(series) > 1 else "closest"
        )
        st.plotly_chart(fig_acc, width="stretch")

    with ch_r:
        st.html(
            f'<div class="chart-card-head">'
            f'<div class="chart-card-title">Deaths (2018–2023) &amp; fatal crashes (2024)</div>'
            f'<div class="chart-card-sub">2024 uses separate diamond markers because it counts fatal crashes, not deaths.</div>'
            f'</div>'
        )
        fig_fat = go.Figure()
        max_fat_all = 1.0
        for s_lbl, s_df, s_col, s_sym in series:
            max_fat_all = max(max_fat_all, float(s_df.fatalities.max()))
            pre = s_df[s_df.year < 2024]
            y24 = s_df[s_df.year == 2024]
            if len(pre):
                fig_fat.add_trace(go.Scatter(
                    x=pre.year, y=pre.fatalities, mode="lines+markers",
                    name=f"{s_lbl} (deaths)",
                    legendgroup=s_lbl,
                    line=dict(color=s_col if len(series) > 1 else RED, width=3),
                    marker=dict(size=8, color=s_col if len(series) > 1 else RED, symbol=s_sym,
                                line=dict(color="#1F2429", width=1.4)),
                    hovertemplate=f"<b>{html.escape(s_lbl)}</b><br>%{{x}}: %{{y:,}} deaths<extra></extra>"
                ))
            if len(y24):
                fig_fat.add_trace(go.Scatter(
                    x=y24.year, y=y24.fatalities, mode="markers",
                    name=f"{s_lbl} (2024 fatal crashes)",
                    legendgroup=s_lbl,
                    showlegend=(len(pre) == 0),
                    marker=dict(size=11, color="#1F2429", symbol="diamond",
                                line=dict(color=s_col if len(series) > 1 else RED, width=2.5)),
                    hovertemplate=f"<b>{html.escape(s_lbl)}</b><br>2024: %{{y:,}} fatal crashes (not deaths)<extra></extra>"
                ))
        fig_fat.add_vline(x=2023.5, line_dash="dash", line_color="rgba(255, 196, 0, 0.55)", line_width=1.4)
        fig_fat.add_annotation(
            x=2023.5, y=max_fat_all * 1.13, text="2024: fatal crashes",
            showarrow=False, xanchor="right", xshift=-6,
            font=dict(size=10, color="#FFD95A", family="Overpass")
        )
        fig_fat.update_layout(
            height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_family="Overpass", font_color="#F5F7F8",
            margin=dict(l=8, r=8, t=50, b=8),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                        bgcolor="rgba(0,0,0,0)"),
            xaxis=dict(title="", dtick=1, range=[first - 0.35, last + 0.35],
                       gridcolor="rgba(255,255,255,0.06)", fixedrange=True),
            yaxis=dict(title="Count", range=[0, max_fat_all * 1.22],
                       gridcolor="rgba(255,255,255,0.08)", fixedrange=True),
            hovermode="x unified" if len(series) > 1 else "closest"
        )
        st.plotly_chart(fig_fat, width="stretch")

    st.html(
        '<div class="caveat-box">'
        '<span class="caveat-tag">Data note</span>'
        '<span>2024 fatality values represent <strong>fatal crashes</strong>, not total deaths, so 2024 is '
        'plotted as a disconnected diamond marker and should not be compared directly with 2018–2023 death counts. '
        'Police station boundaries can also change between years.</span>'
        '</div>'
    )

elif page == "Risk forecast":
    st.html(
        f'<div class="section-head">'
        f'<h3 class="section-title">Risk forecast for {target}</h3>'
        f'<p class="section-sub">Next-year risk classes predicted by the Random Forest model using each '
        f'station’s latest recorded figures ({last}) and historical trend. Always uses {last} inputs to forecast {target}.</p>'
        f'</div>'
    )

    fc_counts = latest["predicted"].value_counts().to_dict()
    n_high = int(fc_counts.get("High", 0))
    n_med = int(fc_counts.get("Medium", 0))
    n_low = int(fc_counts.get("Low", 0))
    n_all = len(latest)
    st.html(
        f'<div class="kpi-grid">'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Stations forecasted</div>'
        f'<div class="kpi-value">{n_all}</div>'
        f'<div class="kpi-sub"><span class="delta-neutral">Based on {last} records</span></div>'
        f'</div>'
        f'<div class="kpi-card kpi-danger">'
        f'<div class="kpi-label">High risk ({target})</div>'
        f'<div class="kpi-value">{n_high}</div>'
        f'<div class="kpi-sub">{risk_chip("High", f"{n_high / max(n_all, 1) * 100:.0f}% of stations")}</div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Medium risk ({target})</div>'
        f'<div class="kpi-value">{n_med}</div>'
        f'<div class="kpi-sub">{risk_chip("Medium", f"{n_med / max(n_all, 1) * 100:.0f}% of stations")}</div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Low risk ({target})</div>'
        f'<div class="kpi-value">{n_low}</div>'
        f'<div class="kpi-sub">{risk_chip("Low", f"{n_low / max(n_all, 1) * 100:.0f}% of stations")}</div>'
        f'</div>'
        f'</div>'
    )

    # Filter & sort toolbar
    f_col1, f_col2, f_col3 = st.columns([1.45, 1.15, 0.95], gap="medium")
    with f_col1:
        search = st.text_input(
            "Search stations",
            placeholder="Type a station name, e.g. Yelahanka, K.R. Puram…",
            key="rf_search"
        )
    with f_col2:
        wanted = st.pills(
            f"Forecast risk level ({target})",
            model.LEVELS,
            selection_mode="multi",
            default=model.LEVELS,
            key="rf_levels"
        )
    with f_col3:
        sort_choice = st.selectbox(
            "Sort by",
            [f"Accidents ({last})", f"Forecast ({target})", f"Fatal crashes ({last})" if last == 2024 else f"Deaths ({last})",
             f"Risk in {last}", "Station name", f"Change vs {last - 1}"],
            index=0,
            key="rf_sort"
        )

    risk_rank = {"High": 3, "Medium": 2, "Low": 1}
    prev_year_stations = set(data[data.year == last - 1].station)
    base = latest.copy()
    base["station_display"] = base["station"].map(format_station)
    base["_search_key"] = (
        base["station_display"].str.lower() + " " +
        base["station"].str.lower() + " " +
        base["station_display"].str.lower().str.replace(".", "", regex=False)
    )
    base["_fc_rank"] = base["predicted"].map(risk_rank).fillna(0)
    base["_yr_rank"] = base["risk"].map(risk_rank).fillna(0)
    base["_has_prev"] = base["station"].isin(prev_year_stations)
    base["_chg_num"] = base["change"].where(base["_has_prev"], np.nan)
    base["_chg_display"] = [
        f"{int(round(c)):+d}" if hp else "New"
        for c, hp in zip(base["change"], base["_has_prev"])
    ]

    filtered = base[base["predicted"].isin(wanted)] if wanted else base.iloc[0:0]
    q_text = search.strip().lower()
    if q_text:
        q_clean = q_text.replace(".", "")
        filtered = filtered[
            filtered["_search_key"].str.contains(q_text, regex=False, na=False) |
            filtered["_search_key"].str.contains(q_clean, regex=False, na=False)
        ]

    sort_map = {
        f"Accidents ({last})": ("accidents", False),
        f"Forecast ({target})": ("_fc_rank", False),
        (f"Fatal crashes ({last})" if last == 2024 else f"Deaths ({last})"): ("fatalities", False),
        f"Risk in {last}": ("_yr_rank", False),
        "Station name": ("station_display", True),
        f"Change vs {last - 1}": ("_chg_num", False),
    }
    sort_col, sort_asc = sort_map[sort_choice]
    filtered = filtered.sort_values(
        [sort_col, "accidents", "station_display"],
        ascending=[sort_asc, False, True],
        na_position="last"
    ).reset_index(drop=True)

    # Status count & CSV download bar
    meta_l, meta_r = st.columns([2, 1], gap="medium", vertical_alignment="center")
    with meta_l:
        if q_text:
            st.caption(f"Showing **{len(filtered)}** of {n_all} stations matching “{search.strip()}”. Click any column header to re-sort.")
        else:
            st.caption(f"Showing **{len(filtered)}** of {n_all} stations. Click any column header to re-sort.")
    with meta_r:
        csv_export = pd.DataFrame({
            "station": filtered["station_display"],
            f"forecast_{target}": filtered["predicted"],
            f"risk_{last}": filtered["risk"],
            f"accidents_{last}": filtered["accidents"].astype(int),
            ("fatal_crashes_2024" if last == 2024 else f"deaths_{last}"): filtered["fatalities"].astype(int),
            f"change_vs_{last - 1}": [
                int(round(c)) if hp else "New"
                for c, hp in zip(filtered["change"], filtered["_has_prev"])
            ],
            "yearly_avg": filtered["average"].round(1),
        })
        st.download_button(
            "Download filtered CSV",
            csv_export.to_csv(index=False),
            file_name=f"accitrend_risk_forecast_{target}.csv",
            mime="text/csv",
            disabled=filtered.empty,
            width="stretch"
        )

    if filtered.empty:
        if not wanted:
            empty_state(
                "No risk levels selected",
                f"Pick one or more levels (Low, Medium, High) above to view {target} station forecasts."
            )
        else:
            empty_state(
                f"No stations match “{search.strip()}”",
                "Try a shorter name (e.g. “K.R.” or “HSR”), clear the search box, or select more risk levels."
            )
    else:
        fatal_col_label = f"Fatal crashes ({last})" if last == 2024 else f"Deaths ({last})"
        display_df = pd.DataFrame({
            "Station": filtered["station_display"],
            f"Forecast ({target})": filtered["predicted"].map(lambda v: [f"{v} risk"] if v in risk_rank else ["Unknown"]),
            f"Risk in {last}": filtered["risk"].map(lambda v: [f"{v} risk"] if v in risk_rank else ["Unknown"]),
            f"Accidents ({last})": filtered["accidents"].astype(int),
            fatal_col_label: filtered["fatalities"].astype(int),
            f"Change vs {last - 1}": filtered["_chg_display"],
            "Yearly avg": filtered["average"].round(1),
        })
        st.dataframe(
            display_df,
            hide_index=True,
            width="stretch",
            height=min(560, max(180, 42 + len(display_df) * 36)),
            column_config={
                "Station": st.column_config.TextColumn("Station", width="medium"),
                f"Forecast ({target})": st.column_config.MultiselectColumn(
                    f"Forecast ({target})",
                    options=["High risk", "Medium risk", "Low risk", "Unknown"],
                    color=[RED, YELLOW, GREEN, "#8D98A5"],
                    width=135,
                    help=f"Random Forest predicted risk class for {target}."
                ),
                f"Risk in {last}": st.column_config.MultiselectColumn(
                    f"Risk in {last}",
                    options=["High risk", "Medium risk", "Low risk", "Unknown"],
                    color=[RED, YELLOW, GREEN, "#8D98A5"],
                    width=135,
                    help=f"Historical risk class in {last} (yearly thirds of accidents + 3 × {fatal_col_label.lower()})."
                ),
                f"Accidents ({last})": st.column_config.ProgressColumn(
                    f"Accidents ({last})",
                    format="%d",
                    min_value=0,
                    max_value=int(latest["accidents"].max()),
                    width="medium"
                ),
                fatal_col_label: st.column_config.NumberColumn(fatal_col_label, format="%d"),
                f"Change vs {last - 1}": st.column_config.TextColumn(
                    f"Change vs {last - 1}",
                    help=f"Difference in recorded accidents from {last - 1} to {last}. “New” means no {last - 1} record exists."
                ),
                "Yearly avg": st.column_config.NumberColumn("Yearly avg", format="%.1f"),
            }
        )
        st.caption(
            f"Note: {last} counts fatal crashes rather than deaths. "
            f"Stations with no {last - 1} record show “New” in Change vs {last - 1}."
            if last == 2024 else
            f"Historical risk classes use yearly thirds of (accidents + 3 × deaths). "
            f"Stations with no {last - 1} record show “New”."
        )

elif page == "Model evaluation":
    BASELINES = {"Majority baseline", "Same as last year"}
    eval_n = int(matrices[scores.Model.iloc[0]].sum())
    sc_sorted = scores.sort_values(["Accuracy", "Precision", "Recall"], ascending=False).reset_index(drop=True)
    sc_sorted["Type"] = sc_sorted["Model"].map(lambda m: "Baseline" if m in BASELINES else "ML model")
    score_lookup = scores.set_index("Model")["Accuracy"].to_dict()

    max_acc = float(scores["Accuracy"].max())
    winners = scores.loc[np.isclose(scores["Accuracy"], max_acc), "Model"].tolist()
    ml_rows = scores[~scores["Model"].isin(BASELINES)]
    base_rows = scores[scores["Model"].isin(BASELINES)]
    maj_acc = float(score_lookup.get("Majority baseline", 0.0))
    same_acc = float(score_lookup.get("Same as last year", 0.0))
    best_base_acc = float(base_rows["Accuracy"].max()) if len(base_rows) else 0.0

    # Strictly honest plain-English verdict computed dynamically from scores
    winner_is_ml = [m for m in winners if m not in BASELINES]
    winner_is_base = [m for m in winners if m in BASELINES]
    if len(winners) == 1 and winner_is_ml:
        w = winner_is_ml[0]
        verdict_tag = "Model verdict"
        verdict_text = (
            f"{w} won with {max_acc * 100:.1f}% accuracy on {eval_target} risk classes, "
            f"beating both baselines — Same as last year ({same_acc * 100:.1f}%) and "
            f"Majority baseline ({maj_acc * 100:.1f}%)."
        )
    elif len(winners) == 1 and winner_is_base:
        w = winner_is_base[0]
        if len(ml_rows):
            best_ml_acc = float(ml_rows["Accuracy"].max())
            best_ml_names = ml_rows.loc[np.isclose(ml_rows["Accuracy"], best_ml_acc), "Model"].tolist()
            ml_joined = " and ".join(best_ml_names)
            other_base = [m for m in BASELINES if m != w][0]
            other_acc = float(score_lookup.get(other_base, 0.0))
            verdict_tag = "Baseline won"
            verdict_text = (
                f"Neither trained model beat both baselines: {w} (a baseline) had the highest accuracy "
                f"at {max_acc * 100:.1f}% on {eval_target} risk classes, ahead of {ml_joined} "
                f"({best_ml_acc * 100:.1f}% each) and {other_base} ({other_acc * 100:.1f}%)."
            )
        else:
            verdict_tag = "Baseline won"
            verdict_text = f"{w} (a baseline) had the highest accuracy at {max_acc * 100:.1f}% on {eval_target}."
    else:
        w_joined = " and ".join(winners)
        if winner_is_ml and winner_is_base:
            verdict_tag = "Tie"
            verdict_text = (
                f"{w_joined} tied for the highest accuracy ({max_acc * 100:.1f}%) on {eval_target} risk classes, "
                f"so no trained ML model strictly beat both baselines "
                f"(Same as last year: {same_acc * 100:.1f}%, Majority baseline: {maj_acc * 100:.1f}%)."
            )
        elif winner_is_ml:
            verdict_tag = "Tie (ML)"
            verdict_text = (
                f"{w_joined} tied for the highest accuracy ({max_acc * 100:.1f}%) on {eval_target} risk classes, "
                f"both beating Same as last year ({same_acc * 100:.1f}%) and Majority baseline ({maj_acc * 100:.1f}%)."
            )
        else:
            verdict_tag = "Tie (Baselines)"
            verdict_text = (
                f"Baselines {w_joined} tied for the highest accuracy ({max_acc * 100:.1f}%) on {eval_target}, "
                f"ahead of the trained ML models."
            )

    st.html(
        f'<div class="section-head">'
        f'<h3 class="section-title">Model evaluation — predicting {eval_target} risk classes</h3>'
        f'<p class="section-sub">Models train on earlier years and are tested on {eval_n} stations in '
        f'{eval_target} (the latest labelled year) using macro-averaged Precision and Recall.</p>'
        f'</div>'
    )

    # Plain-English verdict strip directly above the scores table
    st.html(
        f'<div class="insight-bar">'
        f'<div class="insight-content">'
        f'<span class="insight-tag">{html.escape(verdict_tag)}</span>'
        f'<div class="insight-text">{html.escape(verdict_text)}</div>'
        f'</div>'
        f'<span class="insight-pill">Test set: {eval_target} ({eval_n} stations)</span>'
        f'</div>'
    )

    # Quick comparison KPI row
    kpi_cards = []
    for _, r in sc_sorted.iterrows():
        m_name = str(r["Model"])
        acc_val = float(r["Accuracy"])
        is_winner = m_name in winners
        m_type = "Baseline" if m_name in BASELINES else "ML model"
        badge_cls = "delta-good" if is_winner else "delta-neutral"
        badge_txt = f"★ Best · {m_type}" if is_winner else m_type
        card_extra = "" if is_winner else ""
        kpi_cards.append(
            f'<div class="kpi-card" style="{"border-left-color:#FFC400;" if is_winner else "border-left-color:#4B5561;"}">'
            f'<div class="kpi-label">{html.escape(m_name)}</div>'
            f'<div class="kpi-value">{acc_val * 100:.1f}%</div>'
            f'<div class="kpi-sub"><span class="{badge_cls}">{html.escape(badge_txt)}</span></div>'
            f'</div>'
        )
    st.html(f'<div class="kpi-grid">{"".join(kpi_cards)}</div>')

    # Scores table (highlighting highest values)
    st.html(
        '<div class="chart-card-head">'
        '<div class="chart-card-title">Comparison scores</div>'
        '<div class="chart-card-sub">Highlighted cells mark the highest score in each column.</div>'
        '</div>'
    )
    table_df = sc_sorted[["Model", "Type", "Accuracy", "Precision", "Recall"]]
    st.dataframe(
        table_df.style
        .format({"Accuracy": "{:.1%}", "Precision": "{:.2f}", "Recall": "{:.2f}"})
        .highlight_max(subset=["Accuracy", "Precision", "Recall"], color="#6B5300"),
        hide_index=True,
        width="stretch"
    )

    # Confusion matrix & Feature importance side by side
    left, right = st.columns(2, gap="large")
    with left:
        st.html(
            f'<div class="chart-card-head">'
            f'<div class="chart-card-title">Confusion matrix</div>'
            f'<div class="chart-card-sub">Rows = actual {eval_target} class · Columns = predicted class ({eval_n} stations).</div>'
            f'</div>'
        )
        model_opts = sc_sorted["Model"].tolist()
        default_cm_idx = model_opts.index("Random Forest") if "Random Forest" in model_opts else 0
        name = st.selectbox("Choose model", model_opts, index=default_cm_idx, key="cm_model")
        cm_fig = px.imshow(
            matrices[name],
            x=model.LEVELS, y=model.LEVELS, text_auto=True,
            labels=dict(x="Predicted class", y="Actual class", color="Stations"),
            color_continuous_scale=[[0.0, "#242A30"], [0.45, "#8C6D00"], [1.0, YELLOW]]
        )
        cm_fig.update_traces(textfont=dict(size=16, family="Overpass"))
        cm_fig.update_layout(
            coloraxis_colorbar=dict(thickness=12, len=0.75, title=dict(text="Count"))
        )
        show(cm_fig, height=350)

    with right:
        st.html(
            '<div class="chart-card-head">'
            '<div class="chart-card-title">What the Random Forest relies on</div>'
            '<div class="chart-card-sub">Relative share of splits across each input feature (all years combined).</div>'
            '</div>'
        )
        feat_labels = {
            "average": "Multi-year average",
            "fatalities": "Prior fatalities",
            "accidents": "Prior accidents",
            "fatal_ratio": "Fatality ratio",
            "change": "Year-on-year change",
        }
        imp_df = importance.rename(index=feat_labels).reset_index()
        imp_df.columns = ["Feature", "Importance"]
        imp_fig = go.Figure(go.Bar(
            x=imp_df["Importance"],
            y=imp_df["Feature"],
            orientation="h",
            marker=dict(color=YELLOW, line=dict(color="#1F2429", width=1)),
            text=[f"{v * 100:.1f}%" for v in imp_df["Importance"]],
            textposition="outside",
            textfont=dict(color="#F5F7F8", size=12, family="Overpass"),
            hovertemplate="<b>%{y}</b><br>Importance: %{x:.1%}<extra></extra>"
        ))
        imp_fig.update_layout(
            showlegend=False,
            xaxis=dict(title="Feature importance", tickformat=".0%",
                       range=[0, float(imp_df["Importance"].max()) * 1.24],
                       gridcolor="rgba(255,255,255,0.08)", fixedrange=True),
            yaxis=dict(title="", fixedrange=True),
        )
        show(imp_fig, height=390)

    st.html(
        f'<div class="caveat-box">'
        f'<span class="caveat-tag">Why this matters</span>'
        f'<span>Because station risk classes (yearly thirds of <code>accidents + 3 × fatalities</code>) are fairly '
        f'stable from year to year, <strong>Same as last year</strong> is hard to beat on a {eval_n}-station test set. '
        f'The Risk forecast page still uses Random Forest to explore multi-feature patterns alongside each station’s '
        f'{last} risk class.</span>'
        f'</div>'
    )

else:
    st.html(
        '<div class="section-head">'
        '<h3 class="section-title">Road condition reports</h3>'
        '<p class="section-sub">Submit local road-condition observations (potholes, lighting, waterlogging, '
        'or road work). New entries start as Pending until verified by an administrator.</p>'
        '</div>'
    )

    flash = st.session_state.pop("report_flash", None)
    if flash:
        st.success(flash)

    reports = db.all_reports()
    today_str = str(date.today())
    if not reports.empty:
        def report_validity(row):
            if row["valid_until"] < today_str:
                return "Expired"
            if row["valid_from"] > today_str:
                return "Upcoming"
            return "Active"
        reports["validity"] = reports.apply(report_validity, axis=1)
        n_total = len(reports)
        n_pending = int((reports["status"] == "Pending").sum())
        n_verified = int((reports["status"] == "Verified").sum())
        n_active = int((reports["validity"] == "Active").sum())
    else:
        n_total = n_pending = n_verified = n_active = 0

    st.html(
        f'<div class="kpi-grid">'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Total reports</div>'
        f'<div class="kpi-value">{n_total}</div>'
        f'<div class="kpi-sub"><span class="delta-neutral">Community log</span></div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Pending review</div>'
        f'<div class="kpi-value">{n_pending}</div>'
        f'<div class="kpi-sub">{risk_chip("Medium", "Awaiting verification")}</div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Verified</div>'
        f'<div class="kpi-value">{n_verified}</div>'
        f'<div class="kpi-sub">{risk_chip("Low", "Admin confirmed")}</div>'
        f'</div>'
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Active today</div>'
        f'<div class="kpi-value">{n_active}</div>'
        f'<div class="kpi-sub"><span class="delta-neutral">Valid on {today_str}</span></div>'
        f'</div>'
        f'</div>'
    )

    left, right = st.columns([1.15, 1.55], gap="large")
    with left:
        st.html(
            '<div class="chart-card-head">'
            '<div class="chart-card-title">Submit a report</div>'
            '<div class="chart-card-sub">Flag a current or scheduled road condition in a station area.</div>'
            '</div>'
        )
        station_opts = {format_station(s): s for s in sorted(data.station.unique())}
        cond_opts = ["Potholes", "Poor lighting", "Waterlogging", "Road work", "Repaired"]
        with st.form("report", clear_on_submit=True):
            st_label = st.selectbox("Station area", list(station_opts.keys()))
            cond = st.selectbox("Condition", cond_opts)
            start = st.date_input("Valid from", date.today())
            end = st.date_input("Valid until", date.today())
            submitted = st.form_submit_button("Submit report", type="primary", width="stretch")
        if submitted:
            if not st_label or not cond:
                st.error("Please select both a station area and a road condition.")
            elif end < start:
                st.error("Invalid date range: “Valid until” must be on or after “Valid from”.")
            else:
                db.add(station_opts[st_label], cond, start, end)
                st.session_state["report_flash"] = (
                    f"Report submitted for {st_label} ({cond}, {start} to {end}) with status Pending."
                )
                st.rerun()

    with right:
        st.html(
            '<div class="chart-card-head">'
            '<div class="chart-card-title">Submitted reports</div>'
            '<div class="chart-card-sub">Shows verification status (Pending / Verified) and date status (Active / Upcoming / Expired).</div>'
            '</div>'
        )
        if reports.empty:
            empty_state(
                "No road reports yet",
                "Road condition is currently Unknown. Use the form on the left to submit the first report for a Bengaluru station area."
            )
        else:
            status_filter = st.segmented_control(
                "Filter status", ["All", "Pending", "Verified"], default="All", key="rep_filter"
            )
            status_filter = status_filter or "All"
            shown_r = reports if status_filter == "All" else reports[reports["status"] == status_filter]
            if shown_r.empty:
                empty_state(
                    f"No {status_filter.lower()} reports",
                    f"There are currently no reports marked {status_filter}. Switch the filter to “All” to view the rest."
                )
            else:
                cards_html = []
                for _, row in shown_r.iterrows():
                    st_disp = format_station(str(row["station"]))
                    cond_txt = str(row["condition"])
                    v_from, v_until = str(row["valid_from"]), str(row["valid_until"])
                    stat_txt = str(row["status"])
                    val_txt = str(row["validity"])
                    stat_chip = (
                        risk_chip("Low", "Verified") if stat_txt == "Verified"
                        else risk_chip("Medium", "Pending")
                    )
                    if val_txt == "Active":
                        val_cls, val_label = "badge-active", "Active"
                    elif val_txt == "Upcoming":
                        val_cls, val_label = "badge-upcoming", "Upcoming"
                    else:
                        val_cls, val_label = "badge-expired", "Expired"
                    val_chip = f'<span class="risk-chip {val_cls}"><span class="risk-dot"></span>{val_label}</span>'
                    c_cls = "report-card"
                    if stat_txt == "Verified":
                        c_cls += " report-card-verified"
                    if val_txt == "Expired":
                        c_cls += " report-card-expired"
                    cards_html.append(
                        f'<div class="{c_cls}">'
                        f'<div class="report-top">'
                        f'<div><span class="report-id">#{int(row["id"])}</span>'
                        f'<span class="report-station">{html.escape(st_disp)}</span></div>'
                        f'<span class="cond-tag">{html.escape(cond_txt)}</span>'
                        f'</div>'
                        f'<div class="report-meta">Valid window: {html.escape(v_from)} to {html.escape(v_until)}</div>'
                        f'<div class="report-badges">{stat_chip}{val_chip}</div>'
                        f'</div>'
                    )
                st.html(f'<div class="report-list">{"".join(cards_html)}</div>')

        admin = os.getenv("ADMIN_PASSWORD")
        pending = reports[reports["status"] == "Pending"] if not reports.empty else reports
        if not pending.empty:
            if admin:
                st.html(
                    '<div class="admin-box">'
                    '<div class="admin-title">Admin verification</div>'
                    '<p class="admin-sub">Enter the ADMIN_PASSWORD to mark Pending reports as Verified.</p>'
                    '</div>'
                )
                pw = st.text_input("Admin password", type="password", key="rep_admin_pw")
                if pw:
                    if pw == admin:
                        p_opts = {
                            f"#{int(row['id'])} — {format_station(str(row['station']))} · {row['condition']} ({row['valid_from']} to {row['valid_until']})": int(row["id"])
                            for _, row in pending.iterrows()
                        }
                        picked_lbl = st.selectbox("Report to verify", list(p_opts.keys()), key="rep_verify_pick")
                        if st.button("Verify report", type="primary", key="rep_verify_btn"):
                            rid = p_opts[picked_lbl]
                            db.verify(rid)
                            st.session_state["report_flash"] = f"Report #{rid} marked as Verified."
                            st.rerun()
                    else:
                        st.error("Incorrect admin password.")
            else:
                st.caption("Admin verification is hidden until the ADMIN_PASSWORD environment variable is set.")

st.html(
    f'<footer class="app-footer">'
    f'<div class="footer-left">'
    f'<div class="footer-source">Data source: OpenCity / Bengaluru Traffic Police</div>'
    f'<div class="footer-meta">Coverage period: {first}–{last} ({data.station.nunique()} traffic police station areas). '
    f'2024 reports fatal crashes rather than deaths.</div>'
    f'</div>'
    f'<div class="footer-disclaimer">Historical analysis only, not an official black-spot assessment.</div>'
    f'</footer>'
)