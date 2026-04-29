#!/usr/bin/env python3
"""
build_static_html.py
====================

Builds a single, self-contained HTML file that runs the coordination tax
simulation entirely in the browser using vanilla JavaScript and SVG.

NO Pyodide, NO stlite, NO Python runtime needed. Python is used only at
BUILD TIME to read weapons.py, serialize the data to JSON, and render the
weapon schematics as SVG strings. The output HTML is then plain
HTML/CSS/JS that loads instantly in any modern browser.

Usage:
    python build_static_html.py
    # produces coordination_tax.html in the parent directory
"""

import io
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")

import matplotlib
matplotlib.use("Agg")

from simulation import PRESETS
from visualizations import render_weapon_schematic
from weapons import PLATFORM_DISPLAY_ORDER, PLATFORMS, all_unique_sources


def _src_to_dict(s):
    return {
        "publisher": s.publisher, "title": s.title, "author": s.author,
        "year": s.year, "url": s.url, "note": s.note,
    }


def _mun_to_dict(m):
    return {
        "name": m.name, "full_name": m.full_name, "type": m.type,
        "max_range_km": m.max_range_km, "cep_m": m.cep_m,
        "warhead_kg": m.warhead_kg, "notes": m.notes,
        "sources": [_src_to_dict(s) for s in m.sources],
    }


def _plat_to_dict(p):
    return {
        "name": p.name, "designation": p.designation, "type": p.type,
        "manufacturer": p.manufacturer, "origin": p.origin,
        "year_adopted": p.year_adopted,
        "in_service_count": p.in_service_count,
        "caliber_mm": p.caliber_mm,
        "barrel_length_calibers": p.barrel_length_calibers,
        "muzzle_velocity_ms": p.muzzle_velocity_ms,
        "elevation_range_deg": list(p.elevation_range_deg),
        "munitions": [_mun_to_dict(m) for m in p.munitions],
        "crew": p.crew, "rounds_onboard": p.rounds_onboard,
        "rate_of_fire_sustained_rpm": p.rate_of_fire_sustained_rpm,
        "rate_of_fire_burst_rpm": p.rate_of_fire_burst_rpm,
        "rounds_per_engagement": p.rounds_per_engagement,
        "combat_weight_kg": p.combat_weight_kg,
        "max_road_speed_kmh": p.max_road_speed_kmh,
        "operational_range_km": p.operational_range_km,
        "emplacement_time_s": p.emplacement_time_s,
        "displacement_time_s": p.displacement_time_s,
        "tau_t_baseline_min": p.tau_t_baseline_min,
        "fire_control_system": p.fire_control_system,
        "digital_fire_control": p.digital_fire_control,
        "typical_engagement_range_km": p.typical_engagement_range_km,
        "primary_precision_munition": p.primary_precision_munition,
        "notes": p.notes,
        "operational_lessons_ukraine": p.operational_lessons_ukraine,
        "sources": [_src_to_dict(s) for s in p.sources],
    }


def render_schematics():
    out = {}
    for key in PLATFORM_DISPLAY_ORDER:
        fig = render_weapon_schematic(key, figsize=(8, 3.8))
        buf = io.BytesIO()
        fig.savefig(buf, format="svg", bbox_inches="tight",
                    facecolor="#FAFAF7")
        svg = buf.getvalue().decode("utf-8")
        # Strip xml declaration so it embeds inline cleanly
        if "<svg" in svg:
            svg = svg[svg.index("<svg"):]
        out[key] = svg
    return out


def build():
    payload = {
        "weapons":        {k: _plat_to_dict(p) for k, p in PLATFORMS.items()},
        "platform_order": PLATFORM_DISPLAY_ORDER,
        "presets":        PRESETS,
        "sources":        [_src_to_dict(s) for s in all_unique_sources()],
    }
    schematics = render_schematics()

    html = HTML_TEMPLATE.replace(
        "/*__DATA__*/ null", json.dumps(payload, ensure_ascii=False)
    )
    for key, svg in schematics.items():
        html = html.replace(f"<!--__SCHEMATIC_{key.upper()}__-->", svg)

    out_path = Path("coordination_tax.html")
    out_path.write_text(html, encoding="utf-8")
    print(f"Built: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>The Coordination Tax · Field Artillery Edition</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet" />
<style>
:root {
  --bg-page: #F7F2EC;
  --bg-card: #FFFFFF;
  --bg-dark: #1B2333;
  --bg-dark-2: #232B3A;
  --text-primary: #1A1A18;
  --text-on-dark: #F5F1E8;
  --text-secondary: #5F5E5A;
  --text-tertiary: #8B8780;
  --pink-50:  #FDF4F7;
  --pink-100: #FAE6EB;
  --pink-200: #F4CFD9;
  --pink-300: #E8B5C8;
  --pink-400: #D88FA8;
  --pink-500: #B86B82;
  --pink-600: #8C4D5F;
  --pink-700: #6E3548;
  --pink-800: #4F2632;
  --teal:  #5E8A7C;
  --amber: #C19A5C;
  --red:   #A85659;
  --border: rgba(0,0,0,0.08);
  --border-pink: rgba(216,143,168,0.30);
}
*, *::before, *::after { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--bg-page);
  color: var(--text-primary);
  font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 14px;
  line-height: 1.55;
}
h1 {
  font-family: Helvetica, 'Helvetica Neue', Arial, sans-serif;
  font-weight: 500; font-size: 3.0rem; line-height: 1.05;
  letter-spacing: -0.025em; margin: 0 0 0.4rem 0;
}
h2 {
  font-family: Helvetica, 'Helvetica Neue', Arial, sans-serif;
  font-weight: 500; font-size: 1.45rem;
  letter-spacing: -0.01em; margin: 1.6rem 0 0.6rem 0;
}
h3 { font-weight: 500; font-size: 1.05rem; margin: 1.2rem 0 0.4rem 0; }
h4 {
  font-weight: 500; font-size: 0.78rem; color: var(--text-secondary);
  text-transform: uppercase; letter-spacing: 0.10em;
  margin: 1rem 0 0.5rem 0;
}
p { margin: 0.5rem 0; }
a { color: var(--pink-600); }

/* Layout */
.layout {
  display: grid;
  grid-template-columns: 320px 1fr;
  min-height: 100vh;
}
.sidebar {
  background: var(--bg-dark);
  color: var(--text-on-dark);
  padding: 1.6rem 1.4rem 3rem 1.4rem;
  position: sticky; top: 0;
  height: 100vh;
  overflow-y: auto;
  border-right: 1px solid var(--border);
}
.sidebar h1 {
  font-size: 1.5rem;
  color: var(--text-on-dark);
  margin-bottom: 0.1rem;
}
.sidebar .version-tag {
  font-family: 'DM Mono', monospace;
  font-size: 9.5px;
  letter-spacing: 0.10em;
  text-transform: uppercase;
  color: rgba(245, 241, 232, 0.45);
  margin-bottom: 1.6rem;
}
.sidebar hr {
  border: 0;
  border-top: 1px solid rgba(255, 255, 255, 0.10);
  margin: 1.4rem 0;
}
.sidebar h4 {
  color: var(--pink-300);
  font-size: 10px;
  letter-spacing: 0.14em;
  margin: 0.5rem 0 0.4rem 0;
}
.sidebar .control-group { margin-bottom: 1.0rem; }
.sidebar label {
  display: block;
  font-family: 'DM Mono', monospace;
  font-size: 11px;
  color: var(--pink-300);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.35rem;
}
.sidebar select, .sidebar input[type=range] {
  width: 100%;
}
.sidebar select {
  padding: 7px 9px;
  background: rgba(255, 255, 255, 0.06);
  color: var(--text-on-dark);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 4px;
  font-family: inherit;
  font-size: 13px;
}
.sidebar select:focus {
  outline: 2px solid var(--pink-400);
  outline-offset: -2px;
}
.sidebar input[type=range] {
  -webkit-appearance: none; appearance: none;
  background: transparent;
  margin: 0.4rem 0 0 0;
}
.sidebar input[type=range]::-webkit-slider-runnable-track {
  height: 3px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 2px;
}
.sidebar input[type=range]::-moz-range-track {
  height: 3px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 2px;
}
.sidebar input[type=range]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px; height: 14px;
  border-radius: 50%;
  background: var(--pink-300);
  border: 2px solid var(--bg-dark);
  margin-top: -6px;
  cursor: pointer;
}
.sidebar input[type=range]::-moz-range-thumb {
  width: 14px; height: 14px;
  border-radius: 50%;
  background: var(--pink-300);
  border: 2px solid var(--bg-dark);
  cursor: pointer;
}
.sidebar .slider-row {
  display: flex; justify-content: space-between; align-items: baseline;
  font-family: 'DM Mono', monospace;
  font-size: 11px;
}
.sidebar .slider-row .slider-value {
  color: var(--text-on-dark);
  font-weight: 500;
}
.sidebar .platform-radio {
  display: flex; flex-direction: column; gap: 4px;
}
.sidebar .platform-radio label {
  display: flex; align-items: center; gap: 8px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 4px;
  padding: 8px 10px;
  font-family: inherit; font-size: 12.5px;
  color: var(--text-on-dark);
  text-transform: none; letter-spacing: 0;
  cursor: pointer;
  transition: all 0.15s ease;
}
.sidebar .platform-radio label:hover {
  background: rgba(216, 143, 168, 0.10);
  border-color: rgba(216, 143, 168, 0.30);
}
.sidebar .platform-radio input[type=radio] {
  accent-color: var(--pink-400);
}
.sidebar .platform-radio label.selected {
  background: rgba(216, 143, 168, 0.15);
  border-color: var(--pink-400);
}
.sidebar .checkbox-row {
  display: flex; align-items: center; gap: 8px;
  font-size: 12.5px;
  color: var(--text-on-dark);
  text-transform: none; letter-spacing: 0;
  margin: 0.4rem 0;
}
.sidebar .checkbox-row input[type=checkbox] {
  accent-color: var(--pink-400);
}
.sidebar .baseline-display {
  background: rgba(216, 143, 168, 0.10);
  border-radius: 4px;
  padding: 8px 12px;
  font-family: 'DM Mono', monospace;
  font-size: 12px;
  color: var(--text-on-dark);
  margin-top: 0.5rem;
}

/* Main content area */
.content {
  padding: 2.5rem 2.5rem 5rem 2.5rem;
  max-width: 1200px;
}
.header-banner {
  margin: -2.5rem -2.5rem 2rem -2.5rem;
  padding: 1.8rem 2.5rem 2.2rem 2.5rem;
  background: linear-gradient(180deg, var(--pink-50) 0%, transparent 100%);
  border-bottom: 1px solid var(--border);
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
  margin-top: 0.6rem;
  max-width: 720px;
  line-height: 1.55;
}
.preset-banner {
  background: var(--bg-dark);
  color: var(--text-on-dark);
  border-left: 3px solid var(--pink-400);
  padding: 14px 18px;
  margin: 0 0 1.8rem 0;
  border-radius: 0 4px 4px 0;
  font-size: 13.5px;
  line-height: 1.55;
}
.preset-banner b { color: var(--pink-300); }

/* Metrics row */
.metrics-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 2rem;
}
.metric-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 14px 16px;
  transition: all 0.2s ease;
}
.metric-card:hover {
  border-color: var(--border-pink);
  transform: translateY(-1px);
}
.metric-label {
  font-family: 'DM Mono', monospace;
  font-size: 9.5px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--pink-600);
  font-weight: 500;
}
.metric-value {
  font-size: 1.7rem;
  font-weight: 500;
  margin: 4px 0 0 0;
  color: var(--text-primary);
  font-feature-settings: 'tnum';
}
.metric-delta {
  font-family: 'DM Mono', monospace;
  font-size: 11px;
  color: var(--text-tertiary);
  margin-top: 2px;
}
.metric-delta.warn { color: var(--red); }
.metric-delta.good { color: var(--teal); }

/* Tabs */
.tabs {
  display: flex;
  border-bottom: 1px solid var(--border);
  margin-bottom: 1.8rem;
  gap: 0;
}
.tab-btn {
  background: transparent;
  border: 0;
  border-bottom: 2px solid transparent;
  padding: 13px 20px;
  font-family: inherit;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-tertiary);
  cursor: pointer;
  transition: all 0.15s ease;
  margin-bottom: -1px;
}
.tab-btn:hover {
  color: var(--pink-700);
  background: var(--pink-50);
}
.tab-btn.active {
  color: var(--pink-700);
  border-bottom-color: var(--pink-500);
}
.tab-panel { display: none; }
.tab-panel.active { display: block; }

/* Info boxes */
.info-box {
  background: var(--pink-50);
  border-left: 3px solid var(--pink-400);
  padding: 14px 18px;
  margin: 16px 0;
  border-radius: 0 4px 4px 0;
  font-size: 13.5px;
  line-height: 1.6;
  color: var(--pink-800);
}
.info-box.warn { background: #FBEAEA; border-left-color: var(--red); color: #4A1313; }
.info-box.good { background: #E8F0EB; border-left-color: var(--teal); color: #1F3D34; }

/* Spec table */
.spec-table {
  width: 100%; border-collapse: collapse;
  font-size: 13px;
}
.spec-table tr { border-bottom: 1px solid var(--border); }
.spec-table tr:last-child { border-bottom: none; }
.spec-table td { padding: 10px 0; }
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
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 14px 18px;
  margin: 6px 0;
  transition: all 0.15s ease;
}
.munition-card.selected {
  border: 1.5px solid var(--pink-400);
  background: var(--pink-50);
  box-shadow: 0 2px 8px rgba(216, 143, 168, 0.15);
}
.munition-head {
  display: flex; justify-content: space-between; align-items: baseline;
}
.munition-name { font-weight: 500; font-size: 14px; }
.munition-type {
  color: var(--text-secondary); font-size: 12px;
  margin-left: 12px; font-family: 'DM Mono', monospace;
}
.munition-stats {
  font-family: 'DM Mono', monospace; font-size: 12.5px;
  color: var(--text-primary);
}
.munition-notes {
  font-size: 12.5px; color: var(--text-secondary);
  margin-top: 8px; line-height: 1.55;
}
.munition-sources {
  font-size: 11px; color: var(--text-tertiary);
  margin-top: 6px; font-family: 'DM Mono', monospace;
}

/* Source card */
.source-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-left: 3px solid var(--pink-400);
  border-radius: 0 4px 4px 0;
  padding: 14px 18px;
  margin: 8px 0;
  font-size: 13.5px;
  line-height: 1.55;
}
.source-pub {
  color: var(--pink-700);
  font-weight: 500;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.10em;
}
.source-title { font-style: italic; }
.source-author { font-weight: 500; }
.source-meta {
  color: var(--text-tertiary);
  font-family: 'DM Mono', monospace;
  font-size: 11.5px;
}
.source-url {
  color: var(--pink-600); font-size: 11.5px;
  font-family: 'DM Mono', monospace; word-break: break-all;
}
.source-note {
  color: var(--text-secondary); font-size: 12.5px;
  font-style: italic; margin-top: 6px; padding-top: 6px;
  border-top: 1px dashed var(--border);
}

/* Badge */
.badge {
  display: inline-block;
  font-family: 'DM Mono', monospace;
  font-size: 10px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  padding: 4px 10px;
  border-radius: 3px;
  margin-right: 6px;
}
.badge-pink { color: var(--pink-700); background: var(--pink-100); border: 1px solid var(--border-pink); }
.badge-dark { color: var(--text-on-dark); background: var(--bg-dark); }
.badge-amber { color: #6B4F1A; background: #F4E5C5; }

/* Two columns */
.two-col {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 1.6rem;
  margin-bottom: 1rem;
}
.three-col {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.6rem;
}

/* Divider */
hr.divider { border: 0; border-top: 1px solid var(--border); margin: 2rem 0; }

/* Diorama and other SVGs */
.viz-frame {
  background: #FAFAF7;
  border-radius: 6px;
  border: 1px solid var(--border);
  padding: 10px;
}
.viz-frame svg { width: 100%; height: auto; display: block; }

/* Schematic SVG container - matplotlib output is large; constrain it */
.schematic-frame {
  background: #FAFAF7;
  border-radius: 6px;
  border: 1px solid var(--border);
  padding: 0;
  overflow: hidden;
}
.schematic-frame svg {
  width: 100% !important;
  height: auto !important;
  display: block;
}

/* Footer */
.app-footer {
  margin-top: 3rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--border);
  font-family: 'DM Mono', monospace;
  font-size: 10.5px;
  color: var(--text-tertiary);
  letter-spacing: 0.04em;
  line-height: 1.7;
}

@media (max-width: 1000px) {
  .layout { grid-template-columns: 1fr; }
  .sidebar { position: static; height: auto; }
  .metrics-row { grid-template-columns: repeat(2, 1fr); }
  .three-col { grid-template-columns: 1fr; }
  .two-col { grid-template-columns: 1fr; }
}
</style>
</head>
<body>

<div class="layout">

  <aside class="sidebar">
    <h1>Controls</h1>
    <div class="version-tag">Field Artillery Edition · Static build</div>

    <h4>Platform</h4>
    <div class="platform-radio" id="platform-radio"></div>

    <h4>Munition</h4>
    <select id="munition-select"></select>

    <hr />
    <h4>Scenario preset</h4>
    <select id="preset-select"></select>

    <hr />
    <h4>Framework parameters</h4>

    <div class="checkbox-row">
      <input type="checkbox" id="use-baseline" checked />
      <label for="use-baseline" style="margin-bottom: 0; font-family: inherit; font-size: 12.5px; color: var(--text-on-dark); text-transform: none; letter-spacing: 0;">Use platform baseline τ_t</label>
    </div>

    <div id="baseline-display" class="baseline-display">τ_t = <b><span id="baseline-tau-t">1.50</span> min</b> · platform baseline</div>

    <div class="control-group" id="manual-tau-t-group" style="display: none;">
      <div class="slider-row"><label>τ_t · technical latency</label><span class="slider-value"><span id="tau-t-value">1.5</span> min</span></div>
      <input type="range" id="tau-t" min="0.1" max="10" step="0.1" value="1.5" />
    </div>

    <div class="control-group">
      <div class="slider-row"><label>τ_p · procedural latency</label><span class="slider-value"><span id="tau-p-value">5.0</span> min</span></div>
      <input type="range" id="tau-p" min="0" max="30" step="0.5" value="5" />
    </div>

    <div class="control-group">
      <div class="slider-row"><label>T_d · decorrelation</label><span class="slider-value"><span id="td-value">7.0</span> min</span></div>
      <input type="range" id="td" min="1" max="60" step="0.5" value="7" />
    </div>

    <div class="control-group">
      <div class="slider-row"><label>s · technical speedup</label><span class="slider-value"><span id="s-value">1</span>×</span></div>
      <input type="range" id="s" min="1" max="50" step="1" value="1" />
    </div>

    <div class="control-group">
      <div class="slider-row"><label>P₀ · baseline kill</label><span class="slider-value"><span id="p0-value">0.70</span></span></div>
      <input type="range" id="p0" min="0.1" max="1" step="0.05" value="0.7" />
    </div>

    <hr />
    <h4>Operational context</h4>

    <div class="control-group">
      <div class="slider-row"><label>Range to target</label><span class="slider-value"><span id="range-value">20</span> km</span></div>
      <input type="range" id="range-km" min="2" max="40" step="1" value="20" />
    </div>

    <div class="control-group">
      <label style="margin-bottom: 4px;">EW environment</label>
      <select id="ew-env">
        <option value="benign">Benign</option>
        <option value="moderate">Moderate</option>
        <option value="saturation">Saturation</option>
      </select>
    </div>

    <div class="control-group">
      <div class="slider-row"><label>CB radar response</label><span class="slider-value"><span id="cb-value">90</span> s</span></div>
      <input type="range" id="cb-window" min="30" max="600" step="15" value="90" />
    </div>
  </aside>

  <main class="content">
    <div class="header-banner">
      <div class="header-eyebrow">Operational Analysis · Field Artillery</div>
      <h1>The Coordination Tax</h1>
      <p class="header-subtitle">
        Engagement effectiveness in modern fires architectures. The framework
        composes Amdahl's Law with exponential target perishability to expose
        when fires programs are technically bound versus procedurally bound.
        Adjusting framework parameters drives platform-specific weapon behavior
        across four reference systems.
      </p>
    </div>

    <div class="preset-banner" id="preset-banner" style="display: none;"></div>

    <div class="metrics-row">
      <div class="metric-card">
        <div class="metric-label">Coordination tax · K</div>
        <div class="metric-value" id="m-k">—</div>
        <div class="metric-delta" id="m-k-delta"></div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Total cycle</div>
        <div class="metric-value" id="m-cycle">—</div>
        <div class="metric-delta" id="m-cycle-delta"></div>
      </div>
      <div class="metric-card">
        <div class="metric-label">E / P₀ recoverable</div>
        <div class="metric-value" id="m-e">—</div>
        <div class="metric-delta" id="m-e-delta"></div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Time of flight</div>
        <div class="metric-value" id="m-tof">—</div>
        <div class="metric-delta" id="m-tof-delta"></div>
      </div>
      <div class="metric-card">
        <div class="metric-label">P(kill) · salvo</div>
        <div class="metric-value" id="m-pkill">—</div>
        <div class="metric-delta" id="m-pkill-delta"></div>
      </div>
    </div>

    <nav class="tabs">
      <button class="tab-btn active" data-tab="diorama">Engagement diorama</button>
      <button class="tab-btn" data-tab="timeline">Phase decomposition</button>
      <button class="tab-btn" data-tab="decay">Perishability decay</button>
      <button class="tab-btn" data-tab="specs">Weapon profile</button>
      <button class="tab-btn" data-tab="sources">Sources &amp; citations</button>
    </nav>

    <div class="tab-panel active" id="tab-diorama">
      <h4>Tactical engagement view</h4>
      <div class="viz-frame"><svg id="diorama-svg" viewBox="0 0 1200 650" preserveAspectRatio="xMidYMid meet"></svg></div>
      <div class="info-box" id="regime-interpretation"></div>
      <hr class="divider" />
      <div class="three-col">
        <div>
          <h4>Platform</h4>
          <table class="spec-table" id="diorama-platform-specs"></table>
        </div>
        <div>
          <h4>Munition</h4>
          <table class="spec-table" id="diorama-munition-specs"></table>
        </div>
        <div>
          <h4>Survivability</h4>
          <table class="spec-table" id="diorama-survivability"></table>
        </div>
      </div>
    </div>

    <div class="tab-panel" id="tab-timeline">
      <h4>Engagement cycle · phase decomposition</h4>
      <div class="info-box" id="timeline-info"></div>
      <div class="viz-frame"><svg id="timeline-svg" viewBox="0 0 1100 380" preserveAspectRatio="xMidYMid meet"></svg></div>
      <hr class="divider" />
      <div class="two-col">
        <div>
          <h4>Phase contributions</h4>
          <table class="spec-table" id="timeline-phases"></table>
        </div>
        <div>
          <h4>Threshold checks</h4>
          <div id="timeline-checks"></div>
        </div>
      </div>
    </div>

    <div class="tab-panel" id="tab-decay">
      <h4>Perishability decay curve</h4>
      <div class="info-box" id="decay-info"></div>
      <div class="viz-frame"><svg id="decay-svg" viewBox="0 0 1100 600" preserveAspectRatio="xMidYMid meet"></svg></div>
    </div>

    <div class="tab-panel" id="tab-specs">
      <h2 id="spec-title"></h2>
      <div id="spec-badges" style="margin-bottom: 1rem;"></div>
      <div class="two-col">
        <div class="schematic-frame" id="weapon-schematic-container"></div>
        <table class="spec-table" id="spec-overview"></table>
      </div>
      <hr class="divider" />
      <div class="two-col">
        <div>
          <h4>Ballistics</h4>
          <table class="spec-table" id="spec-ballistics"></table>
          <h4>Firing</h4>
          <table class="spec-table" id="spec-firing"></table>
        </div>
        <div>
          <h4>Mobility</h4>
          <table class="spec-table" id="spec-mobility"></table>
          <h4>Fire control</h4>
          <table class="spec-table" id="spec-fcs"></table>
        </div>
      </div>
      <hr class="divider" />
      <h4>Munitions roster</h4>
      <div id="munitions-list"></div>
      <div id="platform-notes"></div>
      <div id="ukraine-lessons"></div>
    </div>

    <div class="tab-panel" id="tab-sources">
      <h4>Sources &amp; citations</h4>
      <div class="info-box" id="sources-intro"></div>
      <div id="sources-list"></div>
    </div>

    <div class="app-footer">
      Specifications drawn from manufacturer documentation, RUSI commentary on
      Russian artillery in Ukraine, and open-source technical references current
      as of early 2026. All figures unclassified. Coordination tax framework
      composes Amdahl's Law with exponential target-perishability decay.
      Free for non-commercial use with attribution.
    </div>
  </main>

</div>

<!-- Hidden schematic SVGs for the Weapon Profile tab -->
<div id="schematics-store" style="display: none;">
  <div data-key="m777"><!--__SCHEMATIC_M777__--></div>
  <div data-key="m109"><!--__SCHEMATIC_M109__--></div>
  <div data-key="himars"><!--__SCHEMATIC_HIMARS__--></div>
  <div data-key="msta"><!--__SCHEMATIC_MSTA__--></div>
</div>

<script>
"use strict";

// ============================================================================
// EMBEDDED DATA
// ============================================================================
const DATA = /*__DATA__*/ null;

// ============================================================================
// PALETTE (mirrors visualizations.py)
// ============================================================================
const C = {
  pink_50:  '#FDF4F7', pink_100: '#FAE6EB', pink_200: '#F4CFD9',
  pink_300: '#E8B5C8', pink_400: '#D88FA8', pink_500: '#B86B82',
  pink_600: '#8C4D5F', pink_700: '#6E3548', pink_800: '#4F2632',
  bg:       '#FAFAF7', line: '#1A1A18',
  dim:      '#5F5E5A', faint: '#B4B2A9', grid: '#E5E3DC',
  teal: '#5E8A7C', amber: '#C19A5C', red: '#A85659',
  on_dark: '#F5F1E8',
};

// ============================================================================
// STATE
// ============================================================================
const state = {
  platformKey: DATA.platform_order[0],
  munitionIdx: 0,
  presetKey: 'custom',
  useBaseline: true,
  tau_t: 1.5,
  tau_p: 5.0,
  td: 7.0,
  s: 1.0,
  p0: 0.7,
  range_km: 20,
  ew: 'benign',
  cb_window: 90,
};

// ============================================================================
// CORE COMPUTATION (transliterated from simulation.py)
// ============================================================================
function timeOfFlightSeconds(rangeKm, isRocket) {
  if (isRocket) return rangeKm / 0.4;
  const baseFactor = 75.0 / Math.pow(25.0, 0.85);
  return baseFactor * Math.pow(rangeKm, 0.85);
}

function ewFactor(munitionType, env) {
  if (['GPS-guided', 'GPS-corrected', 'ballistic-missile'].includes(munitionType)) {
    return { benign: 1.0, moderate: 0.5, saturation: 0.1 }[env];
  }
  if (munitionType === 'laser-SAL') {
    return { benign: 1.0, moderate: 0.85, saturation: 0.6 }[env];
  }
  if (['GMLRS', 'GMLRS-ER'].includes(munitionType)) {
    return { benign: 1.0, moderate: 0.65, saturation: 0.25 }[env];
  }
  return 1.0;
}

function computeEngagement(platform, params) {
  const tau_t = params.useBaseline ? platform.tau_t_baseline_min : params.tau_t;
  const munition = platform.munitions[params.munitionIdx] || platform.munitions[0];
  const isRocket = ['wheeled_mlrs', 'tracked_mlrs'].includes(platform.type);

  const effRange = Math.min(params.range_km, munition.max_range_km);
  const tof_s = timeOfFlightSeconds(effRange, isRocket);

  const ew = ewFactor(munition.type, params.ew);
  const eff_p0 = params.p0 * ew;

  const cycle_min = tau_t / params.s + params.tau_p;
  const cycle_s = cycle_min * 60;
  const K = params.tau_p / params.td;

  const E = eff_p0 * Math.exp(-cycle_min / params.td);
  const E_max = eff_p0 * Math.exp(-params.tau_p / params.td);

  const cbExposure = platform.displacement_time_s;
  const cbAtRisk = cbExposure > params.cb_window;

  const salvo_n = isRocket
    ? Math.min(platform.rounds_onboard, 6)
    : platform.rounds_per_engagement;
  const salvo_cum = E < 1 ? 1 - Math.pow(1 - E, salvo_n) : E;

  return {
    tau_t: tau_t,
    munition: munition,
    munitionName: munition.full_name,
    tof_s: tof_s,
    ewFactor: ew,
    effP0: eff_p0,
    cycleMin: cycle_min,
    cycleS: cycle_s,
    K: K,
    E: E,
    E_over_P0: eff_p0 > 0 ? E / eff_p0 : 0,
    E_max: E_max,
    E_max_over_P0: eff_p0 > 0 ? E_max / eff_p0 : 0,
    cbExposure: cbExposure,
    cbAtRisk: cbAtRisk,
    salvoN: salvo_n,
    salvoCum: salvo_cum,
    isRocket: isRocket,
    effRange: effRange,
  };
}

// ============================================================================
// SVG HELPERS
// ============================================================================
const SVG_NS = 'http://www.w3.org/2000/svg';

function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); }

function svgEl(tag, attrs = {}, children = []) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    el.setAttribute(k, v);
  }
  for (const c of children) {
    if (typeof c === 'string') el.appendChild(document.createTextNode(c));
    else if (c) el.appendChild(c);
  }
  return el;
}

// ============================================================================
// VISUALIZATION 1: ENGAGEMENT DIORAMA
// ============================================================================
function drawDiorama(svg, platform, params, result) {
  clear(svg);

  const W = 1200, H = 650;
  const groundY = H - 110;
  const skyTop = 60;
  const weaponX = 110;
  const targetX = 1050;

  // Subtle sky gradient
  for (let i = 0; i < 14; i++) {
    const y = groundY - (skyTop) - 30 + i * 12;
    const a = (1 - i / 14) * 0.04;
    svg.appendChild(svgEl('rect', {
      x: 0, y: groundY - skyTop - 10 + i * 8, width: W, height: 8,
      fill: C.pink_200, opacity: a,
    }));
  }

  // Ground line
  svg.appendChild(svgEl('line', {
    x1: 0, y1: groundY, x2: W, y2: groundY,
    stroke: C.line, 'stroke-width': 1.2,
  }));

  // Ground texture
  const seed = 17;
  let s = seed;
  function rand() { s = (s * 9301 + 49297) % 233280; return s / 233280; }
  for (let i = 0; i < 200; i++) {
    svg.appendChild(svgEl('circle', {
      cx: rand() * W, cy: groundY + 6 + rand() * 90,
      r: 1.2, fill: C.faint, opacity: 0.5,
    }));
  }

  // Range scale
  const rangeKm = result.effRange.toFixed(1);
  svg.appendChild(svgEl('line', {
    x1: weaponX, y1: H - 50, x2: targetX, y2: H - 50,
    stroke: C.dim, 'stroke-width': 0.8,
    'marker-start': 'url(#arrow-start)', 'marker-end': 'url(#arrow-end)',
  }));
  // Arrow markers
  const defs = svgEl('defs');
  const mkArrow = (id, refX) => svgEl('marker', {
    id: id, viewBox: '0 0 10 10', refX: refX, refY: 5,
    markerWidth: 6, markerHeight: 6, orient: 'auto',
  }, [svgEl('path', { d: 'M 0 0 L 10 5 L 0 10 z', fill: C.dim })]);
  defs.appendChild(mkArrow('arrow-start', 0));
  defs.appendChild(mkArrow('arrow-end', 10));
  svg.appendChild(defs);
  svg.appendChild(svgEl('text', {
    x: (weaponX + targetX) / 2, y: H - 22,
    'text-anchor': 'middle',
    'font-size': 13, fill: C.dim, 'font-style': 'italic',
    'font-family': 'DM Sans, sans-serif',
  }, [`engagement range  ·  ${rangeKm} km`]));

  // Weapon (icon)
  const wBoxX = weaponX - 40;
  const wBoxY = groundY - 80;
  svg.appendChild(svgEl('rect', {
    x: wBoxX, y: wBoxY, width: 95, height: 70, rx: 6, ry: 6,
    fill: C.pink_500, stroke: C.pink_700, 'stroke-width': 1.2,
  }));
  // Wheels for towed/wheeled
  if (platform.type === 'towed_tube' || platform.type === 'wheeled_mlrs') {
    svg.appendChild(svgEl('circle', { cx: wBoxX + 25, cy: wBoxY + 70, r: 12, fill: C.pink_700 }));
    svg.appendChild(svgEl('circle', { cx: wBoxX + 70, cy: wBoxY + 70, r: 12, fill: C.pink_700 }));
  } else {
    // tracks
    svg.appendChild(svgEl('rect', {
      x: wBoxX - 4, y: wBoxY + 64, width: 103, height: 14,
      fill: C.pink_700,
    }));
  }
  // Barrel
  const barrelAngle = result.isRocket ? -50 : -32;
  const angleRad = barrelAngle * Math.PI / 180;
  const bx0 = wBoxX + 70, by0 = wBoxY + 25;
  const bx1 = bx0 + 75 * Math.cos(angleRad);
  const by1 = by0 + 75 * Math.sin(angleRad);
  svg.appendChild(svgEl('line', {
    x1: bx0, y1: by0, x2: bx1, y2: by1,
    stroke: C.pink_700, 'stroke-width': 7, 'stroke-linecap': 'round',
  }));
  svg.appendChild(svgEl('text', {
    x: weaponX + 5, y: wBoxY - 10, 'text-anchor': 'middle',
    'font-size': 12, 'font-weight': 500, fill: C.line,
    'font-family': 'DM Sans, sans-serif',
  }, [platform.designation]));

  // Drone
  const droneX = (weaponX + targetX) / 2 + 80;
  const droneY = skyTop + 60;
  // drone body
  svg.appendChild(svgEl('polygon', {
    points: `${droneX - 18},${droneY} ${droneX},${droneY - 11} ${droneX + 18},${droneY} ${droneX},${droneY + 6}`,
    fill: C.line,
  }));
  // wings
  svg.appendChild(svgEl('line', {
    x1: droneX - 32, y1: droneY, x2: droneX + 32, y2: droneY,
    stroke: C.line, 'stroke-width': 2,
  }));
  // antenna
  svg.appendChild(svgEl('line', {
    x1: droneX, y1: droneY - 11, x2: droneX, y2: droneY - 27,
    stroke: C.line, 'stroke-width': 1,
  }));
  svg.appendChild(svgEl('circle', { cx: droneX, cy: droneY - 28, r: 3.5, fill: C.teal }));

  // Sensor links
  svg.appendChild(svgEl('line', {
    x1: droneX, y1: droneY + 7,
    x2: targetX - 30, y2: groundY - 35,
    stroke: C.teal, 'stroke-width': 1, 'stroke-dasharray': '5 4', opacity: 0.6,
  }));
  svg.appendChild(svgEl('text', {
    x: (droneX + targetX) / 2 - 30, y: (droneY + groundY) / 2 - 20,
    'font-size': 11, fill: C.teal, opacity: 0.85,
    'font-style': 'italic', 'text-anchor': 'middle',
    transform: `rotate(-22 ${(droneX + targetX) / 2 - 30} ${(droneY + groundY) / 2 - 20})`,
    'font-family': 'DM Sans, sans-serif',
  }, ['ISR feed']));
  svg.appendChild(svgEl('line', {
    x1: droneX, y1: droneY + 7,
    x2: weaponX + 30, y2: groundY - 50,
    stroke: C.teal, 'stroke-width': 0.8,
    'stroke-dasharray': '5 4', opacity: 0.4,
  }));

  // Target (vehicle silhouette)
  const tx = targetX, ty = groundY - 50;
  svg.appendChild(svgEl('rect', {
    x: tx - 38, y: ty, width: 76, height: 28, fill: C.line,
  }));
  svg.appendChild(svgEl('rect', {
    x: tx - 22, y: ty - 16, width: 44, height: 16, fill: C.line,
  }));
  svg.appendChild(svgEl('line', {
    x1: tx + 22, y1: ty - 8, x2: tx + 50, y2: ty - 8,
    stroke: C.line, 'stroke-width': 2.5, 'stroke-linecap': 'round',
  }));
  for (const ox of [-28, -10, 10, 28]) {
    svg.appendChild(svgEl('circle', { cx: tx + ox, cy: ty + 30, r: 5.5, fill: C.line }));
  }
  // Reticle
  svg.appendChild(svgEl('circle', {
    cx: tx, cy: ty, r: 70, fill: 'none',
    stroke: C.pink_500, 'stroke-width': 1.4, opacity: 0.55,
    'stroke-dasharray': '6 5',
  }));
  svg.appendChild(svgEl('circle', {
    cx: tx, cy: ty, r: 95, fill: 'none',
    stroke: C.pink_500, 'stroke-width': 0.7, opacity: 0.30,
    'stroke-dasharray': '2 4',
  }));

  // Trajectory parabola
  const apexY = result.isRocket ? skyTop + 100 : skyTop + 180;
  const startX = bx1, startY = by1;
  const endX = tx, endY = ty + 5;
  const ctrlX = (startX + endX) / 2;
  const ctrlY = apexY - 80;
  const pathD = `M ${startX} ${startY} Q ${ctrlX} ${ctrlY} ${endX} ${endY}`;
  svg.appendChild(svgEl('path', {
    d: pathD, fill: 'none', stroke: C.pink_700,
    'stroke-width': 4, opacity: 0.10,
  }));
  svg.appendChild(svgEl('path', {
    d: pathD, fill: 'none', stroke: C.pink_700,
    'stroke-width': 1.8,
  }));
  // Round at apex
  function ptOnParabola(t) {
    const x = (1 - t) * (1 - t) * startX + 2 * (1 - t) * t * ctrlX + t * t * endX;
    const y = (1 - t) * (1 - t) * startY + 2 * (1 - t) * t * ctrlY + t * t * endY;
    return [x, y];
  }
  const [apexPx, apexPy] = ptOnParabola(0.5);
  svg.appendChild(svgEl('circle', {
    cx: apexPx, cy: apexPy, r: 7, fill: C.pink_700,
    stroke: C.bg, 'stroke-width': 2,
  }));
  for (const t of [0.2, 0.35, 0.65, 0.8]) {
    const [px, py] = ptOnParabola(t);
    const op = 0.6 - 0.5 * Math.abs(t - 0.5);
    svg.appendChild(svgEl('circle', {
      cx: px, cy: py, r: 2.5, fill: C.pink_700, opacity: op,
    }));
  }

  // Timing badges (top)
  const badges = [
    { label: `τ_t = ${result.tau_t.toFixed(1)} min`, fill: C.pink_300 },
    { label: `τ_p = ${params.tau_p.toFixed(1)} min`, fill: C.pink_500 },
    { label: `TOF = ${result.tof_s.toFixed(0)} s`, fill: C.amber },
    { label: `T_d = ${params.td.toFixed(1)} min`, fill: C.red },
  ];
  let bx = 60;
  for (const b of badges) {
    const txtW = b.label.length * 7 + 22;
    svg.appendChild(svgEl('rect', {
      x: bx, y: 18, width: txtW, height: 26, rx: 13, ry: 13,
      fill: b.fill,
    }));
    svg.appendChild(svgEl('text', {
      x: bx + txtW / 2, y: 35, 'text-anchor': 'middle',
      'font-size': 11, 'font-family': 'DM Mono, monospace',
      'font-weight': 500, fill: '#FFFFFF',
    }, [b.label]));
    bx += txtW + 10;
  }

  // Outcome panel
  const oColor = result.K > 1 ? C.red : (result.K > 0.3 ? C.amber : C.teal);
  const opanX = W - 180;
  const opanY = 70;
  svg.appendChild(svgEl('rect', {
    x: opanX, y: opanY, width: 160, height: 92, rx: 6, ry: 6,
    fill: '#FFFFFF', stroke: oColor, 'stroke-width': 1.6,
  }));
  const lines = [
    `K = ${result.K.toFixed(2)}`,
    `E / P₀ = ${(result.E_over_P0 * 100).toFixed(1)}%`,
    `P(kill) = ${(result.salvoCum * 100).toFixed(0)}%`,
  ];
  lines.forEach((l, i) => {
    svg.appendChild(svgEl('text', {
      x: opanX + 14, y: opanY + 26 + i * 22,
      'font-size': 13, 'font-family': 'DM Mono, monospace',
      fill: C.line,
    }, [l]));
  });
}

// ============================================================================
// VISUALIZATION 2: TIMELINE
// ============================================================================
function drawTimeline(svg, platform, params, result) {
  clear(svg);

  const W = 1100, H = 380;
  const margin = { top: 60, right: 40, bottom: 110, left: 40 };
  const plotW = W - margin.left - margin.right;
  const plotH = 60;
  const barY = H / 2 - 50;

  const phases = [
    { name: 'Sensing & detection', dur: result.tau_t * 60 * 0.3, color: C.pink_200 },
    { name: 'Fire control compute', dur: result.tau_t * 60 * 0.5 / params.s, color: C.pink_300 },
    { name: 'Crew drill & laying', dur: result.tau_t * 60 * 0.2 / params.s, color: C.pink_400 },
    { name: 'FSCM / clearance', dur: params.tau_p * 60, color: C.pink_600 },
    { name: 'Time of flight', dur: result.tof_s, color: C.amber },
  ];
  const total = phases.reduce((a, p) => a + p.dur, 0);
  const tdSec = params.td * 60;
  const xMax = Math.max(total * 1.05, tdSec * 1.1);
  const xScale = v => margin.left + (v / xMax) * plotW;

  // Stacked bar
  let cum = 0;
  for (const p of phases) {
    if (p.dur <= 0.01) continue;
    const x = xScale(cum);
    const w = xScale(cum + p.dur) - x;
    svg.appendChild(svgEl('rect', {
      x: x, y: barY, width: w, height: plotH,
      fill: p.color, stroke: C.bg, 'stroke-width': 2,
    }));
    if (w > 50) {
      svg.appendChild(svgEl('text', {
        x: x + w / 2, y: barY + plotH / 2 + 4,
        'text-anchor': 'middle', 'font-size': 11,
        'font-family': 'DM Sans, sans-serif',
        fill: [C.pink_600, C.pink_700].includes(p.color) ? '#FFFFFF' : C.line,
        'font-weight': 500,
      }, [`${p.dur.toFixed(0)}s`]));
    }
    cum += p.dur;
  }

  // T_d marker
  const tdX = xScale(tdSec);
  if (tdX < W) {
    svg.appendChild(svgEl('line', {
      x1: tdX, y1: barY - 10, x2: tdX, y2: barY + plotH + 30,
      stroke: C.red, 'stroke-width': 1.4,
      'stroke-dasharray': '5 4', opacity: 0.7,
    }));
    svg.appendChild(svgEl('text', {
      x: tdX + 6, y: barY - 16, 'font-size': 12,
      fill: C.red, 'font-family': 'DM Sans, sans-serif',
    }, [`T_d = ${params.td.toFixed(1)} min`]));
  }

  // CB marker
  const cbX = xScale(params.cb_window);
  if (cbX < W) {
    svg.appendChild(svgEl('line', {
      x1: cbX, y1: barY - 10, x2: cbX, y2: barY + plotH + 30,
      stroke: C.teal, 'stroke-width': 1.4,
      'stroke-dasharray': '2 4', opacity: 0.7,
    }));
    svg.appendChild(svgEl('text', {
      x: cbX + 6, y: barY + plotH + 50, 'font-size': 11,
      fill: C.teal, 'font-family': 'DM Sans, sans-serif',
    }, [`CB radar ~${params.cb_window}s`]));
  }

  // Total annotation
  const totalX2 = xScale(total);
  svg.appendChild(svgEl('line', {
    x1: margin.left, y1: barY - 28, x2: totalX2, y2: barY - 28,
    stroke: C.dim, 'stroke-width': 0.6,
    'marker-start': 'url(#arr-l)', 'marker-end': 'url(#arr-r)',
  }));
  const defs = svgEl('defs');
  defs.appendChild(svgEl('marker', {
    id: 'arr-l', viewBox: '0 0 10 10', refX: 0, refY: 5,
    markerWidth: 6, markerHeight: 6, orient: 'auto',
  }, [svgEl('path', { d: 'M 10 0 L 0 5 L 10 10 z', fill: C.dim })]));
  defs.appendChild(svgEl('marker', {
    id: 'arr-r', viewBox: '0 0 10 10', refX: 10, refY: 5,
    markerWidth: 6, markerHeight: 6, orient: 'auto',
  }, [svgEl('path', { d: 'M 0 0 L 10 5 L 0 10 z', fill: C.dim })]));
  svg.appendChild(defs);
  svg.appendChild(svgEl('text', {
    x: (margin.left + totalX2) / 2, y: barY - 36, 'text-anchor': 'middle',
    'font-size': 12, fill: C.line, 'font-weight': 500,
    'font-family': 'DM Sans, sans-serif',
  }, [`Total engagement window: ${total.toFixed(0)}s (${(total / 60).toFixed(1)} min)`]));

  // X axis
  svg.appendChild(svgEl('line', {
    x1: margin.left, y1: barY + plotH + 4, x2: W - margin.right, y2: barY + plotH + 4,
    stroke: C.faint, 'stroke-width': 0.6,
  }));
  // Ticks
  const tickCount = 8;
  for (let i = 0; i <= tickCount; i++) {
    const t = (xMax * i / tickCount);
    const x = xScale(t);
    svg.appendChild(svgEl('line', {
      x1: x, y1: barY + plotH + 4, x2: x, y2: barY + plotH + 8,
      stroke: C.faint,
    }));
    svg.appendChild(svgEl('text', {
      x: x, y: barY + plotH + 22,
      'text-anchor': 'middle', 'font-size': 10,
      fill: C.dim, 'font-family': 'DM Mono, monospace',
    }, [t.toFixed(0)]));
  }
  svg.appendChild(svgEl('text', {
    x: W / 2, y: barY + plotH + 80, 'text-anchor': 'middle',
    'font-size': 12, fill: C.dim, 'font-family': 'DM Sans, sans-serif',
  }, ['Seconds from fire mission receipt']));

  // Legend (below)
  const legY = H - 35;
  let legX = margin.left;
  for (const p of phases) {
    svg.appendChild(svgEl('rect', {
      x: legX, y: legY, width: 14, height: 14, fill: p.color,
    }));
    svg.appendChild(svgEl('text', {
      x: legX + 20, y: legY + 11, 'font-size': 10.5,
      fill: C.line, 'font-family': 'DM Sans, sans-serif',
    }, [`${p.name}: ${p.dur.toFixed(0)}s`]));
    legX += 12 + 22 + (p.name + `: ${p.dur.toFixed(0)}s`).length * 5.5;
  }
}

// ============================================================================
// VISUALIZATION 3: DECAY CURVE
// ============================================================================
function drawDecay(svg, platform, params, result) {
  clear(svg);

  const W = 1100, H = 600;
  const m = { top: 50, right: 220, bottom: 60, left: 70 };
  const plotW = W - m.left - m.right;
  const plotH = H - m.top - m.bottom;

  const tMax = Math.max(45, result.cycleMin * 1.4, params.td * 4);
  const yMax = Math.max(result.effP0, params.p0) * 1.10;

  const xScale = t => m.left + (t / tMax) * plotW;
  const yScale = y => m.top + plotH - (y / yMax) * plotH;

  // Background
  svg.appendChild(svgEl('rect', {
    x: m.left, y: m.top, width: plotW, height: plotH,
    fill: C.bg,
  }));

  // Grid
  for (let i = 0; i <= 10; i++) {
    const yv = (yMax * i / 10);
    svg.appendChild(svgEl('line', {
      x1: m.left, y1: yScale(yv), x2: m.left + plotW, y2: yScale(yv),
      stroke: C.grid, 'stroke-width': 0.5,
    }));
    svg.appendChild(svgEl('text', {
      x: m.left - 8, y: yScale(yv) + 4,
      'text-anchor': 'end', 'font-size': 10,
      fill: C.dim, 'font-family': 'DM Mono, monospace',
    }, [yv.toFixed(2)]));
  }
  for (let i = 0; i <= 9; i++) {
    const xv = (tMax * i / 9);
    svg.appendChild(svgEl('line', {
      x1: xScale(xv), y1: m.top, x2: xScale(xv), y2: m.top + plotH,
      stroke: C.grid, 'stroke-width': 0.5,
    }));
    svg.appendChild(svgEl('text', {
      x: xScale(xv), y: m.top + plotH + 18,
      'text-anchor': 'middle', 'font-size': 10,
      fill: C.dim, 'font-family': 'DM Mono, monospace',
    }, [xv.toFixed(0)]));
  }

  // Decay curve
  const points = [];
  const N = 200;
  for (let i = 0; i <= N; i++) {
    const t = tMax * i / N;
    const y = result.effP0 * Math.exp(-t / params.td);
    points.push(`${xScale(t).toFixed(2)},${yScale(y).toFixed(2)}`);
  }
  svg.appendChild(svgEl('polyline', {
    points: points.join(' '),
    fill: 'none', stroke: C.line, 'stroke-width': 1.6,
  }));

  // Operating point
  svg.appendChild(svgEl('line', {
    x1: xScale(result.cycleMin), y1: yScale(0),
    x2: xScale(result.cycleMin), y2: yScale(result.E),
    stroke: C.pink_500, 'stroke-width': 0.8, 'stroke-dasharray': '4 4', opacity: 0.6,
  }));
  svg.appendChild(svgEl('circle', {
    cx: xScale(result.cycleMin), cy: yScale(result.E),
    r: 8, fill: C.pink_500, stroke: C.bg, 'stroke-width': 2,
  }));

  // Asymptotic limit (s -> infinity)
  svg.appendChild(svgEl('line', {
    x1: xScale(params.tau_p), y1: yScale(0),
    x2: xScale(params.tau_p), y2: yScale(result.E_max),
    stroke: C.teal, 'stroke-width': 0.8, 'stroke-dasharray': '2 4', opacity: 0.6,
  }));
  // Triangle marker
  const tx_ = xScale(params.tau_p), ty_ = yScale(result.E_max);
  svg.appendChild(svgEl('polygon', {
    points: `${tx_ - 6},${ty_ + 5} ${tx_ + 6},${ty_ + 5} ${tx_},${ty_ - 6}`,
    fill: C.teal, stroke: C.bg, 'stroke-width': 2,
  }));

  // Axis labels
  svg.appendChild(svgEl('text', {
    x: m.left + plotW / 2, y: H - 18,
    'text-anchor': 'middle', 'font-size': 12, fill: C.dim,
    'font-family': 'DM Sans, sans-serif',
  }, ['Cycle time (minutes)']));
  svg.appendChild(svgEl('text', {
    x: 18, y: m.top + plotH / 2,
    'text-anchor': 'middle', 'font-size': 12, fill: C.dim,
    transform: `rotate(-90 18 ${m.top + plotH / 2})`,
    'font-family': 'DM Sans, sans-serif',
  }, ['Engagement probability']));

  // Annotation panel (right side)
  const ax = W - m.right + 10, ay = m.top + 10;
  svg.appendChild(svgEl('rect', {
    x: ax, y: ay, width: m.right - 20, height: 165, rx: 4, ry: 4,
    fill: C.pink_50, stroke: C.pink_400, 'stroke-width': 0.6,
  }));
  const annLines = [
    `K = τ_p / T_d = ${result.K.toFixed(2)}`,
    `E / P₀ = ${(result.E_over_P0 * 100).toFixed(1)}%`,
    `E_max / P₀ = ${(result.E_max_over_P0 * 100).toFixed(1)}%`,
    `Amdahl ceiling = ${result.tau_p > 0 ? ((result.tau_t + params.tau_p) / params.tau_p).toFixed(2) : '∞'}×`,
    `EW degradation = ${((1 - result.ewFactor) * 100).toFixed(0)}%`,
  ];
  annLines.forEach((line, i) => {
    svg.appendChild(svgEl('text', {
      x: ax + 14, y: ay + 28 + i * 22,
      'font-size': 12, 'font-family': 'DM Mono, monospace', fill: C.line,
    }, [line]));
  });

  // Legend
  svg.appendChild(svgEl('circle', {
    cx: ax + 14, cy: ay + 200, r: 6, fill: C.pink_500,
    stroke: C.bg, 'stroke-width': 1.5,
  }));
  svg.appendChild(svgEl('text', {
    x: ax + 28, y: ay + 204, 'font-size': 11.5, fill: C.line,
    'font-family': 'DM Sans, sans-serif',
  }, [`Operating point · E = ${result.E.toFixed(3)}`]));
  svg.appendChild(svgEl('polygon', {
    points: `${ax + 8},${ay + 230} ${ax + 20},${ay + 230} ${ax + 14},${ay + 218}`,
    fill: C.teal, stroke: C.bg, 'stroke-width': 1.5,
  }));
  svg.appendChild(svgEl('text', {
    x: ax + 28, y: ay + 230, 'font-size': 11.5, fill: C.line,
    'font-family': 'DM Sans, sans-serif',
  }, [`Asymptotic · E_max = ${result.E_max.toFixed(3)}`]));

  // Title
  svg.appendChild(svgEl('text', {
    x: m.left, y: 28,
    'font-size': 13, 'font-weight': 500, fill: C.line,
    'font-family': 'DM Sans, sans-serif',
  }, [`Perishability decay · ${platform.name} · ${result.munition.name}`]));
}

// ============================================================================
// PARAMETER COLLECTION
// ============================================================================
function readParams() {
  return {
    useBaseline: document.getElementById('use-baseline').checked,
    tau_t: parseFloat(document.getElementById('tau-t').value),
    tau_p: parseFloat(document.getElementById('tau-p').value),
    td:    parseFloat(document.getElementById('td').value),
    s:     parseFloat(document.getElementById('s').value),
    p0:    parseFloat(document.getElementById('p0').value),
    range_km: parseFloat(document.getElementById('range-km').value),
    ew: document.getElementById('ew-env').value,
    cb_window: parseInt(document.getElementById('cb-window').value),
    munitionIdx: parseInt(document.getElementById('munition-select').value),
  };
}

// ============================================================================
// RENDERING / DOM UPDATES
// ============================================================================
function fmt(n, d = 1) { return Number(n).toFixed(d); }

function updateMetrics(result) {
  document.getElementById('m-k').textContent = fmt(result.K, 2);
  const kDelta = document.getElementById('m-k-delta');
  if (result.K > 1) {
    kDelta.textContent = 'procedurally bound';
    kDelta.className = 'metric-delta warn';
  } else {
    kDelta.textContent = 'technically bound';
    kDelta.className = 'metric-delta good';
  }
  document.getElementById('m-cycle').textContent = `${fmt(result.cycleMin, 1)} min`;
  document.getElementById('m-cycle-delta').textContent = `${fmt(result.cycleS, 0)} s`;

  document.getElementById('m-e').textContent = `${fmt(result.E_over_P0 * 100, 1)}%`;
  document.getElementById('m-e-delta').textContent =
    `asymptote ${fmt(result.E_max_over_P0 * 100, 1)}%`;

  document.getElementById('m-tof').textContent = `${fmt(result.tof_s, 0)} s`;
  document.getElementById('m-tof-delta').textContent = `@ ${fmt(result.effRange, 0)} km`;

  document.getElementById('m-pkill').textContent = `${fmt(result.salvoCum * 100, 0)}%`;
  document.getElementById('m-pkill-delta').textContent = `${result.salvoN} rounds`;
}

function updateInterpretation(result) {
  const box = document.getElementById('regime-interpretation');
  let txt, cls;
  if (result.K > 5) {
    cls = 'warn';
    txt = `<b>K = ${fmt(result.K, 2)} ≫ 1 · deeply procedurally bound.</b> ` +
          `Even with infinite technical investment, only ${fmt(result.E_max_over_P0 * 100, 1)}% ` +
          `of baseline kill probability is recoverable. Doctrinal reform of FSCM clearance ` +
          `authority is the higher-leverage intervention. Network-speed investment is ` +
          `misallocated capital.`;
  } else if (result.K > 1) {
    cls = 'warn';
    txt = `<b>K = ${fmt(result.K, 2)} > 1 · procedurally bound.</b> System has crossed ` +
          `into the regime where technical investment yields rapidly diminishing returns. ` +
          `Asymptotic recovery is ${fmt(result.E_max_over_P0 * 100, 1)}%. The procedural ` +
          `overhead must shrink before further sensor-shooter compression matters.`;
  } else if (result.K > 0.3) {
    cls = '';
    txt = `<b>K = ${fmt(result.K, 2)} · transition zone.</b> Both technical and ` +
          `doctrinal investment yield meaningful returns. This is the regime where the ` +
          `marginal-dollar question between sensor-shooter compression and FSCM reform ` +
          `genuinely needs to be argued.`;
  } else {
    cls = 'good';
    txt = `<b>K = ${fmt(result.K, 2)} ≪ 1 · technically bound.</b> Procedural overhead ` +
          `is small relative to target perishability. Network-speed investment yields the ` +
          `projected returns. This is the regime CJADC2 and JFN architects assume.`;
  }
  box.className = 'info-box ' + cls;
  box.innerHTML = txt;
}

function updateDioramaSpecs(platform, params, result) {
  document.getElementById('diorama-platform-specs').innerHTML = `
    <tr><td>Designation</td><td>${platform.designation}</td></tr>
    <tr><td>Origin</td><td>${platform.origin}</td></tr>
    <tr><td>Year adopted</td><td>${platform.year_adopted}</td></tr>
    <tr><td>Crew</td><td>${platform.crew}</td></tr>
    <tr><td>Burst ROF</td><td>${platform.rate_of_fire_burst_rpm} rpm</td></tr>
  `;
  const m = result.munition;
  document.getElementById('diorama-munition-specs').innerHTML = `
    <tr><td>Selected</td><td>${m.name}</td></tr>
    <tr><td>Type</td><td>${m.type}</td></tr>
    <tr><td>Max range</td><td>${fmt(m.max_range_km, 0)} km</td></tr>
    <tr><td>CEP</td><td>${m.cep_m !== null ? m.cep_m + ' m' : 'unguided'}</td></tr>
    <tr><td>Warhead</td><td>${fmt(m.warhead_kg, 1)} kg</td></tr>
  `;
  const cbStatus = result.cbAtRisk ? 'AT RISK' : 'within window';
  document.getElementById('diorama-survivability').innerHTML = `
    <tr><td>Displacement</td><td>${platform.displacement_time_s} s</td></tr>
    <tr><td>CB window</td><td>${params.cb_window} s</td></tr>
    <tr><td>CB margin</td><td>${(params.cb_window - platform.displacement_time_s >= 0 ? '+' : '') + (params.cb_window - platform.displacement_time_s)} s</td></tr>
    <tr><td>EW degradation</td><td>${fmt((1 - result.ewFactor) * 100, 0)}%</td></tr>
    <tr><td>Effective P₀</td><td>${fmt(result.effP0, 2)}</td></tr>
  `;
}

function updateTimelineDom(platform, params, result) {
  const total = result.cycleS + result.tof_s;
  document.getElementById('timeline-info').innerHTML =
    `From fire mission receipt to round impact: ` +
    `<b>${total.toFixed(0)} sec (${(total / 60).toFixed(1)} min)</b>. ` +
    `Target decorrelation T_d = <b>${params.td.toFixed(1)} min</b> ` +
    `(${(params.td * 60).toFixed(0)} sec). Counter-battery threshold: ` +
    `<b>${params.cb_window} sec</b>.`;

  document.getElementById('timeline-phases').innerHTML = `
    <tr><td>Sensing &amp; detection</td><td>${(result.tau_t * 60 * 0.3).toFixed(1)} s</td></tr>
    <tr><td>Fire control compute</td><td>${(result.tau_t * 60 * 0.5 / params.s).toFixed(1)} s</td></tr>
    <tr><td>Crew drill &amp; laying</td><td>${(result.tau_t * 60 * 0.2 / params.s).toFixed(1)} s</td></tr>
    <tr><td>FSCM clearance</td><td>${(params.tau_p * 60).toFixed(0)} s</td></tr>
    <tr><td>Time of flight</td><td>${result.tof_s.toFixed(1)} s</td></tr>
    <tr><td><b>Total</b></td><td><b>${total.toFixed(0)} s</b></td></tr>
  `;
  let chk;
  if (result.cycleS > params.td * 60) {
    chk = `<div class="info-box warn">Cycle time exceeds target decorrelation. Target has likely repositioned by impact. Engagement is unlikely to be effective.</div>`;
  } else if (result.cycleS > params.td * 60 * 0.5) {
    chk = `<div class="info-box">Cycle time approaches target decorrelation. Marginal engagement; outcome highly sensitive to perishability assumption.</div>`;
  } else {
    chk = `<div class="info-box good">Cycle time well within target dwell. High-confidence engagement.</div>`;
  }
  document.getElementById('timeline-checks').innerHTML = chk;
}

function updateDecayDom(platform, params, result) {
  document.getElementById('decay-info').innerHTML =
    `P(kill | t) = P₀ · exp(−t/T_d) governs target effectiveness as a function ` +
    `of cycle time. The current operating point sits at ` +
    `(${result.cycleMin.toFixed(1)} min, E = ${result.E.toFixed(3)}). ` +
    `The asymptotic limit (s→∞, technical latency removed entirely) sits at ` +
    `(${params.tau_p.toFixed(1)} min, E_max = ${result.E_max.toFixed(3)}).`;
}

function updateSpecsTab(platform, params, result) {
  document.getElementById('spec-title').textContent = platform.name;
  document.getElementById('spec-badges').innerHTML =
    `<span class="badge badge-pink">${platform.designation}</span>` +
    `<span class="badge badge-dark">${platform.origin}</span>` +
    `<span class="badge badge-amber">${platform.year_adopted}</span>`;

  const sc = document.getElementById('weapon-schematic-container');
  const tpl = document.querySelector(`#schematics-store [data-key="${state.platformKey}"]`);
  sc.innerHTML = tpl ? tpl.innerHTML : '';

  document.getElementById('spec-overview').innerHTML = `
    <tr><td>Manufacturer</td><td>${platform.manufacturer}</td></tr>
    <tr><td>In-service inventory</td><td>${platform.in_service_count}</td></tr>
    <tr><td>Platform type</td><td>${platform.type.replace(/_/g, ' ')}</td></tr>
    <tr><td>Fire control</td><td style="font-size: 11px;">${platform.fire_control_system}</td></tr>
    <tr><td>Baseline τ_t</td><td>${platform.tau_t_baseline_min} min</td></tr>
  `;

  const isRocket = ['wheeled_mlrs', 'tracked_mlrs'].includes(platform.type);
  const blDesc = isRocket ? 'rocket' : `L/${platform.barrel_length_calibers}`;
  const mv = platform.muzzle_velocity_ms ? `${platform.muzzle_velocity_ms} m/s` : 'rocket motor';
  document.getElementById('spec-ballistics').innerHTML = `
    <tr><td>Caliber</td><td>${platform.caliber_mm} mm</td></tr>
    <tr><td>Barrel</td><td>${blDesc}</td></tr>
    <tr><td>Muzzle velocity</td><td>${mv}</td></tr>
    <tr><td>Elevation</td><td>${platform.elevation_range_deg[0]}° to +${platform.elevation_range_deg[1]}°</td></tr>
  `;
  document.getElementById('spec-firing').innerHTML = `
    <tr><td>Crew</td><td>${platform.crew}</td></tr>
    <tr><td>Onboard rounds</td><td>${platform.rounds_onboard || 'towed'}</td></tr>
    <tr><td>Sustained ROF</td><td>${platform.rate_of_fire_sustained_rpm} rpm</td></tr>
    <tr><td>Burst ROF</td><td>${platform.rate_of_fire_burst_rpm} rpm</td></tr>
  `;
  document.getElementById('spec-mobility').innerHTML = `
    <tr><td>Combat weight</td><td>${platform.combat_weight_kg.toLocaleString()} kg</td></tr>
    <tr><td>Max road speed</td><td>${platform.max_road_speed_kmh} km/h</td></tr>
    <tr><td>Range</td><td>${platform.operational_range_km} km</td></tr>
    <tr><td>Emplacement</td><td>${platform.emplacement_time_s} s</td></tr>
    <tr><td>Displacement</td><td>${platform.displacement_time_s} s</td></tr>
  `;
  document.getElementById('spec-fcs').innerHTML = `
    <tr><td>Digital FCS</td><td>${platform.digital_fire_control ? 'Yes' : 'No'}</td></tr>
    <tr><td>Primary precision</td><td style="font-size: 11px;">${platform.primary_precision_munition}</td></tr>
  `;

  const munList = document.getElementById('munitions-list');
  munList.innerHTML = '';
  platform.munitions.forEach((m, i) => {
    const sel = i === state.munitionIdx ? 'selected' : '';
    const cep = m.cep_m !== null ? `CEP ${m.cep_m} m` : 'unguided';
    const srcStr = m.sources.map(s => s.author ? `${s.author}, ${s.publisher} (${s.year})` : `${s.publisher} (${s.year})`).join(' · ');
    const card = document.createElement('div');
    card.className = `munition-card ${sel}`;
    card.innerHTML = `
      <div class="munition-head">
        <div>
          <span class="munition-name">${m.full_name}</span>
          <span class="munition-type">${m.type} · ${cep}</span>
        </div>
        <div class="munition-stats">${fmt(m.max_range_km, 1)} km · ${fmt(m.warhead_kg, 1)} kg</div>
      </div>
      ${m.notes ? `<div class="munition-notes">${m.notes}</div>` : ''}
      ${srcStr ? `<div class="munition-sources">Sources: ${srcStr}</div>` : ''}
    `;
    munList.appendChild(card);
  });

  document.getElementById('platform-notes').innerHTML = platform.notes
    ? `<h4>Platform notes</h4><div class="info-box">${platform.notes}</div>` : '';
  document.getElementById('ukraine-lessons').innerHTML = platform.operational_lessons_ukraine
    ? `<h4>Operational lessons · Ukraine 2022-2026</h4><div class="info-box">${platform.operational_lessons_ukraine}</div>` : '';
}

function buildSourcesTab() {
  document.getElementById('sources-intro').innerHTML =
    `<b>${DATA.sources.length} unique sources</b> are cited across the four ` +
    `reference platforms. Citation hierarchy: (1) primary manufacturer ` +
    `documentation, (2) RUSI / CEPA peer-reviewed research, (3) US Army and ` +
    `DoD program documentation, (4) open-source technical (Army Recognition, ` +
    `Army-Technology, Calibre Defence), (5) Wikipedia and Oryx for ` +
    `cross-reference and combat-loss documentation only. ` +
    `All numerical specifications are open-source unclassified figures.`;

  const primary = ['Royal United Services Institute', 'BAE Systems', 'Lockheed Martin',
                   'US Army JPEO Armaments and Ammunition · PM TAS',
                   'DSIAC (Defense Systems Information Analysis Center)'];
  const openTech = ['Army Recognition', 'Army-Technology.com', 'Calibre Defence',
                    'The Defense Post', 'Defense Feeds', 'Global Military'];
  const cross = ['Wikipedia', 'Oryx'];
  const bucket = s => primary.includes(s.publisher) ? 0
                    : openTech.includes(s.publisher) ? 1
                    : cross.includes(s.publisher) ? 2 : 1;
  const sorted = DATA.sources.slice().sort((a, b) => {
    return bucket(a) - bucket(b) || a.publisher.localeCompare(b.publisher) ||
           a.year.localeCompare(b.year);
  });
  const labels = ['Primary research and manufacturer documentation',
                  'Open-source technical references',
                  'Cross-reference sources'];
  const list = document.getElementById('sources-list');
  list.innerHTML = '';
  let lastB = -1;
  for (const s of sorted) {
    const b = bucket(s);
    if (b !== lastB) {
      const h = document.createElement('h4');
      h.textContent = labels[b];
      h.style.marginTop = '1.8rem';
      list.appendChild(h);
      lastB = b;
    }
    const card = document.createElement('div');
    card.className = 'source-card';
    const author = s.author ? `<span class="source-author">${s.author}.</span> ` : '';
    const url = s.url ? `<div class="source-url">${s.url}</div>` : '';
    const note = s.note ? `<div class="source-note">${s.note}</div>` : '';
    card.innerHTML = `
      <div class="source-pub">${s.publisher}</div>
      <div style="margin-top: 4px;">
        ${author}<span class="source-title">"${s.title}"</span>
        <span class="source-meta">· ${s.year}</span>
      </div>
      ${url}${note}
    `;
    list.appendChild(card);
  }
}

// ============================================================================
// INITIALIZATION
// ============================================================================
function buildPlatformRadio() {
  const container = document.getElementById('platform-radio');
  for (const key of DATA.platform_order) {
    const p = DATA.weapons[key];
    const id = `pf-${key}`;
    const wrap = document.createElement('label');
    wrap.htmlFor = id;
    wrap.innerHTML = `<input type="radio" name="platform" value="${key}" id="${id}" ${key === state.platformKey ? 'checked' : ''} /><span>${p.name}</span>`;
    if (key === state.platformKey) wrap.classList.add('selected');
    wrap.querySelector('input').addEventListener('change', e => {
      state.platformKey = e.target.value;
      state.munitionIdx = 0;
      document.querySelectorAll('#platform-radio label').forEach(l => l.classList.remove('selected'));
      wrap.classList.add('selected');
      buildMunitionSelect();
      applyBaseline();
      updateAll();
    });
    container.appendChild(wrap);
  }
}

function buildMunitionSelect() {
  const sel = document.getElementById('munition-select');
  sel.innerHTML = '';
  const p = DATA.weapons[state.platformKey];
  p.munitions.forEach((m, i) => {
    const o = document.createElement('option');
    o.value = i;
    o.textContent = `${m.name} · ${m.max_range_km.toFixed(0)} km`;
    sel.appendChild(o);
  });
  sel.value = state.munitionIdx;
  // Update range slider max based on munition
  const maxRange = Math.min(500, p.munitions[state.munitionIdx].max_range_km);
  const r = document.getElementById('range-km');
  r.max = maxRange;
  if (parseFloat(r.value) > maxRange) r.value = Math.min(20, maxRange);
  document.getElementById('range-value').textContent = r.value;
}

function buildPresetSelect() {
  const sel = document.getElementById('preset-select');
  const o0 = document.createElement('option');
  o0.value = 'custom';
  o0.textContent = 'Custom (manual)';
  sel.appendChild(o0);
  for (const [k, v] of Object.entries(DATA.presets)) {
    const o = document.createElement('option');
    o.value = k;
    o.textContent = v.label;
    sel.appendChild(o);
  }
  sel.addEventListener('change', e => {
    state.presetKey = e.target.value;
    if (state.presetKey !== 'custom') {
      const p = DATA.presets[state.presetKey];
      document.getElementById('tau-t').value = p.tau_t_min;
      document.getElementById('tau-p').value = p.tau_p_min;
      document.getElementById('td').value = p.td_min;
      document.getElementById('p0').value = p.p0;
      document.getElementById('ew-env').value = p.ew_environment;
      // Sync labels
      document.getElementById('tau-t-value').textContent = p.tau_t_min;
      document.getElementById('tau-p-value').textContent = p.tau_p_min.toFixed(1);
      document.getElementById('td-value').textContent = p.td_min.toFixed(1);
      document.getElementById('p0-value').textContent = p.p0.toFixed(2);
    }
    updatePresetBanner();
    updateAll();
  });
}

function updatePresetBanner() {
  const banner = document.getElementById('preset-banner');
  if (state.presetKey === 'custom') {
    banner.style.display = 'none';
  } else {
    const p = DATA.presets[state.presetKey];
    banner.innerHTML = `<b>Active preset:</b> ${p.label}<br><span style="opacity: 0.85; font-size: 13px;">${p.description}</span>`;
    banner.style.display = 'block';
  }
}

function applyBaseline() {
  const p = DATA.weapons[state.platformKey];
  document.getElementById('baseline-tau-t').textContent = p.tau_t_baseline_min.toFixed(2);
  document.getElementById('tau-t').value = p.tau_t_baseline_min;
  document.getElementById('tau-t-value').textContent = p.tau_t_baseline_min.toFixed(1);
}

function bindControls() {
  // Sliders update value labels and trigger update
  const sliders = ['tau-t', 'tau-p', 'td', 's', 'p0', 'range-km', 'cb-window'];
  const labels  = { 'tau-t': 'tau-t-value', 'tau-p': 'tau-p-value', 'td': 'td-value',
                    's': 's-value', 'p0': 'p0-value',
                    'range-km': 'range-value', 'cb-window': 'cb-value' };
  const fmtFn   = { 'tau-t': v => Number(v).toFixed(1), 'tau-p': v => Number(v).toFixed(1),
                    'td': v => Number(v).toFixed(1), 's': v => v,
                    'p0': v => Number(v).toFixed(2), 'range-km': v => v, 'cb-window': v => v };
  sliders.forEach(id => {
    const el = document.getElementById(id);
    el.addEventListener('input', () => {
      document.getElementById(labels[id]).textContent = fmtFn[id](el.value);
      updateAll();
    });
  });

  document.getElementById('munition-select').addEventListener('change', e => {
    state.munitionIdx = parseInt(e.target.value);
    // Update range slider max
    const m = DATA.weapons[state.platformKey].munitions[state.munitionIdx];
    const r = document.getElementById('range-km');
    r.max = Math.min(500, m.max_range_km);
    if (parseFloat(r.value) > r.max) {
      r.value = Math.min(20, r.max);
      document.getElementById('range-value').textContent = r.value;
    }
    updateAll();
  });

  document.getElementById('ew-env').addEventListener('change', updateAll);

  document.getElementById('use-baseline').addEventListener('change', e => {
    const checked = e.target.checked;
    document.getElementById('baseline-display').style.display = checked ? 'block' : 'none';
    document.getElementById('manual-tau-t-group').style.display = checked ? 'none' : 'block';
    if (checked) applyBaseline();
    updateAll();
  });

  // Tabs
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
      // Re-render visualization for the activated tab in case it was hidden
      updateAll();
    });
  });
}

function updateAll() {
  const params = readParams();
  const platform = DATA.weapons[state.platformKey];
  const result = computeEngagement(platform, params);

  updateMetrics(result);
  drawDiorama(document.getElementById('diorama-svg'), platform, params, result);
  drawTimeline(document.getElementById('timeline-svg'), platform, params, result);
  drawDecay(document.getElementById('decay-svg'), platform, params, result);
  updateInterpretation(result);
  updateDioramaSpecs(platform, params, result);
  updateTimelineDom(platform, params, result);
  updateDecayDom(platform, params, result);
  updateSpecsTab(platform, params, result);
}

// Boot
document.addEventListener('DOMContentLoaded', () => {
  buildPlatformRadio();
  buildMunitionSelect();
  buildPresetSelect();
  applyBaseline();
  bindControls();
  buildSourcesTab();
  updateAll();
});
</script>
</body>
</html>
"""


if __name__ == "__main__":
    build()
