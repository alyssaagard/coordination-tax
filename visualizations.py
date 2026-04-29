"""
visualizations.py
=================

Professional-grade matplotlib visualizations for the coordination tax
simulation. These are designed for field-artillery audiences: schematic
side profiles, engagement timeline bars, perishability curves with
operating points, and parameter-sensitivity surfaces.

The aesthetic is closer to a technical manual or RUSI special report
than a marketing illustration: thin lines, restrained color, clear
labeling, accurate proportions where possible. The pink palette is
muted (rose / dusty pink / aubergine) rather than saturated.
"""

from __future__ import annotations

from typing import Sequence

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrow, Polygon, Rectangle, Wedge

from simulation import EngagementParams, EngagementResult, perishability_curve
from weapons import Platform


# =============================================================================
# Softened pink palette — rose/dusty/muted rather than saturated
# =============================================================================

PINK_50  = "#FDF4F7"
PINK_100 = "#FAE6EB"
PINK_200 = "#F4CFD9"
PINK_300 = "#E8AFC0"
PINK_400 = "#D88FA8"   # main softer pink for vehicles
PINK_500 = "#B86B82"   # accent
PINK_600 = "#8C4D5F"   # deep accent
PINK_700 = "#6E3548"   # darkest, for outlines and details
PINK_800 = "#4F2632"

# Neutrals for terrain, background, ancillary
NEUTRAL_BG     = "#FAFAF7"
NEUTRAL_LINE   = "#1A1A18"
NEUTRAL_DIM    = "#5F5E5A"
NEUTRAL_FAINT  = "#B4B2A9"
NEUTRAL_GRID   = "#E5E3DC"

# Semantic accents (muted)
ACCENT_TEAL    = "#5E8A7C"
ACCENT_AMBER   = "#C19A5C"
ACCENT_RED     = "#A85659"


def _setup_axes(ax, title: str | None = None, *,
                spine_color: str = NEUTRAL_FAINT,
                grid: bool = True):
    ax.set_facecolor(NEUTRAL_BG)
    if title:
        ax.set_title(title, fontsize=11, color=NEUTRAL_LINE, pad=10, weight=500)
    for spine in ax.spines.values():
        spine.set_color(spine_color)
        spine.set_linewidth(0.6)
    ax.tick_params(colors=NEUTRAL_DIM, labelsize=9)
    if grid:
        ax.grid(True, color=NEUTRAL_GRID, linewidth=0.5)
        ax.set_axisbelow(True)


# =============================================================================
# Weapon schematic drawings
# =============================================================================

def _draw_m777(ax) -> None:
    """Schematic side profile of M777A2. Coordinates within ax data coords."""
    # Trail legs (back, drawn first)
    ax.plot([2.6, 0.5], [1.4, 0.8], color=PINK_700, linewidth=2.2, solid_capstyle="round")
    ax.plot([2.6, 0.5], [1.4, 1.0], color=PINK_700, linewidth=2.0, solid_capstyle="round", alpha=0.85)
    # Spades
    ax.add_patch(Rectangle((0.30, 0.74), 0.30, 0.18, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Rectangle((0.30, 0.96), 0.28, 0.16, facecolor=PINK_700, edgecolor="none", alpha=0.85))
    # Wheel
    ax.add_patch(Circle((2.7, 0.78), 0.42, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Circle((2.7, 0.78), 0.30, facecolor=PINK_400, edgecolor="none"))
    ax.add_patch(Circle((2.7, 0.78), 0.10, facecolor=PINK_700, edgecolor="none"))
    # Wheel spokes
    for angle in [0, 45, 90, 135]:
        rad = np.radians(angle)
        ax.plot([2.7 - 0.30 * np.cos(rad), 2.7 + 0.30 * np.cos(rad)],
                [0.78 - 0.30 * np.sin(rad), 0.78 + 0.30 * np.sin(rad)],
                color=PINK_700, linewidth=0.7)
    # Carriage
    carriage = Polygon([(2.1, 1.4), (3.4, 1.4), (3.5, 1.0), (2.0, 1.0)],
                       facecolor=PINK_500, edgecolor="none")
    ax.add_patch(carriage)
    # Cradle
    cradle = Polygon([(2.6, 2.0), (3.4, 2.0), (3.5, 1.4), (2.4, 1.4)],
                     facecolor=PINK_500, edgecolor="none")
    ax.add_patch(cradle)
    # Barrel (slight upward elevation)
    angle_rad = np.radians(8)
    barrel_x_start, barrel_y_start = 2.8, 1.85
    barrel_length = 4.0
    bx_end = barrel_x_start + barrel_length * np.cos(angle_rad)
    by_end = barrel_y_start + barrel_length * np.sin(angle_rad)
    # Barrel rectangle (rotated)
    width = 0.22
    perp_x = -np.sin(angle_rad) * width / 2
    perp_y = np.cos(angle_rad) * width / 2
    barrel = Polygon([
        (barrel_x_start - perp_x, barrel_y_start - perp_y),
        (bx_end - perp_x, by_end - perp_y),
        (bx_end + perp_x, by_end + perp_y),
        (barrel_x_start + perp_x, barrel_y_start + perp_y),
    ], facecolor=PINK_400, edgecolor=PINK_600, linewidth=0.6)
    ax.add_patch(barrel)
    # Recoil cylinder above barrel
    recoil_perp_y = np.cos(angle_rad) * (width / 2 + 0.10)
    recoil_perp_x = -np.sin(angle_rad) * (width / 2 + 0.10)
    recoil = Polygon([
        (barrel_x_start + 0.4 * np.cos(angle_rad) + recoil_perp_x,
         barrel_y_start + 0.4 * np.sin(angle_rad) + recoil_perp_y),
        (barrel_x_start + 2.4 * np.cos(angle_rad) + recoil_perp_x,
         barrel_y_start + 2.4 * np.sin(angle_rad) + recoil_perp_y),
        (barrel_x_start + 2.4 * np.cos(angle_rad) + recoil_perp_x + perp_x,
         barrel_y_start + 2.4 * np.sin(angle_rad) + recoil_perp_y + perp_y),
        (barrel_x_start + 0.4 * np.cos(angle_rad) + recoil_perp_x + perp_x,
         barrel_y_start + 0.4 * np.sin(angle_rad) + recoil_perp_y + perp_y),
    ], facecolor=PINK_600, edgecolor="none")
    ax.add_patch(recoil)
    # Breech
    ax.add_patch(Rectangle((2.4, 1.65), 0.45, 0.45, facecolor=PINK_600,
                            edgecolor=PINK_700, linewidth=0.6))
    # Muzzle brake
    mb_x = bx_end - 0.5 * np.cos(angle_rad)
    mb_y = by_end - 0.5 * np.sin(angle_rad)
    mb_perp_y = np.cos(angle_rad) * (width / 2 + 0.06)
    mb_perp_x = -np.sin(angle_rad) * (width / 2 + 0.06)
    mb = Polygon([
        (mb_x + mb_perp_x, mb_y + mb_perp_y),
        (bx_end + mb_perp_x, by_end + mb_perp_y),
        (bx_end - mb_perp_x, by_end - mb_perp_y),
        (mb_x - mb_perp_x, mb_y - mb_perp_y),
    ], facecolor=PINK_600, edgecolor=PINK_700, linewidth=0.6)
    ax.add_patch(mb)


def _draw_m109a7(ax) -> None:
    """Schematic side profile of M109A7 Paladin."""
    # Track assembly
    ax.add_patch(Rectangle((0.3, 0.45), 5.4, 0.55, facecolor=PINK_700, edgecolor="none"))
    # Road wheels (7)
    for x in [0.85, 1.55, 2.25, 2.95, 3.65, 4.35, 5.05]:
        ax.add_patch(Circle((x, 0.65), 0.22, facecolor=PINK_800, edgecolor="none"))
        ax.add_patch(Circle((x, 0.65), 0.13, facecolor=PINK_400, edgecolor="none"))
    # Drive sprocket (front-left convention reversed - facing right means
    # drive at right-front for US convention)
    ax.add_patch(Circle((5.55, 0.85), 0.20, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Circle((5.55, 0.85), 0.12, facecolor=PINK_400, edgecolor="none"))
    ax.add_patch(Circle((0.42, 0.85), 0.18, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Circle((0.42, 0.85), 0.10, facecolor=PINK_400, edgecolor="none"))
    # Hull (sloped front)
    hull = Polygon([(0.42, 1.0), (0.42, 1.7), (1.0, 2.2), (5.0, 2.2),
                     (5.6, 1.85), (5.6, 1.0)], facecolor=PINK_500, edgecolor=PINK_600, linewidth=0.5)
    ax.add_patch(hull)
    # Hull top stripe (highlight)
    ax.add_patch(Polygon([(1.0, 2.2), (5.0, 2.2), (4.9, 2.05), (1.1, 2.05)],
                          facecolor=PINK_400, edgecolor="none"))
    # Driver hatch
    ax.add_patch(Rectangle((1.4, 2.0), 0.50, 0.18, facecolor=PINK_700, edgecolor="none"))
    # Engine grille (rear)
    for i in range(4):
        ax.add_patch(Rectangle((5.05 + i*0.13, 1.35), 0.10, 0.30,
                                facecolor=PINK_700, edgecolor="none"))
    # Turret
    turret = Polygon([(1.7, 2.2), (4.3, 2.2), (4.6, 2.85), (1.9, 2.85)],
                     facecolor=PINK_500, edgecolor=PINK_600, linewidth=0.5)
    ax.add_patch(turret)
    ax.add_patch(Polygon([(1.9, 2.85), (4.6, 2.85), (4.5, 2.78), (2.0, 2.78)],
                          facecolor=PINK_300, edgecolor="none"))
    # Commander cupola
    ax.add_patch(Circle((3.5, 2.95), 0.20, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Rectangle((3.85, 2.85), 0.45, 0.10, facecolor=PINK_700, edgecolor="none"))
    # Mantlet
    ax.add_patch(Rectangle((4.4, 2.4), 0.35, 0.30, facecolor=PINK_700, edgecolor="none"))
    # Gun barrel (slight elevation)
    angle_rad = np.radians(6)
    barrel_x_start, barrel_y_start = 4.65, 2.55
    barrel_length = 3.5
    bx_end = barrel_x_start + barrel_length * np.cos(angle_rad)
    by_end = barrel_y_start + barrel_length * np.sin(angle_rad)
    width = 0.16
    perp_x = -np.sin(angle_rad) * width / 2
    perp_y = np.cos(angle_rad) * width / 2
    ax.add_patch(Polygon([
        (barrel_x_start - perp_x, barrel_y_start - perp_y),
        (bx_end - perp_x, by_end - perp_y),
        (bx_end + perp_x, by_end + perp_y),
        (barrel_x_start + perp_x, barrel_y_start + perp_y),
    ], facecolor=PINK_400, edgecolor=PINK_600, linewidth=0.5))
    # Bore evacuator (bulge midway on barrel)
    mid_x = barrel_x_start + 1.8 * np.cos(angle_rad)
    mid_y = barrel_y_start + 1.8 * np.sin(angle_rad)
    ax.add_patch(Circle((mid_x, mid_y), 0.18, facecolor=PINK_600, edgecolor="none"))
    # Muzzle brake at end
    mb_x = bx_end - 0.40 * np.cos(angle_rad)
    mb_y = by_end - 0.40 * np.sin(angle_rad)
    mb_perp_y = np.cos(angle_rad) * (width / 2 + 0.05)
    mb_perp_x = -np.sin(angle_rad) * (width / 2 + 0.05)
    ax.add_patch(Polygon([
        (mb_x + mb_perp_x, mb_y + mb_perp_y),
        (bx_end + mb_perp_x, by_end + mb_perp_y),
        (bx_end - mb_perp_x, by_end - mb_perp_y),
        (mb_x - mb_perp_x, mb_y - mb_perp_y),
    ], facecolor=PINK_600, edgecolor=PINK_700, linewidth=0.5))


def _draw_himars(ax) -> None:
    """Schematic side profile of M142 HIMARS."""
    # Wheels (3 visible from side: front + tandem rear)
    for x in [0.95, 4.0, 4.95]:
        ax.add_patch(Circle((x, 0.70), 0.32, facecolor=PINK_800, edgecolor="none"))
        ax.add_patch(Circle((x, 0.70), 0.22, facecolor=PINK_400, edgecolor="none"))
        ax.add_patch(Circle((x, 0.70), 0.08, facecolor=PINK_800, edgecolor="none"))
    # Chassis frame
    ax.add_patch(Rectangle((0.5, 0.95), 5.0, 0.20, facecolor=PINK_700, edgecolor="none"))
    # Cab (FMTV style - sloped front, boxy)
    cab = Polygon([(0.4, 1.15), (0.4, 1.55), (0.7, 1.95), (2.05, 1.95),
                    (2.05, 1.15)], facecolor=PINK_500, edgecolor=PINK_600, linewidth=0.5)
    ax.add_patch(cab)
    # Windshield
    windshield = Polygon([(0.55, 1.55), (0.78, 1.85), (1.95, 1.85), (1.95, 1.55)],
                          facecolor=PINK_100, edgecolor=PINK_600, linewidth=0.4)
    ax.add_patch(windshield)
    # Windshield divider
    ax.plot([1.32, 1.32], [1.55, 1.85], color=PINK_600, linewidth=0.5)
    # Door
    ax.add_patch(Rectangle((1.45, 1.20), 0.50, 0.32, facecolor="none",
                            edgecolor=PINK_700, linewidth=0.5))
    ax.add_patch(Circle((1.85, 1.36), 0.04, facecolor=PINK_700, edgecolor="none"))
    # Bed structure
    ax.add_patch(Rectangle((2.10, 1.20), 3.50, 0.30, facecolor=PINK_700, edgecolor="none"))
    # Launcher base / mount
    ax.add_patch(Rectangle((2.35, 1.50), 1.0, 0.30, facecolor=PINK_500, edgecolor="none"))
    # Pod (elevated firing position, ~14 deg)
    pod_angle = np.radians(14)
    px0, py0 = 2.45, 1.75
    pod_length = 3.5
    pod_height = 0.55
    px1 = px0 + pod_length * np.cos(pod_angle)
    py1 = py0 + pod_length * np.sin(pod_angle)
    perp_x = -np.sin(pod_angle) * pod_height
    perp_y = np.cos(pod_angle) * pod_height
    pod = Polygon([
        (px0, py0),
        (px1, py1),
        (px1 + perp_x, py1 + perp_y),
        (px0 + perp_x, py0 + perp_y),
    ], facecolor=PINK_500, edgecolor=PINK_600, linewidth=0.5)
    ax.add_patch(pod)
    # Pod top highlight
    top_perp_y = np.cos(pod_angle) * 0.10
    top_perp_x = -np.sin(pod_angle) * 0.10
    pod_top = Polygon([
        (px0 + perp_x - top_perp_x, py0 + perp_y - top_perp_y),
        (px1 + perp_x - top_perp_x, py1 + perp_y - top_perp_y),
        (px1 + perp_x, py1 + perp_y),
        (px0 + perp_x, py0 + perp_y),
    ], facecolor=PINK_400, edgecolor="none")
    ax.add_patch(pod_top)
    # Tube openings at front of pod (6 in 2x3 grid visible from side as 3 stacked)
    for i, frac in enumerate([0.85, 0.92, 0.99]):
        # Position along the pod axis
        cx = px0 + pod_length * 0.97 * np.cos(pod_angle) - 0.04 * (i)
        cy = py0 + pod_length * 0.97 * np.sin(pod_angle) + (frac - 0.85) * 0.5
        ax.add_patch(Circle((px1 - 0.08, py1 + perp_y * (0.15 + i * 0.30)), 0.08,
                             facecolor=PINK_800, edgecolor="none"))
    # Mount base struts
    ax.plot([2.55, 2.85], [1.50, 1.75], color=PINK_700, linewidth=2)
    ax.plot([3.30, 3.05], [1.50, 1.75], color=PINK_700, linewidth=2)


def _draw_msta(ax) -> None:
    """Schematic side profile of 2S33 Msta-SM2."""
    # Track assembly (longer, lower than M109)
    ax.add_patch(Rectangle((0.3, 0.45), 5.6, 0.55, facecolor=PINK_700, edgecolor="none"))
    # Road wheels (6 on Russian convention)
    for x in [0.85, 1.85, 2.65, 3.35, 4.15, 5.15]:
        ax.add_patch(Circle((x, 0.65), 0.25, facecolor=PINK_800, edgecolor="none"))
        ax.add_patch(Circle((x, 0.65), 0.16, facecolor=PINK_400, edgecolor="none"))
    # Drive sprocket front (Russian convention - drive at front)
    ax.add_patch(Circle((0.42, 0.90), 0.20, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Circle((0.42, 0.90), 0.12, facecolor=PINK_500, edgecolor="none"))
    # Idler rear
    ax.add_patch(Circle((5.75, 0.85), 0.18, facecolor=PINK_700, edgecolor="none"))
    ax.add_patch(Circle((5.75, 0.85), 0.10, facecolor=PINK_500, edgecolor="none"))
    # Hull (more rounded Russian style)
    hull = Polygon([(0.42, 1.0), (0.42, 1.55), (0.85, 1.95), (5.0, 1.95),
                     (5.85, 1.6), (5.85, 1.0)], facecolor=PINK_500, edgecolor=PINK_600, linewidth=0.5)
    ax.add_patch(hull)
    ax.add_patch(Polygon([(0.85, 1.95), (5.0, 1.95), (4.9, 1.82), (0.95, 1.82)],
                          facecolor=PINK_400, edgecolor="none"))
    # Driver hatch (front-left of hull)
    ax.add_patch(Rectangle((1.05, 1.78), 0.45, 0.18, facecolor=PINK_700, edgecolor="none"))
    # Turret (more rounded than M109)
    turret_pts = []
    cx, cy = 3.0, 2.4
    rx, ry = 1.8, 0.65
    for theta in np.linspace(0, np.pi, 30):
        turret_pts.append((cx + rx * np.cos(theta), cy + ry * np.sin(theta)))
    turret_pts.extend([(cx + rx, cy), (cx + rx, 1.95), (cx - rx, 1.95), (cx - rx, cy)])
    ax.add_patch(Polygon(turret_pts, facecolor=PINK_500, edgecolor=PINK_600, linewidth=0.5))
    # Turret top highlight
    top_pts = []
    for theta in np.linspace(np.pi * 0.15, np.pi * 0.85, 15):
        top_pts.append((cx + (rx - 0.08) * np.cos(theta), cy + (ry - 0.05) * np.sin(theta)))
    top_pts.extend([(cx + (rx - 0.08) * np.cos(np.pi * 0.85), cy),
                    (cx + (rx - 0.08) * np.cos(np.pi * 0.15), cy)])
    ax.add_patch(Polygon(top_pts, facecolor=PINK_300, edgecolor="none", alpha=0.7))
    # Commander hatch
    ax.add_patch(Circle((cx + 0.2, cy + 0.3), 0.16, facecolor=PINK_700, edgecolor="none"))
    # AA machine gun mount (12.7mm NSV)
    ax.add_patch(Rectangle((cx + 0.4, cy + 0.45), 0.25, 0.06, facecolor=PINK_800, edgecolor="none"))
    # Smoke launchers on turret side
    for i in range(3):
        ax.add_patch(Rectangle((cx - 1.2 + i * 0.13, cy + 0.05), 0.08, 0.10,
                                facecolor=PINK_700, edgecolor="none"))
    # Mantlet
    ax.add_patch(Rectangle((cx + 1.60, cy - 0.20), 0.25, 0.40, facecolor=PINK_700, edgecolor="none"))
    # 152mm gun barrel (longer L/60 on M2 variant)
    angle_rad = np.radians(7)
    barrel_x_start, barrel_y_start = cx + 1.85, cy
    barrel_length = 3.2
    bx_end = barrel_x_start + barrel_length * np.cos(angle_rad)
    by_end = barrel_y_start + barrel_length * np.sin(angle_rad)
    width = 0.18
    perp_x = -np.sin(angle_rad) * width / 2
    perp_y = np.cos(angle_rad) * width / 2
    ax.add_patch(Polygon([
        (barrel_x_start - perp_x, barrel_y_start - perp_y),
        (bx_end - perp_x, by_end - perp_y),
        (bx_end + perp_x, by_end + perp_y),
        (barrel_x_start + perp_x, barrel_y_start + perp_y),
    ], facecolor=PINK_400, edgecolor=PINK_600, linewidth=0.5))
    # Bore evacuator (further forward than M109)
    mid_x = barrel_x_start + 1.9 * np.cos(angle_rad)
    mid_y = barrel_y_start + 1.9 * np.sin(angle_rad)
    ax.add_patch(Circle((mid_x, mid_y), 0.18, facecolor=PINK_600, edgecolor="none"))
    # Muzzle brake (double-baffle Russian style)
    mb_x = bx_end - 0.45 * np.cos(angle_rad)
    mb_y = by_end - 0.45 * np.sin(angle_rad)
    mb_perp_y = np.cos(angle_rad) * (width / 2 + 0.05)
    mb_perp_x = -np.sin(angle_rad) * (width / 2 + 0.05)
    ax.add_patch(Polygon([
        (mb_x + mb_perp_x, mb_y + mb_perp_y),
        (bx_end + mb_perp_x, by_end + mb_perp_y),
        (bx_end - mb_perp_x, by_end - mb_perp_y),
        (mb_x - mb_perp_x, mb_y - mb_perp_y),
    ], facecolor=PINK_600, edgecolor=PINK_700, linewidth=0.5))


WEAPON_DRAWERS = {
    "m777":   _draw_m777,
    "m109":   _draw_m109a7,
    "himars": _draw_himars,
    "msta":   _draw_msta,
}


def render_weapon_schematic(platform_key: str, figsize: tuple[float, float] = (8, 4),
                             dpi: int = 110) -> plt.Figure:
    """Render a clean schematic side profile of the named weapon."""
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(NEUTRAL_BG)
    ax.set_facecolor(NEUTRAL_BG)
    # Ground line
    ax.axhline(0.45, color=NEUTRAL_FAINT, linewidth=0.6, zorder=0)
    # Ground texture (sparse dots)
    np.random.seed(42)
    n_dots = 60
    dot_x = np.random.uniform(0, 8, n_dots)
    dot_y = np.random.uniform(0.05, 0.40, n_dots)
    ax.scatter(dot_x, dot_y, s=1.5, color=NEUTRAL_FAINT, alpha=0.5, zorder=0)
    # Draw the platform
    drawer = WEAPON_DRAWERS.get(platform_key)
    if drawer:
        drawer(ax)
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 4)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    plt.tight_layout()
    return fig


# =============================================================================
# Engagement timeline visualization
# =============================================================================

def render_engagement_timeline(platform: Platform, params: EngagementParams,
                                result: EngagementResult,
                                figsize: tuple[float, float] = (10, 4.5),
                                dpi: int = 110) -> plt.Figure:
    """
    Stacked timeline showing the full engagement cycle decomposed by phase,
    with key thresholds (counter-battery window, target decorrelation time)
    marked. This is the most operationally useful visualization for a field
    artillery officer.
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(NEUTRAL_BG)
    ax.set_facecolor(NEUTRAL_BG)

    # Decompose total engagement into phases
    phases = []
    # Sensing (assumed brief part of tau_t)
    sensing = result.platform_tau_t * 60 * 0.3
    fcs = result.platform_tau_t * 60 * 0.5  # fire control compute, ballistic
    crew = result.platform_tau_t * 60 * 0.2 / params.s
    phases.append(("Sensing & detection",        sensing, PINK_200))
    phases.append(("Fire control compute",       fcs / params.s,   PINK_300))
    phases.append(("Crew drill & laying",        crew,    PINK_400))
    phases.append(("FSCM / clearance",           params.tau_p_min * 60, PINK_600))
    phases.append(("Time of flight (round)",     result.time_of_flight_s, ACCENT_AMBER))

    cum = 0
    for name, dur, color in phases:
        ax.barh(0, dur, left=cum, height=0.5, color=color,
                edgecolor=NEUTRAL_BG, linewidth=2, label=f"{name}: {dur:.0f}s")
        # Label inside if wide enough
        if dur > 8:
            ax.text(cum + dur / 2, 0, f"{dur:.0f}s", ha="center", va="center",
                    fontsize=8.5, color="white" if color in (PINK_600, PINK_700) else NEUTRAL_LINE,
                    weight=500)
        cum += dur

    # Target decorrelation marker
    td_seconds = params.td_min * 60
    ax.axvline(td_seconds, color=ACCENT_RED, linestyle="--", linewidth=1.2, alpha=0.7)
    ax.text(td_seconds, 0.42, f"  T_d = {params.td_min:.1f} min",
            color=ACCENT_RED, fontsize=9, va="bottom")

    # Counter-battery window
    cb_seconds = params.counter_battery_window_s
    if cb_seconds < cum * 1.2:
        ax.axvline(cb_seconds, color=ACCENT_TEAL, linestyle=":", linewidth=1.2, alpha=0.7)
        ax.text(cb_seconds, -0.42, f"  CB radar response\n  ~{cb_seconds}s",
                color=ACCENT_TEAL, fontsize=9, va="top")

    # Total cycle annotation
    ax.annotate("", xy=(cum, 0.6), xytext=(0, 0.6),
                arrowprops=dict(arrowstyle="<->", color=NEUTRAL_DIM, lw=0.6))
    ax.text(cum / 2, 0.65, f"Total engagement window: {cum:.0f}s ({cum/60:.1f} min)",
            ha="center", va="bottom", fontsize=9.5, color=NEUTRAL_LINE, weight=500)

    ax.set_xlim(0, max(cum * 1.05, td_seconds * 1.1))
    ax.set_ylim(-0.7, 0.85)
    ax.set_yticks([])
    ax.set_xlabel("Seconds from fire mission receipt", fontsize=10, color=NEUTRAL_DIM)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, -0.15),
              ncol=3, fontsize=8.5, frameon=False)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(NEUTRAL_FAINT)
    ax.tick_params(colors=NEUTRAL_DIM, labelsize=9)
    ax.grid(False)
    plt.tight_layout()
    return fig


# =============================================================================
# Decay curve with operating point
# =============================================================================

def render_decay_curve(platform: Platform, params: EngagementParams,
                       result: EngagementResult,
                       figsize: tuple[float, float] = (9, 5),
                       dpi: int = 110) -> plt.Figure:
    """
    Perishability decay curve with the current operating point and the
    asymptotic-limit reference point.
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(NEUTRAL_BG)

    t_max = max(45.0, result.cycle_minutes * 1.4, params.td_min * 4)
    t, p = perishability_curve(result.effective_p0, params.td_min, t_max_min=t_max)

    ax.plot(t, p, color=NEUTRAL_LINE, linewidth=1.6, zorder=2,
            label=r"$P(\mathrm{kill}\,|\,t) = P_0^{\mathrm{eff}} \cdot e^{-t/T_d}$")

    # Current operating point
    ax.scatter([result.cycle_minutes], [result.E], s=160, color=PINK_500,
               edgecolors=NEUTRAL_BG, linewidths=2, zorder=5,
               label=f"Operating point · E = {result.E:.3f}")
    ax.vlines([result.cycle_minutes], 0, result.E, colors=PINK_500,
              linewidth=0.8, linestyles="--", alpha=0.6)

    # Asymptotic limit (s -> infinity)
    asymptotic_t = params.tau_p_min
    ax.scatter([asymptotic_t], [result.E_max], s=140, color=ACCENT_TEAL,
               marker="^", edgecolors=NEUTRAL_BG, linewidths=2, zorder=5,
               label=f"Asymptotic limit (s→∞) · E_max = {result.E_max:.3f}")
    ax.vlines([asymptotic_t], 0, result.E_max, colors=ACCENT_TEAL,
              linewidth=0.8, linestyles=":", alpha=0.6)

    # Annotation box
    annotation = (
        f"K = $\\tau_p$ / $T_d$ = {result.K:.2f}\n"
        f"E / P₀ = {result.E_over_P0 * 100:.1f}%\n"
        f"E_max / P₀ = {result.E_max_over_P0 * 100:.1f}%\n"
        f"Amdahl ceiling = {result.amdahl_ceiling:.2f}×\n"
        f"EW degradation = {(1-result.ew_degradation_factor)*100:.0f}%"
    )
    ax.text(0.985, 0.975, annotation, transform=ax.transAxes,
            ha="right", va="top", fontsize=10, family="monospace",
            color=NEUTRAL_LINE,
            bbox=dict(boxstyle="round,pad=0.65", facecolor=PINK_50,
                      edgecolor=PINK_400, linewidth=0.6))

    ax.set_xlabel("Cycle time (minutes)", fontsize=11, color=NEUTRAL_DIM)
    ax.set_ylabel("Engagement probability", fontsize=11, color=NEUTRAL_DIM)
    ax.set_title(f"Perishability decay · {platform.name} · {result.munition_name}",
                 fontsize=12, color=NEUTRAL_LINE, pad=12)
    ax.set_xlim(0, t_max)
    ax.set_ylim(0, max(result.effective_p0, params.p0) * 1.10)
    ax.legend(loc="upper right", bbox_to_anchor=(0.985, 0.62),
              fontsize=9.5, frameon=True, facecolor=NEUTRAL_BG,
              edgecolor=NEUTRAL_GRID)
    _setup_axes(ax, grid=True)
    plt.tight_layout()
    return fig


# =============================================================================
# Sensitivity analysis surfaces
# =============================================================================

def render_engagement_diorama(platform: Platform, params: EngagementParams,
                                result: EngagementResult,
                                figsize: tuple[float, float] = (12, 6.5),
                                dpi: int = 110) -> plt.Figure:
    """
    Tactical engagement diorama: the full kill chain in one canvas.
    Weapon at left, sensor (UAV) overhead, target at right, trajectory arc,
    range markings, and timing annotations. The "spectacular" view.
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(NEUTRAL_BG)
    ax.set_facecolor(NEUTRAL_BG)

    # Range scale: weapon at x=1, target at x=11, intermediate distances scale
    weapon_x = 1.0
    target_x = 11.0
    ground_y = 1.2
    sky_top = 6.5

    # Sky / atmosphere gradient (subtle)
    for i, alpha in enumerate(np.linspace(0.04, 0, 20)):
        ax.axhspan(ground_y + i * 0.25, ground_y + (i+1) * 0.25,
                   facecolor=PINK_200, alpha=alpha, zorder=0)

    # Ground line and texture
    ax.axhline(ground_y, color=NEUTRAL_LINE, linewidth=0.8, zorder=1)
    np.random.seed(7)
    n_dots = 200
    dot_x = np.random.uniform(0, 12, n_dots)
    dot_y = np.random.uniform(0.3, 1.15, n_dots)
    ax.scatter(dot_x, dot_y, s=2, color=NEUTRAL_FAINT, alpha=0.4, zorder=1)

    # Weapon (small schematic at left)
    is_rocket = platform.type in ("wheeled_mlrs", "tracked_mlrs")
    # Use a small simple representation appropriate to scale
    # Compact weapon emblem (we draw a stylized weapon icon)
    weapon_box = mpatches.FancyBboxPatch(
        (weapon_x - 0.6, ground_y), 1.2, 0.85,
        boxstyle="round,pad=0.04", facecolor=PINK_500,
        edgecolor=PINK_700, linewidth=1.0, zorder=3,
    )
    ax.add_patch(weapon_box)
    # Barrel pointing up-right
    angle_rad = np.radians(35 if not is_rocket else 50)
    bx0, by0 = weapon_x + 0.3, ground_y + 0.6
    bx1 = bx0 + 0.8 * np.cos(angle_rad)
    by1 = by0 + 0.8 * np.sin(angle_rad)
    ax.plot([bx0, bx1], [by0, by1], color=PINK_700, linewidth=4,
            solid_capstyle="round", zorder=4)
    ax.text(weapon_x, ground_y + 1.15, platform.designation, ha="center",
            fontsize=9, color=NEUTRAL_LINE, weight=500, zorder=5)

    # Drone / sensor overhead (between weapon and target)
    drone_x = (weapon_x + target_x) / 2 + 1.2
    drone_y = sky_top - 0.8
    # Drone body
    ax.add_patch(Polygon([
        (drone_x - 0.30, drone_y), (drone_x, drone_y + 0.18),
        (drone_x + 0.30, drone_y), (drone_x, drone_y - 0.10),
    ], facecolor=NEUTRAL_LINE, edgecolor="none", zorder=4))
    # Drone wings
    ax.plot([drone_x - 0.55, drone_x + 0.55], [drone_y, drone_y],
            color=NEUTRAL_LINE, linewidth=1.5, zorder=4)
    # Antenna
    ax.plot([drone_x, drone_x], [drone_y + 0.18, drone_y + 0.42],
            color=NEUTRAL_LINE, linewidth=0.7, zorder=4)
    ax.scatter([drone_x], [drone_y + 0.45], s=15, color=ACCENT_TEAL, zorder=5)

    # Sensor link drone -> target (dashed)
    ax.plot([drone_x, target_x], [drone_y - 0.05, ground_y + 0.5],
            color=ACCENT_TEAL, linewidth=0.8, linestyle=(0, (3, 3)),
            alpha=0.6, zorder=2)
    ax.text(drone_x + (target_x - drone_x) / 2, drone_y - (drone_y - ground_y) / 2 - 0.1,
            "ISR feed", fontsize=8, color=ACCENT_TEAL, alpha=0.85,
            rotation=-25, ha="center", style="italic", zorder=2)
    # Sensor link drone -> weapon (dashed, fainter)
    ax.plot([drone_x, weapon_x + 0.5], [drone_y - 0.05, ground_y + 0.6],
            color=ACCENT_TEAL, linewidth=0.6, linestyle=(0, (3, 3)),
            alpha=0.4, zorder=2)

    # Target (vehicle silhouette at right)
    tgt_x = target_x
    tgt_y = ground_y
    # Vehicle box
    ax.add_patch(Rectangle((tgt_x - 0.6, tgt_y), 1.2, 0.45,
                            facecolor=NEUTRAL_LINE, edgecolor="none", zorder=3))
    # Turret
    ax.add_patch(Rectangle((tgt_x - 0.35, tgt_y + 0.45), 0.7, 0.25,
                            facecolor=NEUTRAL_LINE, edgecolor="none", zorder=3))
    # Gun
    ax.plot([tgt_x + 0.35, tgt_x + 1.0], [tgt_y + 0.55, tgt_y + 0.55],
            color=NEUTRAL_LINE, linewidth=2, solid_capstyle="round", zorder=3)
    # Wheels/treads
    for x_off in [-0.45, -0.15, 0.15, 0.45]:
        ax.add_patch(Circle((tgt_x + x_off, tgt_y + 0.05), 0.08,
                             facecolor=NEUTRAL_LINE, edgecolor="none", zorder=3))

    # Target reticle (subtle pink ring around target)
    ax.add_patch(Circle((tgt_x, tgt_y + 0.5), 1.2, facecolor="none",
                         edgecolor=PINK_500, linewidth=1.2, alpha=0.55,
                         linestyle="--", zorder=2))
    ax.add_patch(Circle((tgt_x, tgt_y + 0.5), 1.6, facecolor="none",
                         edgecolor=PINK_500, linewidth=0.6, alpha=0.30,
                         linestyle=":", zorder=2))

    # Trajectory arc (parabolic from weapon to target)
    n_pts = 80
    t = np.linspace(0, 1, n_pts)
    arc_x = bx1 + (target_x - bx1) * t
    # Parabolic height
    arc_apex = 4.2 if not is_rocket else 5.5
    arc_y = ground_y + 0.4 + (arc_apex - ground_y - 0.4) * 4 * t * (1 - t)
    ax.plot(arc_x, arc_y, color=PINK_700, linewidth=1.8,
            linestyle="-", alpha=0.85, zorder=3)
    # Trajectory dotted shadow trail
    ax.plot(arc_x, arc_y, color=PINK_700, linewidth=4,
            linestyle="-", alpha=0.10, zorder=2)

    # Round at apex (highlight)
    apex_idx = n_pts // 2
    ax.scatter([arc_x[apex_idx]], [arc_y[apex_idx]], s=80, color=PINK_700,
               edgecolors=NEUTRAL_BG, linewidths=1.5, zorder=4)
    # Round trail (a few small marks)
    for ti in [0.2, 0.35, 0.5, 0.65, 0.8]:
        idx = int(ti * (n_pts - 1))
        ax.scatter([arc_x[idx]], [arc_y[idx]], s=14, color=PINK_700,
                   alpha=0.6 - 0.4 * abs(ti - 0.5), zorder=3)

    # Range scale annotation along ground
    range_actual = min(params.range_km, params.range_km)
    range_x_end = target_x
    ax.annotate("", xy=(range_x_end, 0.20), xytext=(weapon_x, 0.20),
                arrowprops=dict(arrowstyle="<->", color=NEUTRAL_DIM, lw=0.6),
                zorder=2)
    ax.text((weapon_x + target_x) / 2, 0.05,
            f"engagement range  ·  {range_actual:.1f} km",
            ha="center", fontsize=9, color=NEUTRAL_DIM, style="italic", zorder=2)

    # Timing annotations stacked above
    timing_y = sky_top + 0.05
    cycle_str = f"τ_t = {result.platform_tau_t:.1f} min"
    proc_str  = f"τ_p = {params.tau_p_min:.1f} min"
    tof_str   = f"TOF = {result.time_of_flight_s:.0f} s"
    td_str    = f"T_d = {params.td_min:.1f} min"

    badges = [
        (cycle_str, PINK_300),
        (proc_str,  PINK_500),
        (tof_str,   ACCENT_AMBER),
        (td_str,    ACCENT_RED),
    ]
    badge_x = 0.6
    for label, color in badges:
        ax.text(badge_x, timing_y, label, fontsize=9, color="white",
                weight=500, ha="left", va="center", family="monospace",
                bbox=dict(boxstyle="round,pad=0.4", facecolor=color,
                          edgecolor="none"), zorder=6)
        badge_x += len(label) * 0.085 + 0.45

    # Outcome panel at right
    K_color = ACCENT_RED if result.K > 1 else (ACCENT_AMBER if result.K > 0.3 else ACCENT_TEAL)
    outcome_text = (
        f"K = {result.K:.2f}\n"
        f"E / P₀ = {result.E_over_P0 * 100:.1f}%\n"
        f"P(kill) = {result.salvo_cumulative_p_kill * 100:.0f}%"
    )
    ax.text(target_x + 1.4, sky_top - 1.5, outcome_text,
            fontsize=11, color=NEUTRAL_LINE, family="monospace",
            ha="left", va="top",
            bbox=dict(boxstyle="round,pad=0.8", facecolor="white",
                      edgecolor=K_color, linewidth=1.5), zorder=6)

    # Frame
    ax.set_xlim(-0.5, 14)
    ax.set_ylim(0, 7.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    plt.tight_layout()
    return fig


def render_sensitivity_heatmap(p0: float = 0.7, tau_t_min: float = 1.5,
                                figsize: tuple[float, float] = (9, 6.5),
                                dpi: int = 110) -> plt.Figure:
    """
    2D heatmap of E/P_0 over (tau_p, T_d) parameter space, with the K=1
    regime-transition isocline overlaid.
    """
    tau_p_range = np.linspace(0.5, 30, 80)
    td_range = np.linspace(2, 30, 80)
    TP, TD = np.meshgrid(tau_p_range, td_range)
    E = np.exp(-(tau_t_min + TP) / TD)

    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(NEUTRAL_BG)

    # Custom colormap from pink
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("rose",
        [PINK_700, PINK_500, PINK_300, PINK_100, NEUTRAL_BG])

    im = ax.contourf(TP, TD, E, levels=20, cmap=cmap)
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label(r"E / P$_0$ (recoverable fraction)", fontsize=10, color=NEUTRAL_DIM)
    cbar.ax.tick_params(colors=NEUTRAL_DIM)

    # K = 1 isocline (tau_p = T_d)
    ax.plot(tau_p_range, tau_p_range, color=NEUTRAL_LINE, linewidth=1.5,
            linestyle="--", label="K = 1  (regime transition)")
    # K = 0.1 (technically bound)
    ax.plot(tau_p_range, tau_p_range * 10, color=ACCENT_TEAL, linewidth=1,
            linestyle=":", label="K = 0.1  (technically bound)")
    # K = 5 (deep in procedurally bound)
    ax.plot(tau_p_range, tau_p_range / 5, color=ACCENT_RED, linewidth=1,
            linestyle=":", label="K = 5  (procedurally bound)")

    # Annotate empirical anchors
    anchors = [
        (2, 7, "Russian RFC integrated\n(K ≈ 0.3)", PINK_700),
        (27, 7, "Russian non-integrated\n(K ≈ 3.9)", PINK_700),
        (25, 7, "FSCM-bound\n(K ≈ 3.6)", ACCENT_RED),
    ]
    for x, y, label, color in anchors:
        ax.scatter([x], [y], s=80, color=color, edgecolors=NEUTRAL_BG,
                   linewidths=1.5, zorder=5)
        ax.annotate(label, xy=(x, y), xytext=(x + 1, y + 1.5),
                    fontsize=8, color=color,
                    arrowprops=dict(arrowstyle="-", color=color, lw=0.6))

    ax.set_xlabel(r"Procedural latency  $\tau_p$  (minutes)", fontsize=11, color=NEUTRAL_DIM)
    ax.set_ylabel(r"Decorrelation time  $T_d$  (minutes)", fontsize=11, color=NEUTRAL_DIM)
    ax.set_title("Sensitivity surface · E/P₀ over (τ_p, T_d) with K isoclines",
                 fontsize=12, color=NEUTRAL_LINE, pad=12)
    ax.set_xlim(tau_p_range[0], tau_p_range[-1])
    ax.set_ylim(td_range[0], td_range[-1])
    ax.legend(loc="lower right", fontsize=9, frameon=True,
              facecolor=NEUTRAL_BG, edgecolor=NEUTRAL_GRID)
    _setup_axes(ax, grid=False)
    plt.tight_layout()
    return fig
