"""
simulation.py
=============

Core engagement-effectiveness simulation engine that integrates the
coordination tax framework with platform-specific weapon characteristics.

The framework parameters drive weapon behavior in concrete ways:

    tau_t (technical latency) ──> Each platform has a baseline tau_t
                                  (digital fire control speed). User can
                                  override or use the platform default.
                                  Faster digital FCS (HIMARS) gives lower
                                  baseline; less integrated systems (Msta)
                                  have higher baseline.

    tau_p (procedural latency) ──> FSCM clearance overhead, independent
                                   of weapon. Same across platforms.

    T_d  (decorrelation time)  ──> Property of the target. The simulation
                                   models how long the target remains at
                                   its detected position before moving.

    s    (technical speedup)   ──> Multiplier on tau_t. s=infinity is
                                   the asymptotic technical limit.

    P_0  (baseline kill prob)  ──> Single-shot kill probability against
                                   a stationary target with the chosen
                                   munition's CEP at the engagement range.

The engagement effectiveness E is computed per the composed equation,
then platform-specific factors multiply or modify the result:

    Time of flight: shell time-in-air adds to total cycle and is
                    accounted for in the perishability decay.
    Salvo: MLRS systems fire multiple rockets that overwhelm the
                   target window even at lower per-round CEP.
    Counter-battery exposure: cycle time longer than the displacement
                    window means counter-battery vulnerability.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from weapons import Platform, time_of_flight_seconds


# =============================================================================
# Core math (preserved from the original framework)
# =============================================================================

def engagement_effectiveness(p0: float, tau_t: float, tau_p: float,
                             td: float, s: float = 1.0) -> float:
    """E(s) = P_0 * exp[ -(tau_t / s + tau_p) / T_d ]"""
    cycle = tau_t / s + tau_p
    return p0 * np.exp(-cycle / td)


def coordination_tax_coefficient(tau_p: float, td: float) -> float:
    """K = tau_p / T_d, procedural delay in target lifetimes."""
    return tau_p / td


def asymptotic_recovery(tau_p: float, td: float) -> float:
    """E_max / P_0 = exp(-K) at the asymptotic technical limit."""
    return np.exp(-coordination_tax_coefficient(tau_p, td))


def amdahl_ceiling(tau_t: float, tau_p: float) -> float:
    """S_max = (tau_t + tau_p) / tau_p, max speedup from technical investment."""
    if tau_p <= 0:
        return float("inf")
    return (tau_t + tau_p) / tau_p


# =============================================================================
# Platform-aware extensions
# =============================================================================

@dataclass
class EngagementParams:
    """Full parameter set for an engagement scenario."""
    # Framework parameters
    p0: float = 0.7
    tau_t_min: float = 3.0       # technical latency, minutes
    tau_p_min: float = 1.0       # procedural latency, minutes
    td_min: float = 7.0          # target decorrelation time, minutes
    s: float = 1.0               # technical speedup factor

    # Engagement geometry
    range_km: float = 20.0       # engagement range
    munition_index: int = 0      # which munition is selected from platform list

    # Operational context flags
    counter_battery_window_s: int = 90  # seconds before counter-fire arrives
    ew_environment: Literal["benign", "moderate", "saturation"] = "benign"
    reconnaissance_fire_integrated: bool = False  # if True, uses platform tau_t baseline

    def cycle_time_minutes(self) -> float:
        """Total engagement cycle = technical/s + procedural."""
        return self.tau_t_min / self.s + self.tau_p_min

    def cycle_time_seconds(self) -> float:
        return self.cycle_time_minutes() * 60.0


@dataclass
class EngagementResult:
    """Output of a platform-aware engagement calculation."""
    # Framework outputs
    cycle_minutes: float
    cycle_seconds: float
    K: float                        # coordination tax coefficient
    E: float                        # engagement effectiveness
    E_over_P0: float                # E / P_0
    E_max: float                    # at s -> infinity
    E_max_over_P0: float
    amdahl_ceiling: float

    # Platform-aware outputs
    platform_tau_t: float           # this platform's baseline tau_t
    munition_name: str
    munition_cep_m: float | None
    time_of_flight_s: float
    total_engagement_window_s: float  # cycle + TOF
    counter_battery_exposure_s: float  # how long platform is in CB radar coverage
    counter_battery_at_risk: bool
    ew_degradation_factor: float    # 1.0 = no degradation, < 1 = degraded P_0
    effective_p0: float             # P_0 after EW adjustments
    salvo_rounds: int
    salvo_cumulative_p_kill: float  # 1 - (1 - E)^n, with diminishing returns


def compute_engagement(platform: Platform, params: EngagementParams) -> EngagementResult:
    """
    Compute the full engagement outcome for the given platform and parameters.

    Integrates the coordination tax framework (cycle time -> effectiveness via
    target perishability) with platform-specific behavior (time of flight,
    salvo rounds, counter-battery exposure, EW environment).
    """
    # If the user toggles "reconnaissance-fire integrated", use the platform's
    # baseline tau_t instead of the user-set value. This makes the platform's
    # technical capability concrete in the simulation.
    if params.reconnaissance_fire_integrated:
        tau_t = platform.tau_t_baseline_min
    else:
        tau_t = params.tau_t_min

    # Pick the munition
    munition = platform.munitions[min(params.munition_index, len(platform.munitions) - 1)]

    # Cap engagement range to munition max range
    effective_range = min(params.range_km, munition.max_range_km)

    # Compute time of flight for this munition / range
    is_rocket = platform.type in ("wheeled_mlrs", "tracked_mlrs")
    tof_s = time_of_flight_seconds(
        effective_range,
        muzzle_velocity_ms=platform.muzzle_velocity_ms or 827,
        shell_type="rocket" if is_rocket else "standard",
    )

    # EW environment effects on P_0 — particularly relevant for GPS-guided
    # munitions like Excalibur, which dropped from 70% to 6% effectiveness in
    # Ukraine within 6 weeks of arrival.
    ew_factor = 1.0
    if munition.type in ("GPS-guided", "GPS-corrected", "ballistic-missile"):
        ew_map = {"benign": 1.0, "moderate": 0.5, "saturation": 0.1}
        ew_factor = ew_map.get(params.ew_environment, 1.0)
    elif munition.type == "laser-SAL":
        # Laser-guided munitions less affected by RF jamming, but smoke/IR
        ew_map = {"benign": 1.0, "moderate": 0.85, "saturation": 0.6}
        ew_factor = ew_map.get(params.ew_environment, 1.0)
    elif munition.type in ("GMLRS", "GMLRS-ER"):
        ew_map = {"benign": 1.0, "moderate": 0.65, "saturation": 0.25}
        ew_factor = ew_map.get(params.ew_environment, 1.0)

    effective_p0 = params.p0 * ew_factor

    # Core framework calculation
    cycle_min = tau_t / params.s + params.tau_p_min
    cycle_s = cycle_min * 60.0
    K = coordination_tax_coefficient(params.tau_p_min, params.td_min)
    E = engagement_effectiveness(effective_p0, tau_t, params.tau_p_min, params.td_min, params.s)
    E_max = effective_p0 * asymptotic_recovery(params.tau_p_min, params.td_min)
    amdahl = amdahl_ceiling(tau_t, params.tau_p_min)

    # Total engagement window: cycle time + time of flight (target must remain
    # at detected position for all of this)
    total_window_s = cycle_s + tof_s

    # Counter-battery exposure: from first round impact, the firing platform
    # is detectable. CB radar response window is ~90 seconds. Platform's
    # displacement_time_s tells us how long it takes to start moving.
    cb_exposure = platform.displacement_time_s
    cb_at_risk = cb_exposure > params.counter_battery_window_s

    # Salvo: MLRS fires multiple rockets which can overcome individual CEP
    # via cumulative probability of kill. Tube artillery typical engagement
    # uses rounds_per_engagement.
    salvo_n = (platform.rounds_per_engagement
               if platform.type not in ("wheeled_mlrs", "tracked_mlrs")
               else min(platform.rounds_onboard, 6))

    # Cumulative P(kill) accounting for diminishing returns per round
    # (each subsequent round still faces the same target perishability)
    if E < 1.0 and salvo_n > 0:
        salvo_cum = 1.0 - (1.0 - E) ** salvo_n
    else:
        salvo_cum = E

    return EngagementResult(
        cycle_minutes=cycle_min,
        cycle_seconds=cycle_s,
        K=K,
        E=E,
        E_over_P0=E / effective_p0 if effective_p0 > 0 else 0,
        E_max=E_max,
        E_max_over_P0=E_max / effective_p0 if effective_p0 > 0 else 0,
        amdahl_ceiling=amdahl,
        platform_tau_t=tau_t,
        munition_name=munition.full_name,
        munition_cep_m=munition.cep_m,
        time_of_flight_s=tof_s,
        total_engagement_window_s=total_window_s,
        counter_battery_exposure_s=cb_exposure,
        counter_battery_at_risk=cb_at_risk,
        ew_degradation_factor=ew_factor,
        effective_p0=effective_p0,
        salvo_rounds=salvo_n,
        salvo_cumulative_p_kill=salvo_cum,
    )


def perishability_curve(p0: float, td: float, t_max_min: float = 45.0,
                       steps: int = 200) -> tuple[np.ndarray, np.ndarray]:
    """Return (t_minutes, P_array) for plotting P(kill | t)."""
    t = np.linspace(0, t_max_min, steps)
    return t, p0 * np.exp(-t / td)


# =============================================================================
# Empirical scenario presets (RUSI/CEPA/operational anchors)
# =============================================================================

PRESETS: dict[str, dict] = {
    "rusi_integrated": {
        "label": "RUSI · Russian RFC integrated (3-min cycle)",
        "description": "Reconnaissance-fire complex with Orlan-30 + Krasnopol. "
                       "RUSI Cranny-Evans 2023: 3-minute cycle when integrated. "
                       "Effectively the physical floor.",
        "tau_t_min": 1.0, "tau_p_min": 2.0, "td_min": 7.0, "p0": 0.7,
        "ew_environment": "benign",
    },
    "rusi_not_integrated": {
        "label": "RUSI · Russian non-integrated (30-min cycle)",
        "description": "Same systems, but without RFC integration. RUSI: "
                       "targeting cycle stretches to 30 minutes when "
                       "sensor-shooter loop is not closed.",
        "tau_t_min": 3.0, "tau_p_min": 27.0, "td_min": 7.0, "p0": 0.7,
        "ew_environment": "benign",
    },
    "us_fscm_baseline": {
        "label": "US FSCM-bound · paper baseline",
        "description": "Contemporary FSCM clearance overhead per Field Artillery "
                       "Association documentation: ~25 minutes against shoot-and-scoot "
                       "targets with T_d ~ 7 minutes.",
        "tau_t_min": 3.0, "tau_p_min": 25.0, "td_min": 7.0, "p0": 0.7,
        "ew_environment": "benign",
    },
    "ukraine_himars_2022": {
        "label": "Ukraine 2022 · HIMARS pre-EW saturation",
        "description": "Initial HIMARS deployment in Ukraine, summer 2022. "
                       "Excalibur 70% effective. Russian counter-fire cycle "
                       "still developing.",
        "tau_t_min": 1.5, "tau_p_min": 3.0, "td_min": 10.0, "p0": 0.7,
        "ew_environment": "benign",
    },
    "ukraine_himars_2024": {
        "label": "Ukraine 2024 · HIMARS post-EW adaptation",
        "description": "Russian EW saturation degrades GPS-guided munitions. "
                       "Excalibur effectiveness collapsed to 6% within 6 weeks "
                       "of fielding. GMLRS effectiveness reduced.",
        "tau_t_min": 1.5, "tau_p_min": 3.0, "td_min": 10.0, "p0": 0.7,
        "ew_environment": "saturation",
    },
    "static_target": {
        "label": "Static target · K → 0 (no perishability)",
        "description": "Hardened structure, fixed bridge, ammunition depot. "
                       "T_d → infinity, K → 0. Coordination tax does not bite. "
                       "Negative case demonstrating framework boundary.",
        "tau_t_min": 3.0, "tau_p_min": 25.0, "td_min": 60.0, "p0": 0.85,
        "ew_environment": "benign",
    },
    "shoot_scoot": {
        "label": "Shoot-and-scoot tube artillery · T_d 5 min",
        "description": "Mobile self-propelled gun displaces within 60 seconds "
                       "of fire mission. Aggressive perishability typical of "
                       "Russian counter-battery posture.",
        "tau_t_min": 2.0, "tau_p_min": 15.0, "td_min": 5.0, "p0": 0.7,
        "ew_environment": "moderate",
    },
}
