"""
app.py
======

Streamlit application: Coordination Tax · Field Artillery Edition
Distinctive "Operational Analysis Center" aesthetic.

Run with:
    streamlit run app.py

The app composes the weapons roster, simulation engine, and visualization
library into an interactive analytical tool. Sources tab exposes the full
citation library so reviewers can verify every figure.
"""

from __future__ import annotations

import streamlit as st

import simulation as sim
from visualizations import (
    render_decay_curve,
    render_engagement_diorama,
    render_engagement_timeline,
    render_sensitivity_heatmap,
    render_weapon_schematic,
)
from weapons import (
    PLATFORMS,
    PLATFORM_DISPLAY_ORDER,
    all_unique_sources,
    get_platform,
)


# =============================================================================
# Page configuration
# =============================================================================

st.set_page_config(
    page_title="Coordination Tax · FA Edition",
    page_icon="◐",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# Custom CSS — Operational Analysis Center aesthetic
# =============================================================================

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;700&family=Newsreader:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">

<style>
    :root {
        --bg-page: #F7F2EC;
        --bg-cream: #FAF6EE;
        --bg-card: #FFFFFF;
        --bg-dark: #1B2333;
        --bg-dark-2: #232B3A;
        --text-primary: #1A1A18;
        --text-on-dark: #F5F1E8;
        --text-secondary: #5F5E5A;
        --text-tertiary: #8B8780;
        --pink-50: #FDF4F7;
        --pink-100: #FAE6EB;
        --pink-200: #F4CFD9;
        --pink-300: #E8B5C8;
        --pink-400: #D88FA8;
        --pink-500: #B86B82;
        --pink-600: #8C4D5F;
        --pink-700: #6E3548;
        --pink-800: #4F2632;
        --teal: #5E8A7C;
        --amber: #C19A5C;
        --red: #A85659;
        --border-subtle: rgba(0,0,0,0.08);
        --border-pink: rgba(216,143,168,0.30);
    }

    /* Page background and main container */
    .stApp {
        background: var(--bg-page);
    }
    .main .block-container {
        padding-top: 2.5rem;
        padding-bottom: 5rem;
        max-width: 1280px;
    }

    /* Body typography */
    html, body, .stApp, .stMarkdown, p, span, div {
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        font-feature-settings: 'ss01', 'cv11';
    }

    /* Headings: editorial serif for h1 */
    h1 {
        font-family: 'Newsreader', Georgia, serif !important;
        font-weight: 500 !important;
        font-size: 3.0rem !important;
        line-height: 1.05 !important;
        letter-spacing: -0.025em !important;
        color: var(--text-primary) !important;
        margin: 0 0 0.4rem 0 !important;
    }
    h2 {
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 500 !important;
        font-size: 1.5rem !important;
        letter-spacing: -0.01em !important;
        color: var(--text-primary) !important;
    }
    h3 { font-weight: 500 !important; color: var(--text-primary) !important; }
    h4 { font-weight: 500 !important; color: var(--text-primary) !important; font-size: 1.05rem !important; }
    h5 { font-weight: 500 !important; color: var(--text-secondary) !important; font-size: 0.85rem !important;
         text-transform: uppercase; letter-spacing: 0.10em; }

    /* Sidebar — distinctive dark panel */
    section[data-testid="stSidebar"] {
        background: var(--bg-dark);
        border-right: 1px solid var(--border-subtle);
    }
    section[data-testid="stSidebar"] * { color: var(--text-on-dark) !important; }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 { color: var(--text-on-dark) !important; }
    section[data-testid="stSidebar"] .stMarkdown p { color: var(--text-on-dark) !important; }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.12) !important;
        margin: 1.2rem 0 !important;
    }
    section[data-testid="stSidebar"] label {
        color: var(--pink-300) !important;
        font-size: 0.70rem !important;
        text-transform: uppercase;
        letter-spacing: 0.10em;
        font-weight: 500;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        gap: 8px;
    }
    /* Radio labels in sidebar */
    section[data-testid="stSidebar"] [data-baseweb="radio"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 4px;
        padding: 8px 10px;
        margin-bottom: 4px;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] [data-baseweb="radio"]:hover {
        background: rgba(216,143,168,0.10);
        border-color: rgba(216,143,168,0.30);
    }
    /* Slider styling in sidebar */
    section[data-testid="stSidebar"] [data-baseweb="slider"] [role="slider"] {
        background: var(--pink-300) !important;
        border: 2px solid var(--bg-dark) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSliderTickBarMin"],
    section[data-testid="stSidebar"] [data-testid="stSliderTickBarMax"] {
        color: rgba(255,255,255,0.5) !important;
    }
    /* Slider value display */
    section[data-testid="stSidebar"] [data-testid="stThumbValue"] {
        color: var(--text-on-dark) !important;
        font-family: 'DM Mono', monospace !important;
    }
    /* Selectbox and other inputs */
    section[data-testid="stSidebar"] [data-baseweb="select"] {
        background: rgba(255,255,255,0.06) !important;
        border-color: rgba(255,255,255,0.12) !important;
    }
    section[data-testid="stSidebar"] [data-baseweb="select"] * {
        color: var(--text-on-dark) !important;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: var(--bg-card);
        border: 1px solid var(--border-subtle);
        border-radius: 6px;
        padding: 16px 18px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        transition: all 0.2s ease;
    }
    [data-testid="stMetric"]:hover {
        border-color: var(--border-pink);
        transform: translateY(-1px);
    }
    [data-testid="stMetricLabel"] {
        font-family: 'DM Mono', monospace !important;
        font-size: 10px !important;
        color: var(--pink-600) !important;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        font-weight: 500 !important;
    }
    [data-testid="stMetricValue"] {
        font-family: 'DM Sans', sans-serif !important;
        color: var(--text-primary) !important;
        font-weight: 500 !important;
        font-size: 1.75rem !important;
        margin-top: 4px;
    }
    [data-testid="stMetricDelta"] {
        font-family: 'DM Mono', monospace !important;
        font-size: 11px !important;
    }

    /* Tabs — distinctive lower-border style */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 1px solid var(--border-subtle);
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: var(--text-tertiary);
        border-radius: 0;
        padding: 14px 22px;
        font-size: 13px;
        font-weight: 500;
        border-bottom: 2px solid transparent;
        margin-bottom: -1px;
        transition: all 0.15s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--pink-700);
        background: var(--pink-50);
    }
    .stTabs [aria-selected="true"] {
        color: var(--pink-700) !important;
        border-bottom-color: var(--pink-500) !important;
        background: transparent !important;
        font-weight: 500;
    }
    .stTabs [data-baseweb="tab-panel"] {
        padding-top: 1.8rem;
    }

    /* Custom badge / chip */
    .badge {
        display: inline-block;
        font-family: 'DM Mono', monospace;
        font-size: 10px;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        padding: 5px 12px;
        border-radius: 3px;
    }
    .badge-pink {
        color: var(--pink-700);
        background: var(--pink-100);
        border: 1px solid var(--border-pink);
    }
    .badge-dark {
        color: var(--text-on-dark);
        background: var(--bg-dark);
    }
    .badge-amber {
        color: #6B4F1A;
        background: #F4E5C5;
    }
    .badge-teal {
        color: #2E4A40;
        background: #D5E5DD;
    }
    .badge-red {
        color: #6B2629;
        background: #F0D5D5;
    }

    /* Section divider */
    .divider-thin {
        border: 0;
        border-top: 1px solid var(--border-subtle);
        margin: 2rem 0;
    }
    .divider-pink {
        border: 0;
        border-top: 1px solid var(--pink-300);
        margin: 1.2rem 0;
        max-width: 60px;
    }

    /* Info boxes */
    .info-box {
        background: var(--pink-50);
        border-left: 3px solid var(--pink-400);
        padding: 14px 18px;
        margin: 12px 0;
        font-size: 14px;
        color: var(--pink-800);
        line-height: 1.65;
        border-radius: 0 4px 4px 0;
    }
    .info-box.warning {
        background: #FBEAEA;
        border-left-color: var(--red);
        color: #4A1313;
    }
    .info-box.success {
        background: #E8F0EB;
        border-left-color: var(--teal);
        color: #1F3D34;
    }
    .info-box.dark {
        background: var(--bg-dark);
        color: var(--text-on-dark);
        border-left-color: var(--pink-400);
    }

    /* Spec table */
    .spec-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
        margin: 4px 0 12px 0;
    }
    .spec-table tr { border-bottom: 1px solid var(--border-subtle); }
    .spec-table tr:last-child { border-bottom: none; }
    .spec-table td {
        padding: 10px 0;
    }
    .spec-table td:first-child {
        color: var(--text-secondary);
        width: 45%;
        font-family: 'DM Mono', monospace;
        font-size: 11.5px;
    }
    .spec-table td:last-child {
        color: var(--text-primary);
        font-weight: 500;
        text-align: right;
        font-family: 'DM Mono', monospace;
        font-size: 12.5px;
    }

    /* Munition card */
    .munition-card {
        background: var(--bg-card);
        border: 1px solid var(--border-subtle);
        border-radius: 4px;
        padding: 14px 18px;
        margin: 6px 0;
        transition: all 0.15s ease;
    }
    .munition-card.selected {
        border: 1.5px solid var(--pink-400);
        background: var(--pink-50);
        box-shadow: 0 2px 8px rgba(216,143,168,0.15);
    }

    /* Source card */
    .source-card {
        background: var(--bg-card);
        border: 1px solid var(--border-subtle);
        border-left: 3px solid var(--pink-400);
        border-radius: 0 4px 4px 0;
        padding: 14px 18px;
        margin: 8px 0;
        font-size: 13.5px;
        line-height: 1.55;
    }
    .source-card .pub {
        color: var(--pink-700);
        font-weight: 500;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.10em;
    }
    .source-card .author {
        color: var(--text-primary);
        font-weight: 500;
    }
    .source-card .title {
        color: var(--text-primary);
        font-style: italic;
    }
    .source-card .meta {
        color: var(--text-tertiary);
        font-size: 11.5px;
        font-family: 'DM Mono', monospace;
    }
    .source-card .url {
        color: var(--pink-600);
        font-size: 11.5px;
        font-family: 'DM Mono', monospace;
        word-break: break-all;
    }
    .source-card .note {
        color: var(--text-secondary);
        font-size: 12.5px;
        font-style: italic;
        margin-top: 6px;
        padding-top: 6px;
        border-top: 1px dashed var(--border-subtle);
    }

    /* Header banner */
    .header-banner {
        margin: -1rem -1rem 2rem -1rem;
        padding: 1.5rem 2rem 2rem 2rem;
        background: linear-gradient(180deg, var(--pink-50) 0%, transparent 100%);
        border-bottom: 1px solid var(--border-subtle);
    }
    .header-eyebrow {
        font-family: 'DM Mono', monospace;
        font-size: 10px;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: var(--pink-600);
        margin-bottom: 8px;
    }
    .header-subtitle {
        color: var(--text-secondary);
        font-size: 1.05rem;
        font-weight: 400;
        margin-top: 0.5rem;
        max-width: 720px;
        line-height: 1.55;
    }

    /* K coefficient hero display */
    .k-hero {
        background: var(--bg-dark);
        color: var(--text-on-dark);
        padding: 24px 32px;
        border-radius: 6px;
        margin: 12px 0;
        display: flex;
        align-items: baseline;
        gap: 16px;
    }
    .k-hero-label {
        font-family: 'DM Mono', monospace;
        font-size: 10px;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: var(--pink-300);
    }
    .k-hero-value {
        font-family: 'Newsreader', serif;
        font-size: 3.5rem;
        font-weight: 500;
        line-height: 1;
        color: var(--text-on-dark);
    }
    .k-hero-regime {
        font-size: 0.95rem;
        color: var(--text-on-dark);
        opacity: 0.85;
        margin-left: auto;
    }

    /* Hide default Streamlit chrome */
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
    [data-testid="stToolbar"] { visibility: hidden; }
    .stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# Sidebar
# =============================================================================

with st.sidebar:
    st.markdown("# Controls")
    st.markdown("<p style='font-family: DM Mono, monospace; font-size: 10px; "
                "letter-spacing: 0.10em; text-transform: uppercase; "
                "color: rgba(245,241,232,0.5); margin-top: -8px;'>"
                "Field Artillery Edition v1.2</p>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("##### Platform")
    platform_key = st.radio(
        "platform",
        options=PLATFORM_DISPLAY_ORDER,
        format_func=lambda k: f"{PLATFORMS[k].name}",
        label_visibility="collapsed",
    )
    platform = get_platform(platform_key)

    st.markdown("##### Munition")
    munition_idx = st.selectbox(
        "munition",
        options=list(range(len(platform.munitions))),
        format_func=lambda i: f"{platform.munitions[i].name} · {platform.munitions[i].max_range_km:.0f} km",
        label_visibility="collapsed",
    )
    munition = platform.munitions[munition_idx]

    st.markdown("---")
    st.markdown("##### Scenario preset")
    preset_options = ["custom"] + list(sim.PRESETS.keys())
    preset_key = st.selectbox(
        "preset",
        options=preset_options,
        format_func=lambda k: "Custom (manual)" if k == "custom" else sim.PRESETS[k]["label"],
        label_visibility="collapsed",
    )

    if preset_key != "custom":
        preset = sim.PRESETS[preset_key]
        default_p0 = preset["p0"]
        default_tt = preset["tau_t_min"]
        default_tp = preset["tau_p_min"]
        default_td = preset["td_min"]
        default_ew = preset["ew_environment"]
    else:
        default_p0 = 0.7
        default_tt = 1.5
        default_tp = 5.0
        default_td = 7.0
        default_ew = "benign"

    st.markdown("---")
    st.markdown("##### Framework parameters")

    use_baseline = st.checkbox(
        "Use platform baseline τ_t",
        value=True,
        help="Use the platform's documented technical-latency floor.",
    )

    if not use_baseline:
        tau_t = st.slider("τ_t · technical latency (min)",
                          min_value=0.1, max_value=10.0, value=default_tt, step=0.1)
    else:
        tau_t = platform.tau_t_baseline_min
        st.markdown(f"<div style='font-family: DM Mono, monospace; "
                    f"font-size: 12px; padding: 8px 12px; "
                    f"background: rgba(216,143,168,0.10); border-radius: 4px; "
                    f"color: var(--text-on-dark);'>"
                    f"τ_t = <b>{tau_t:.2f} min</b> · platform baseline"
                    f"</div>", unsafe_allow_html=True)

    tau_p = st.slider("τ_p · procedural latency (min)",
                      min_value=0.0, max_value=30.0, value=default_tp, step=0.5)
    td = st.slider("T_d · target decorrelation (min)",
                   min_value=1.0, max_value=60.0, value=default_td, step=0.5)
    s = st.slider("s · technical speedup",
                  min_value=1.0, max_value=50.0, value=1.0, step=1.0)
    p0 = st.slider("P₀ · baseline kill probability",
                   min_value=0.1, max_value=1.0, value=default_p0, step=0.05)

    st.markdown("---")
    st.markdown("##### Operational context")

    range_km = st.slider("Range to target (km)",
                         min_value=2.0,
                         max_value=min(float(munition.max_range_km), 500.0),
                         value=min(20.0, float(munition.max_range_km)), step=1.0)

    ew_environment = st.selectbox(
        "EW environment",
        options=["benign", "moderate", "saturation"],
        index=["benign", "moderate", "saturation"].index(default_ew),
    )

    cb_window = st.slider("Counter-battery response (s)",
                          min_value=30, max_value=600, value=90, step=15)


params = sim.EngagementParams(
    p0=p0, tau_t_min=tau_t, tau_p_min=tau_p, td_min=td, s=s,
    range_km=range_km, munition_index=munition_idx,
    counter_battery_window_s=cb_window,
    ew_environment=ew_environment,
    reconnaissance_fire_integrated=use_baseline,
)
result = sim.compute_engagement(platform, params)


# =============================================================================
# Header
# =============================================================================

st.markdown("""
<div class='header-banner'>
    <div class='header-eyebrow'>Operational Analysis · Field Artillery</div>
    <h1>The Coordination Tax</h1>
    <p class='header-subtitle'>
        Engagement effectiveness in modern fires architectures. The framework
        composes Amdahl's Law with exponential target perishability to expose
        when fires programs are technically bound versus procedurally bound.
        Adjusting framework parameters drives platform-specific weapon behavior
        across four reference systems.
    </p>
</div>
""", unsafe_allow_html=True)

if preset_key != "custom":
    st.markdown(f"<div class='info-box dark'>"
                f"<b>Active preset:</b> {sim.PRESETS[preset_key]['label']}<br>"
                f"<span style='opacity: 0.85; font-size: 13px;'>"
                f"{sim.PRESETS[preset_key]['description']}</span>"
                f"</div>", unsafe_allow_html=True)


# =============================================================================
# Top-level metrics
# =============================================================================

col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns(5)
with col_m1:
    regime = "procedurally bound" if result.K > 1 else "technically bound"
    st.metric("Coordination tax · K", f"{result.K:.2f}", delta=regime,
              delta_color="inverse" if result.K > 1 else "normal")
with col_m2:
    st.metric("Total cycle", f"{result.cycle_minutes:.1f} min",
              delta=f"{result.cycle_seconds:.0f} s")
with col_m3:
    st.metric("E / P₀ · recoverable", f"{result.E_over_P0 * 100:.1f}%",
              delta=f"asymptote {result.E_max_over_P0 * 100:.1f}%")
with col_m4:
    st.metric("Time of flight", f"{result.time_of_flight_s:.0f} s",
              delta=f"@ {min(range_km, munition.max_range_km):.0f} km")
with col_m5:
    st.metric("P(kill) · salvo", f"{result.salvo_cumulative_p_kill * 100:.0f}%",
              delta=f"{result.salvo_rounds} rounds")


# =============================================================================
# Tabs
# =============================================================================

tab_diorama, tab_timeline, tab_decay, tab_sensitivity, tab_specs, tab_sources = st.tabs([
    "Engagement diorama",
    "Phase decomposition",
    "Perishability decay",
    "Sensitivity surface",
    "Weapon profile",
    "Sources & citations",
])


# -----------------------------------------------------------------------------
# TAB: Engagement diorama
# -----------------------------------------------------------------------------

with tab_diorama:
    st.markdown("##### Tactical engagement view")
    fig = render_engagement_diorama(platform, params, result, figsize=(13, 6.5))
    st.pyplot(fig, use_container_width=True)

    # Interpretation box
    if result.K > 5:
        box_class = "warning"
        regime_text = (
            f"<b>K = {result.K:.2f} ≫ 1 · deeply procedurally bound.</b> "
            f"Even with infinite technical investment, only "
            f"{result.E_max_over_P0 * 100:.1f}% of baseline kill probability is "
            f"recoverable. Doctrinal reform of FSCM clearance authority is the "
            f"higher-leverage intervention. Network-speed investment is "
            f"misallocated capital."
        )
    elif result.K > 1:
        box_class = "warning"
        regime_text = (
            f"<b>K = {result.K:.2f} > 1 · procedurally bound.</b> System has "
            f"crossed into the regime where technical investment yields rapidly "
            f"diminishing returns. Asymptotic recovery is "
            f"{result.E_max_over_P0 * 100:.1f}%. The procedural overhead must "
            f"shrink before further sensor-shooter compression matters."
        )
    elif result.K > 0.3:
        box_class = ""
        regime_text = (
            f"<b>K = {result.K:.2f} · transition zone.</b> Both technical and "
            f"doctrinal investment yield meaningful returns. This is the regime "
            f"where the marginal-dollar question between sensor-shooter "
            f"compression and FSCM reform genuinely needs to be argued."
        )
    else:
        box_class = "success"
        regime_text = (
            f"<b>K = {result.K:.2f} ≪ 1 · technically bound.</b> Procedural "
            f"overhead is small relative to target perishability. Network-speed "
            f"investment yields the projected returns. This is the regime CJADC2 "
            f"and JFN architects assume."
        )
    st.markdown(f"<div class='info-box {box_class}'>{regime_text}</div>",
                unsafe_allow_html=True)

    # Quick-glance specs row below
    st.markdown("<hr class='divider-thin'>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("##### Platform")
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Designation</td><td>{platform.designation}</td></tr>
        <tr><td>Origin</td><td>{platform.origin}</td></tr>
        <tr><td>Year adopted</td><td>{platform.year_adopted}</td></tr>
        <tr><td>Crew</td><td>{platform.crew}</td></tr>
        <tr><td>Burst ROF</td><td>{platform.rate_of_fire_burst_rpm} rpm</td></tr>
        </table>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("##### Munition")
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Selected</td><td>{munition.name}</td></tr>
        <tr><td>Type</td><td>{munition.type}</td></tr>
        <tr><td>Max range</td><td>{munition.max_range_km:.0f} km</td></tr>
        <tr><td>CEP</td><td>{munition.cep_m if munition.cep_m else 'unguided'} m</td></tr>
        <tr><td>Warhead</td><td>{munition.warhead_kg:.1f} kg</td></tr>
        </table>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("##### Survivability")
        cb_status = "AT RISK" if result.counter_battery_at_risk else "within window"
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Displacement</td><td>{platform.displacement_time_s} s</td></tr>
        <tr><td>CB window</td><td>{cb_window} s</td></tr>
        <tr><td>CB margin</td><td>{cb_window - platform.displacement_time_s:+d} s</td></tr>
        <tr><td>EW degradation</td><td>{(1-result.ew_degradation_factor)*100:.0f}%</td></tr>
        <tr><td>Effective P₀</td><td>{result.effective_p0:.2f}</td></tr>
        </table>
        """, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# TAB: Phase decomposition (engagement timeline)
# -----------------------------------------------------------------------------

with tab_timeline:
    st.markdown("##### Engagement cycle · phase decomposition")
    st.markdown(
        f"<div class='info-box'>From fire mission receipt to round impact: "
        f"<b>{result.total_engagement_window_s:.0f} sec "
        f"({result.total_engagement_window_s/60:.1f} min)</b>. Target "
        f"decorrelation T_d = <b>{td:.1f} min</b> "
        f"({td*60:.0f} sec). Counter-battery threshold: <b>{cb_window} sec</b>.</div>",
        unsafe_allow_html=True
    )

    fig = render_engagement_timeline(platform, params, result, figsize=(11, 4.5))
    st.pyplot(fig, use_container_width=True)

    st.markdown("<hr class='divider-thin'>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("##### Phase contributions")
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Sensing & detection</td><td>{result.platform_tau_t * 60 * 0.3:.1f} s</td></tr>
        <tr><td>Fire control compute</td><td>{result.platform_tau_t * 60 * 0.5 / s:.1f} s</td></tr>
        <tr><td>Crew drill & laying</td><td>{result.platform_tau_t * 60 * 0.2 / s:.1f} s</td></tr>
        <tr><td>FSCM clearance</td><td>{tau_p * 60:.0f} s</td></tr>
        <tr><td>Time of flight</td><td>{result.time_of_flight_s:.1f} s</td></tr>
        <tr><td><b>Total</b></td><td><b>{result.cycle_seconds + result.time_of_flight_s:.0f} s</b></td></tr>
        </table>
        """, unsafe_allow_html=True)
    with col_b:
        st.markdown("##### Threshold checks")
        if result.cycle_seconds > td * 60:
            survival_box = ("warning",
                "Cycle time exceeds target decorrelation. Target has likely "
                "repositioned by impact. Engagement is unlikely to be effective.")
        elif result.cycle_seconds > td * 60 * 0.5:
            survival_box = ("",
                "Cycle time approaches target decorrelation. Marginal "
                "engagement; outcome highly sensitive to perishability assumption.")
        else:
            survival_box = ("success",
                "Cycle time well within target dwell. High-confidence engagement.")
        st.markdown(f"<div class='info-box {survival_box[0]}'>{survival_box[1]}</div>",
                    unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# TAB: Perishability decay
# -----------------------------------------------------------------------------

with tab_decay:
    st.markdown("##### Perishability decay curve")
    st.markdown(
        f"<div class='info-box'>"
        f"P(kill | t) = P₀ · exp(−t/T_d) governs target effectiveness as a "
        f"function of cycle time. The current operating point sits at "
        f"({result.cycle_minutes:.1f} min, E = {result.E:.3f}). The asymptotic "
        f"limit (s→∞, technical latency removed entirely) sits at "
        f"({tau_p:.1f} min, E_max = {result.E_max:.3f})."
        f"</div>",
        unsafe_allow_html=True
    )
    fig = render_decay_curve(platform, params, result, figsize=(10, 5.5))
    st.pyplot(fig, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB: Sensitivity surface
# -----------------------------------------------------------------------------

with tab_sensitivity:
    st.markdown("##### Sensitivity surface · K isoclines over (τ_p, T_d)")
    st.markdown(
        f"<div class='info-box'>"
        f"The (τ_p, T_d) parameter space with E/P₀ contoured. The K = 1 "
        f"isocline marks the regime transition. K = 0.1 identifies the "
        f"technically-bound regime where network investment yields meaningful "
        f"returns. K = 5 identifies deep procedural binding where technical "
        f"investment is essentially wasted."
        f"</div>",
        unsafe_allow_html=True
    )
    fig = render_sensitivity_heatmap(p0=p0, tau_t_min=tau_t, figsize=(11, 7))
    st.pyplot(fig, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB: Weapon profile
# -----------------------------------------------------------------------------

with tab_specs:
    st.markdown(f"### {platform.name}")
    st.markdown(f"<div class='badge badge-pink'>{platform.designation}</div>"
                f" <div class='badge badge-dark'>{platform.origin}</div>"
                f" <div class='badge badge-amber'>{platform.year_adopted}</div>",
                unsafe_allow_html=True)

    col_l, col_r = st.columns([1.2, 1])
    with col_l:
        fig = render_weapon_schematic(platform_key, figsize=(8, 3.8), dpi=110)
        st.pyplot(fig, use_container_width=True)
    with col_r:
        st.markdown(f"""
        <table class='spec-table' style='margin-top: 1.5rem;'>
        <tr><td>Manufacturer</td><td>{platform.manufacturer}</td></tr>
        <tr><td>In-service inventory</td><td>{platform.in_service_count}</td></tr>
        <tr><td>Platform type</td><td>{platform.type.replace('_', ' ').title()}</td></tr>
        <tr><td>Fire control system</td><td>{platform.fire_control_system}</td></tr>
        <tr><td>Baseline τ_t</td><td>{platform.tau_t_baseline_min} min</td></tr>
        </table>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='divider-thin'>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("##### Ballistics")
        bl_units = "rocket" if platform.type in ("wheeled_mlrs", "tracked_mlrs") else f"L/{platform.barrel_length_calibers}"
        mv = f"{platform.muzzle_velocity_ms} m/s" if platform.muzzle_velocity_ms else "rocket motor"
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Caliber</td><td>{platform.caliber_mm} mm</td></tr>
        <tr><td>Barrel</td><td>{bl_units}</td></tr>
        <tr><td>Muzzle velocity</td><td>{mv}</td></tr>
        <tr><td>Elevation</td><td>{platform.elevation_range_deg[0]}° to +{platform.elevation_range_deg[1]}°</td></tr>
        </table>
        """, unsafe_allow_html=True)

        st.markdown("##### Firing")
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Crew</td><td>{platform.crew}</td></tr>
        <tr><td>Rounds onboard</td><td>{platform.rounds_onboard if platform.rounds_onboard else 'towed'}</td></tr>
        <tr><td>Sustained ROF</td><td>{platform.rate_of_fire_sustained_rpm} rpm</td></tr>
        <tr><td>Burst ROF</td><td>{platform.rate_of_fire_burst_rpm} rpm</td></tr>
        </table>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("##### Mobility")
        st.markdown(f"""
        <table class='spec-table'>
        <tr><td>Combat weight</td><td>{platform.combat_weight_kg:,} kg</td></tr>
        <tr><td>Max road speed</td><td>{platform.max_road_speed_kmh} km/h</td></tr>
        <tr><td>Range</td><td>{platform.operational_range_km} km</td></tr>
        <tr><td>Emplacement</td><td>{platform.emplacement_time_s} s</td></tr>
        <tr><td>Displacement</td><td>{platform.displacement_time_s} s</td></tr>
        </table>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='divider-thin'>", unsafe_allow_html=True)
    st.markdown("##### Munitions roster")
    for i, mun in enumerate(platform.munitions):
        cep_str = f"CEP {mun.cep_m} m" if mun.cep_m else "unguided"
        sel_class = "selected" if i == munition_idx else ""
        srcs = " · ".join(s.short() for s in mun.sources) if mun.sources else ""
        st.markdown(f"""
        <div class='munition-card {sel_class}'>
            <div style='display: flex; justify-content: space-between; align-items: baseline;'>
                <div>
                    <b style='font-size: 14px;'>{mun.full_name}</b>
                    <span style='color: var(--text-secondary); font-size: 12px; "
                                 "margin-left: 12px; font-family: DM Mono, monospace;'>
                        {mun.type} · {cep_str}
                    </span>
                </div>
                <div style='font-family: DM Mono, monospace; font-size: 12.5px; color: var(--text-primary);'>
                    {mun.max_range_km:.1f} km · {mun.warhead_kg:.1f} kg
                </div>
            </div>
            {f"<div style='font-size: 12.5px; color: var(--text-secondary); margin-top: 8px; line-height: 1.55;'>{mun.notes}</div>" if mun.notes else ''}
            {f"<div style='font-size: 11px; color: var(--text-tertiary); margin-top: 6px; font-family: DM Mono, monospace;'>Sources: {srcs}</div>" if srcs else ''}
        </div>
        """, unsafe_allow_html=True)

    if platform.notes:
        st.markdown("<hr class='divider-thin'>", unsafe_allow_html=True)
        st.markdown("##### Platform notes")
        st.markdown(f"<div class='info-box'>{platform.notes}</div>",
                    unsafe_allow_html=True)

    if platform.operational_lessons_ukraine:
        st.markdown("##### Operational lessons · Ukraine 2022-2026")
        st.markdown(f"<div class='info-box'>{platform.operational_lessons_ukraine}</div>",
                    unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# TAB: Sources & citations
# -----------------------------------------------------------------------------

with tab_sources:
    sources = all_unique_sources()
    st.markdown(f"##### Sources & citations")
    st.markdown(
        f"<div class='info-box'>"
        f"<b>{len(sources)} unique sources</b> are cited across the four "
        f"reference platforms. Citation hierarchy follows: "
        f"(1) primary manufacturer documentation, (2) RUSI / CEPA peer-reviewed "
        f"research, (3) US Army and DoD program documentation, (4) open-source "
        f"technical (Army Recognition, Army-Technology, Calibre Defence), "
        f"(5) Wikipedia and GlobalSecurity.org for cross-reference only. "
        f"All numerical specifications are open-source unclassified figures."
        f"</div>",
        unsafe_allow_html=True
    )

    # Group sources by publisher type for clearer presentation
    primary = ["Royal United Services Institute", "BAE Systems", "Lockheed Martin",
               "US Army JPEO Armaments and Ammunition · PM TAS",
               "DSIAC (Defense Systems Information Analysis Center)"]
    open_tech = ["Army Recognition", "Army-Technology.com", "Calibre Defence",
                 "The Defense Post", "Defense Feeds", "Global Military"]
    cross = ["Wikipedia", "Oryx"]

    def _bucket(src):
        if src.publisher in primary:
            return 0
        elif src.publisher in open_tech:
            return 1
        elif src.publisher in cross:
            return 2
        return 1

    sources_sorted = sorted(sources, key=lambda s: (_bucket(s), s.publisher, s.year))

    bucket_labels = ["Primary research and manufacturer documentation",
                     "Open-source technical references",
                     "Cross-reference sources"]
    last_bucket = -1
    for src in sources_sorted:
        b = _bucket(src)
        if b != last_bucket:
            st.markdown(f"<h4 style='margin-top: 1.8rem; margin-bottom: 0.3rem;'>{bucket_labels[b]}</h4>",
                        unsafe_allow_html=True)
            last_bucket = b
        author_html = f"<span class='author'>{src.author}.</span> " if src.author else ""
        url_html = f"<div class='url'>{src.url}</div>" if src.url else ""
        note_html = f"<div class='note'>{src.note}</div>" if src.note else ""
        st.markdown(f"""
        <div class='source-card'>
            <div class='pub'>{src.publisher}</div>
            <div style='margin-top: 4px;'>
                {author_html}
                <span class='title'>"{src.title}"</span>
                <span class='meta'>· {src.year}</span>
            </div>
            {url_html}
            {note_html}
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# Footer
# =============================================================================

st.markdown("---")
st.markdown(
    "<p style='font-family: DM Mono, monospace; font-size: 10.5px; "
    "color: var(--text-tertiary); letter-spacing: 0.04em; line-height: 1.7;'>"
    "Specifications drawn from manufacturer documentation, RUSI commentary on "
    "Russian artillery in Ukraine, and open-source technical references current "
    "as of early 2026. All figures unclassified. Coordination tax framework "
    "composes Amdahl's Law with exponential target-perishability decay. "
    "Free for non-commercial use with attribution."
    "</p>",
    unsafe_allow_html=True
)
