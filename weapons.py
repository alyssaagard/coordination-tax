"""
weapons.py
==========

Detailed weapon-platform specifications with structured academic citations.

Citation hierarchy (preferred):
  1. Manufacturer documentation (BAE, Lockheed Martin, Uraltransmash)
  2. RUSI / CEPA peer-reviewed research
  3. US Army / DoD contracting and program documentation
  4. Open-source technical (Army Recognition, Army-Technology, Calibre Defence)
  5. Wikipedia, GlobalSecurity.org used for cross-reference only

All numerical specifications are open-source unclassified figures.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


PlatformType = Literal["towed_tube", "tracked_sp_tube", "wheeled_mlrs", "tracked_mlrs", "wheeled_sp_tube"]
Origin = Literal["United States", "Russia", "Germany", "France", "United Kingdom", "South Korea"]


@dataclass
class Source:
    """A bibliographic source with full attribution."""
    publisher: str
    title: str
    author: str = ""
    year: str = ""
    url: str = ""
    note: str = ""

    def short(self) -> str:
        if self.author:
            return f"{self.author}, {self.publisher} ({self.year})"
        return f"{self.publisher} ({self.year})"

    def full(self) -> str:
        parts = []
        if self.author:
            parts.append(self.author + ".")
        parts.append(f'"{self.title}."')
        parts.append(f"{self.publisher},")
        if self.year:
            parts.append(f"{self.year}.")
        if self.url:
            parts.append(f"<{self.url}>")
        return " ".join(parts)


@dataclass
class Munition:
    name: str
    full_name: str
    type: str
    max_range_km: float
    cep_m: float | None
    warhead_kg: float
    notes: str = ""
    sources: list[Source] = field(default_factory=list)


@dataclass
class Platform:
    name: str
    designation: str
    type: PlatformType
    manufacturer: str
    origin: Origin
    year_adopted: int
    in_service_count: str
    caliber_mm: float
    barrel_length_calibers: int
    muzzle_velocity_ms: int
    elevation_range_deg: tuple[int, int]
    munitions: list[Munition]
    crew: int
    rounds_onboard: int
    rate_of_fire_sustained_rpm: float
    rate_of_fire_burst_rpm: float
    rounds_per_engagement: int
    combat_weight_kg: int
    max_road_speed_kmh: int
    operational_range_km: int
    emplacement_time_s: int
    displacement_time_s: int
    tau_t_baseline_min: float
    fire_control_system: str
    digital_fire_control: bool
    typical_engagement_range_km: float
    time_of_flight_typical_s: float
    primary_precision_munition: str
    notes: str = ""
    operational_lessons_ukraine: str = ""
    sources: list[Source] = field(default_factory=list)


# ============================================================================
# Citation library
# ============================================================================

RUSI_CRANNY_EVANS_2023 = Source(
    publisher="Royal United Services Institute",
    title="Russia's Artillery War in Ukraine: Challenges and Innovations",
    author="Cranny-Evans, Sam",
    year="2023",
    url="https://www.rusi.org/explore-our-research/publications/commentary/russias-artillery-war-ukraine-challenges-and-innovations",
    note="Source for the 3-min vs 30-min Russian targeting cycle benchmark and "
         "the 75-sec time-of-flight figure for 155mm at 25km used to calibrate "
         "the simulation's ballistic model.",
)

RUSI_ZABRODSKYI_2022 = Source(
    publisher="Royal United Services Institute",
    title="Preliminary Lessons in Conventional Warfighting from Russia's "
          "Invasion of Ukraine: February-July 2022",
    author="Zabrodskyi, M., Watling, J., Danylyuk, O., and Reynolds, N.",
    year="2022",
    url="https://static.rusi.org/359-SR-Ukraine-Preliminary-Lessons-Feb-July-2022-web-final.pdf",
)

ARMY_REC_M777 = Source(
    publisher="Army Recognition",
    title="M777A2 LW155 Lightweight 155mm Howitzer Technical Data Sheet",
    year="2024",
    url="https://www.armyrecognition.com/military-products/army/artillery-vehicles-and-weapons/towed-howitzer-guns/m777a2-lw155",
)

ARMY_REC_M109A7 = Source(
    publisher="Army Recognition",
    title="M109A7 SPH Paladin 155mm Self-Propelled Howitzer",
    year="2025",
    url="https://www.armyrecognition.com/military-products/army/artillery-vehicles-and-weapons/self-propelled-howitzers/m109a7-155mm-self-propelled-howitzer-technical-data-sheet-specifications-information-description-int",
)

ARMY_REC_HIMARS_2025 = Source(
    publisher="Army Recognition",
    title="U.S. Lockheed Martin HIMARS Fleet Hits 750 Units Operating in 10 "
          "Nations Worldwide",
    year="2025",
    url="https://www.armyrecognition.com/news/army-news/2025/u-s-lockheed-martin-himars-fleet-hits-750-units-operating-in-10-nations-worldwide",
    note="Cites PrSM Increment 1 Milestone C July 2025 and the 750-unit "
         "production milestone as of November 2025.",
)

CALIBRE_M109A7_2026 = Source(
    publisher="Calibre Defence",
    title="US Army orders 40 additional M109A7 Paladins",
    author="Cranny-Evans, Sam",
    year="2026",
    url="https://www.calibredefence.co.uk/us-army-orders-40-additional-m109a7-paladins/",
)

BAE_M109A7 = Source(
    publisher="BAE Systems",
    title="M109A7 Paladin Self-Propelled Howitzer",
    year="2025",
    url="https://www.baesystems.com/en-us/product/m109a7",
)

LM_HIMARS = Source(
    publisher="Lockheed Martin",
    title="High Mobility Artillery Rocket System (HIMARS) product page",
    year="2025",
    url="https://www.lockheedmartin.com/en-us/products/himars.html",
)

ARMY_TECH_M777 = Source(
    publisher="Army-Technology.com",
    title="M777 155mm Ultralightweight Field Howitzer",
    year="2024",
    url="https://www.army-technology.com/projects/ufh/",
)

ARMY_TECH_M109 = Source(
    publisher="Army-Technology.com",
    title="Paladin M109A7 155mm Artillery System",
    year="2024",
    url="https://www.army-technology.com/projects/paladin-m109a7-155mm-artillery-system/",
)

ARMY_TECH_MSTA = Source(
    publisher="Army-Technology.com",
    title="MSTA-S 2S19 152mm Self-Propelled Howitzer",
    year="2024",
    url="https://www.army-technology.com/projects/mstas/",
)

ARMY_REC_MSTA_2025 = Source(
    publisher="Army Recognition",
    title="Has the Russian 2S19 Msta-SM2 self-propelled howitzer proved its "
          "value in Ukraine?",
    author="Kazanin, M.",
    year="2025",
    url="https://www.armyrecognition.com/focus-analysis-conflicts/army/conflicts-in-the-world/russia-ukraine-war-2022/has-the-russian-2s19-msta-sm2-self-propelled-howitzer-proved-its-value-in-ukraine",
)

WIKI_M777 = Source(
    publisher="Wikipedia",
    title="M777 howitzer",
    year="2026",
    url="https://en.wikipedia.org/wiki/M777_howitzer",
    note="Cross-reference for inventory figures.",
)

WIKI_M109 = Source(
    publisher="Wikipedia",
    title="M109 howitzer",
    year="2026",
    url="https://en.wikipedia.org/wiki/M109_howitzer",
)

WIKI_HIMARS = Source(
    publisher="Wikipedia",
    title="M142 HIMARS",
    year="2026",
    url="https://en.wikipedia.org/wiki/M142_HIMARS",
)

WIKI_MSTA = Source(
    publisher="Wikipedia",
    title="2S19 Msta-S",
    year="2026",
    url="https://en.wikipedia.org/wiki/2S19_Msta-S",
)

WIKI_EXCALIBUR = Source(
    publisher="Wikipedia",
    title="M982 Excalibur",
    year="2026",
    url="https://en.wikipedia.org/wiki/M982_Excalibur",
    note="Source for the 70%-to-6% Excalibur effectiveness collapse against "
         "Russian EW jamming within six weeks of fielding in Ukraine.",
)

DEFENSE_POST_HIMARS = Source(
    publisher="The Defense Post",
    title="The Sniper of Artillery: Ultimate Guide to the M142 HIMARS",
    year="2025",
    url="https://thedefensepost.com/2025/07/15/m142-himars-guide/",
    note="Source for 90-second counter-battery radar response time and 5-10 "
         "minute reload window.",
)

GLOBAL_MIL_M777 = Source(
    publisher="Global Military",
    title="M777 Howitzer: Towed Artillery Specs and Operators",
    year="2026",
    url="https://www.globalmilitary.net/vehicles/m777/",
)

DSIAC_M777ER = Source(
    publisher="DSIAC (Defense Systems Information Analysis Center)",
    title="M777A2 Extended Range Howitzer Program Looking to Demonstrate "
          "70KM Range",
    year="2017",
    url="https://dsiac.dtic.mil/articles/m777a2-extend-range-howitzer-program-looking-to-demonstrate-70km-range/",
    note="Source for M777ER 55-caliber barrel program.",
)

DEFENSE_FEEDS_M109_2026 = Source(
    publisher="Defense Feeds",
    title="M109 Paladin: America's Powerful Self-Propelled Howitzer",
    year="2026",
    url="https://defensefeeds.com/military-tech/army/self-propelled-howitzers/m109-paladin/",
    note="Source for BAE M109-52 prototype announcement (2025) targeting "
         "60+ km range.",
)

ORYX_LOSSES = Source(
    publisher="Oryx",
    title="Documented combat losses · 2S19 and 2S19M2 in Ukraine",
    year="2025",
    url="https://www.oryxspioenkop.com",
    note="OSINT documentation of Russian artillery losses through August 2025: "
         "246 2S19 (194 destroyed) and 54 2S19M2 (33 destroyed).",
)

JPEO_M777 = Source(
    publisher="US Army JPEO Armaments and Ammunition · PM TAS",
    title="M777A2 Howitzer Program Office",
    year="2024",
    url="https://jpeoaa.army.mil/Project-Offices/PM-TAS/Products/M777A2/",
)


# ============================================================================
# Weapons roster
# ============================================================================

M777A2 = Platform(
    name="M777A2 Howitzer",
    designation="M777A2",
    type="towed_tube",
    manufacturer="BAE Systems Global Combat Systems",
    origin="United States",
    year_adopted=2005,
    in_service_count="~2,500 worldwide; US Army 391 + ANG 518 (2025)",
    caliber_mm=155,
    barrel_length_calibers=39,
    muzzle_velocity_ms=827,
    elevation_range_deg=(-5, 71),
    munitions=[
        Munition(name="M107", full_name="M107 HE", type="HE",
                 max_range_km=24.7, cep_m=267, warhead_kg=15.0,
                 notes="Standard high-explosive round, baseline range",
                 sources=[ARMY_REC_M777, ARMY_TECH_M777]),
        Munition(name="M549A1 RAP", full_name="M549A1 Rocket-Assisted Projectile",
                 type="HE-RAP", max_range_km=30.0, cep_m=320, warhead_kg=11.4,
                 notes="Extended-range rocket-assisted",
                 sources=[ARMY_REC_M777]),
        Munition(name="M982 Excalibur",
                 full_name="M982A1 Excalibur Ib GPS-guided",
                 type="GPS-guided", max_range_km=40.0, cep_m=2.0, warhead_kg=10.0,
                 notes="GPS+INS guided. Combat CEP <2m, ~1m in PD mode. "
                       "Effectiveness in Ukraine collapsed from 70% to 6% under "
                       "Russian EW within 6 weeks of fielding.",
                 sources=[WIKI_EXCALIBUR, ARMY_REC_M777]),
        Munition(name="BONUS", full_name="Bofors BONUS sensor-fuzed",
                 type="Sensor-fuzed", max_range_km=35.0, cep_m=10.0, warhead_kg=6.5,
                 notes="Two top-attack EFP submunitions, anti-armor",
                 sources=[ARMY_REC_M777]),
        Munition(name="M1156 PGK",
                 full_name="Precision Guidance Kit (course-correcting fuze)",
                 type="GPS-corrected", max_range_km=24.7, cep_m=30.0, warhead_kg=15.0,
                 notes="Bolt-on guidance fuze for standard HE rounds",
                 sources=[ARMY_REC_M777]),
    ],
    crew=8, rounds_onboard=0,
    rate_of_fire_sustained_rpm=2.0, rate_of_fire_burst_rpm=5.0,
    rounds_per_engagement=3,
    combat_weight_kg=4218, max_road_speed_kmh=88, operational_range_km=400,
    emplacement_time_s=180, displacement_time_s=120,
    tau_t_baseline_min=1.5,
    fire_control_system="GDLS Towed Artillery Digitization (TAD) / DFCS",
    digital_fire_control=True,
    typical_engagement_range_km=20.0,
    time_of_flight_typical_s=55.0,
    primary_precision_munition="M982 Excalibur",
    notes="Titanium-aluminum construction reduces weight 3,175 kg vs M198. "
          "Air-portable: V-22 Osprey external sling, CH-47 internal/external, "
          "C-130 internal. BAE reopening Sheffield production line in 2025. "
          "M777ER tested 55-cal barrel for 70 km range.",
    operational_lessons_ukraine="198 systems delivered (US 108, Canada 4, "
          "Australia 6, plus replenishments). Effective for accuracy vs older "
          "Soviet-pattern systems; vulnerable to drone spotting and shrapnel; "
          "barrels wear under high-volume fire. Excalibur effectiveness collapsed "
          "from 70% to 6% under Russian EW jamming within 6 weeks of arrival.",
    sources=[ARMY_REC_M777, ARMY_TECH_M777, WIKI_M777, GLOBAL_MIL_M777,
             DSIAC_M777ER, JPEO_M777, RUSI_CRANNY_EVANS_2023],
)


M109A7_PALADIN = Platform(
    name="M109A7 Paladin",
    designation="M109A7 (PIM)",
    type="tracked_sp_tube",
    manufacturer="BAE Systems Land & Armaments",
    origin="United States",
    year_adopted=2014,
    in_service_count="~300 in US service; 580 procurement target",
    caliber_mm=155,
    barrel_length_calibers=39,
    muzzle_velocity_ms=827,
    elevation_range_deg=(-3, 75),
    munitions=[
        Munition(name="M107", full_name="M107 HE", type="HE",
                 max_range_km=22.0, cep_m=267, warhead_kg=15.0,
                 notes="Standard high-explosive",
                 sources=[ARMY_TECH_M109]),
        Munition(name="M549A1 RAP",
                 full_name="M549A1 Rocket-Assisted Projectile",
                 type="HE-RAP", max_range_km=30.0, cep_m=320, warhead_kg=11.4,
                 notes="Extended-range",
                 sources=[ARMY_TECH_M109]),
        Munition(name="M982 Excalibur",
                 full_name="M982A1 Excalibur Ib",
                 type="GPS-guided", max_range_km=40.0, cep_m=2.0, warhead_kg=10.0,
                 notes="Compatible with M109A7 fire control",
                 sources=[WIKI_EXCALIBUR]),
        Munition(name="M1156 PGK",
                 full_name="Precision Guidance Kit",
                 type="GPS-corrected", max_range_km=22.0, cep_m=30.0, warhead_kg=15.0,
                 notes="Course-correcting fuze",
                 sources=[ARMY_TECH_M109]),
    ],
    crew=4, rounds_onboard=39,
    rate_of_fire_sustained_rpm=1.0, rate_of_fire_burst_rpm=4.0,
    rounds_per_engagement=4,
    combat_weight_kg=38101, max_road_speed_kmh=61, operational_range_km=300,
    emplacement_time_s=60, displacement_time_s=45,
    tau_t_baseline_min=1.0,
    fire_control_system="Automatic Fire Control System (AFCS) / Paladin Digital Fire Control",
    digital_fire_control=True,
    typical_engagement_range_km=18.0,
    time_of_flight_typical_s=50.0,
    primary_precision_munition="M982 Excalibur",
    notes="Latest variant of M109 family in service since 1963. Shares Bradley "
          "chassis components: 600-675 hp Detroit Diesel V903, HMPT-800 "
          "transmission. 600V onboard power for electric rammer. M992A3 CAT "
          "ammunition carrier companion. M109-52 prototype (52-cal barrel) "
          "announced by BAE in 2025 targeting 60+ km range.",
    operational_lessons_ukraine="18 M109A6 delivered to Ukraine 2023. Spare parts "
          "and ammunition logistics dependency. Shoot-and-scoot critical given "
          "Russian counter-battery cycle.",
    sources=[BAE_M109A7, ARMY_REC_M109A7, ARMY_TECH_M109, CALIBRE_M109A7_2026,
             DEFENSE_FEEDS_M109_2026, WIKI_M109],
)


M142_HIMARS = Platform(
    name="M142 HIMARS",
    designation="M142",
    type="wheeled_mlrs",
    manufacturer="Lockheed Martin Missiles and Fire Control",
    origin="United States",
    year_adopted=2010,
    in_service_count="750+ delivered worldwide (Lockheed Martin, Nov 2025)",
    caliber_mm=227,
    barrel_length_calibers=0,
    muzzle_velocity_ms=0,
    elevation_range_deg=(0, 60),
    munitions=[
        Munition(name="M31A2 GMLRS-U",
                 full_name="M31A2 Guided MLRS Unitary",
                 type="GMLRS", max_range_km=92.0, cep_m=2.5, warhead_kg=91.0,
                 notes="200 lb HE blast/fragmentation, multi-mode fuze "
                       "(point detonation, delay, height of burst)",
                 sources=[DEFENSE_POST_HIMARS, LM_HIMARS]),
        Munition(name="M30A2 GMLRS-AW",
                 full_name="GMLRS Alternative Warhead",
                 type="GMLRS", max_range_km=92.0, cep_m=2.5, warhead_kg=91.0,
                 notes="Pre-formed fragmenting warhead for area effects, "
                       "replaces M30 DPICM submunitions",
                 sources=[DEFENSE_POST_HIMARS]),
        Munition(name="ER GMLRS",
                 full_name="Extended Range GMLRS",
                 type="GMLRS-ER", max_range_km=150.0, cep_m=4.0, warhead_kg=91.0,
                 notes="Doubles range while retaining precision; in production",
                 sources=[ARMY_REC_HIMARS_2025]),
        Munition(name="GLSDB",
                 full_name="Ground Launched Small Diameter Bomb",
                 type="winged-glide", max_range_km=150.0, cep_m=1.0, warhead_kg=93.0,
                 notes="GBU-39 SDB strapped to M26 rocket motor; "
                       "U-turn capability for terminal attack",
                 sources=[WIKI_HIMARS]),
        Munition(name="ATACMS Block IV",
                 full_name="MGM-140E ATACMS Block IV",
                 type="ballistic-missile", max_range_km=300.0, cep_m=9.0, warhead_kg=227.0,
                 notes="One missile per pod; legacy long-range strike",
                 sources=[WIKI_HIMARS]),
        Munition(name="PrSM Inc 1",
                 full_name="Precision Strike Missile Increment 1",
                 type="ballistic-missile", max_range_km=499.0, cep_m=10.0, warhead_kg=200.0,
                 notes="2 missiles per pod (vs 1 ATACMS). Milestone C July 2025; "
                       "modular open architecture for future seekers/multi-domain. "
                       "Replaces ATACMS as theater strike centerpiece.",
                 sources=[ARMY_REC_HIMARS_2025]),
    ],
    crew=3, rounds_onboard=6,
    rate_of_fire_sustained_rpm=0.6, rate_of_fire_burst_rpm=6.0,
    rounds_per_engagement=6,
    combat_weight_kg=16250, max_road_speed_kmh=85, operational_range_km=480,
    emplacement_time_s=30, displacement_time_s=30,
    tau_t_baseline_min=0.75,
    fire_control_system="Improved Fire Control System (IFCS) / Common Fire Control System",
    digital_fire_control=True,
    typical_engagement_range_km=70.0,
    time_of_flight_typical_s=180.0,
    primary_precision_munition="M31A2 GMLRS-Unitary",
    notes="C-130 transportable on FMTV M1140 6x6 chassis. Sapphire-laminated "
          "polycarbonate cab windows. Pod-interchangeable with M270A2. Reload "
          "5-10 min from M1148 resupply vehicle. Counter-battery radar arrival "
          "~90 sec post-launch drives 30-sec displacement discipline. Camden, AR "
          "production line. GMARS 2-pod variant with Rheinmetall on HX 8x8 "
          "chassis announced 2024.",
    operational_lessons_ukraine="Decisive against Russian C2 nodes, ammunition "
          "depots, and bridges (Antonivka, Chonhar, Crimea Bridge). Belgorod and "
          "Kursk strikes 2024-25 after restrictions lifted. First FPV-drone HIMARS "
          "kill confirmed May 2025. Wooden decoys deployed by Russia as "
          "countermeasure with limited success against ISR overhead.",
    sources=[LM_HIMARS, ARMY_REC_HIMARS_2025, DEFENSE_POST_HIMARS, WIKI_HIMARS],
)


MSTA_SM2 = Platform(
    name="2S33 Msta-SM2",
    designation="2S19M2 / 2S33",
    type="tracked_sp_tube",
    manufacturer="Uraltransmash (Yekaterinburg)",
    origin="Russia",
    year_adopted=2013,
    in_service_count="~300 2S19/M1 + 300 2S19M2/2S33 (2024)",
    caliber_mm=152.4,
    barrel_length_calibers=60,
    muzzle_velocity_ms=828,
    elevation_range_deg=(-3, 68),
    munitions=[
        Munition(name="OF-45", full_name="OF-45 HE-FRAG",
                 type="HE-FRAG", max_range_km=24.7, cep_m=300, warhead_kg=43.56,
                 notes="Standard HE-FRAG, 6.88 kg TNT",
                 sources=[ARMY_TECH_MSTA, WIKI_MSTA]),
        Munition(name="OF-61", full_name="OF-61 base-bleed HE-FRAG",
                 type="HE-FRAG-BB", max_range_km=28.9, cep_m=320, warhead_kg=42.86,
                 notes="Base-bleed extended range",
                 sources=[WIKI_MSTA]),
        Munition(name="3OF72", full_name="3OF72 extended-range",
                 type="HE-FRAG", max_range_km=30.0, cep_m=300, warhead_kg=42.0,
                 notes="Standard extended-range round on M2 variant",
                 sources=[ARMY_REC_MSTA_2025]),
        Munition(name="Krasnopol-M2",
                 full_name="2K25 Krasnopol-M2 laser-guided",
                 type="laser-SAL", max_range_km=43.0, cep_m=1.0, warhead_kg=11.0,
                 notes="Semi-active laser homing, requires UAV laser designator "
                       "(Orlan-30 typical). 3-5m CEP in operational use; >40km "
                       "range. Used integrated with reconnaissance-fire complex.",
                 sources=[ARMY_REC_MSTA_2025, RUSI_CRANNY_EVANS_2023]),
        Munition(name="3RB30", full_name="3RB30 jammer projectile",
                 type="EW", max_range_km=20.0, cep_m=None, warhead_kg=20.0,
                 notes="RF jammer payload, disrupts enemy comms",
                 sources=[ARMY_TECH_MSTA]),
    ],
    crew=5, rounds_onboard=50,
    rate_of_fire_sustained_rpm=1.0, rate_of_fire_burst_rpm=10.0,
    rounds_per_engagement=5,
    combat_weight_kg=42000, max_road_speed_kmh=60, operational_range_km=500,
    emplacement_time_s=75, displacement_time_s=60,
    tau_t_baseline_min=2.5,
    fire_control_system="Uspekh-S Automated Guidance and Fire Control System (AGFCS)",
    digital_fire_control=True,
    typical_engagement_range_km=20.0,
    time_of_flight_typical_s=55.0,
    primary_precision_munition="Krasnopol-M2",
    notes="Hull derived from T-80 tank, powered by T-72-derivative V-84A diesel "
          "(780-840 hp). Automatic loader handles full 152mm rounds. AP-18D 21hp "
          "gas turbine APU for turret operation engine-off. Backbone of Russian "
          "artillery in Ukraine. M2 variant adds Uspekh-S AGFCS, GPS/GLONASS, "
          "drone-data integration (Orlan-10/30, Forpost-Ru).",
    operational_lessons_ukraine="246 2S19 lost (194 destroyed) and 54 2S19M2 lost "
          "(33 destroyed) in Ukraine through August 2025 per Oryx OSINT. Backbone "
          "of Russian fires complex; reconnaissance-fire pairing with Orlan-30 + "
          "Krasnopol cited by RUSI as enabling 3-min targeting cycles when "
          "integrated, vs 30 min when not.",
    sources=[WIKI_MSTA, ARMY_TECH_MSTA, ARMY_REC_MSTA_2025,
             RUSI_CRANNY_EVANS_2023, ORYX_LOSSES],
)


PLATFORMS: dict[str, Platform] = {
    "m777":   M777A2,
    "m109":   M109A7_PALADIN,
    "himars": M142_HIMARS,
    "msta":   MSTA_SM2,
}

PLATFORM_DISPLAY_ORDER = ["m777", "m109", "himars", "msta"]


def get_platform(key: str) -> Platform:
    return PLATFORMS[key]


def time_of_flight_seconds(range_km: float, muzzle_velocity_ms: int = 827,
                           shell_type: str = "standard") -> float:
    """
    Approximate time of flight, calibrated to RUSI's 75-sec/25-km benchmark
    (Cranny-Evans 2023) for 155mm tube artillery.
    """
    if shell_type == "rocket":
        return range_km / 0.4
    base_factor = 75.0 / (25.0 ** 0.85)
    return base_factor * (range_km ** 0.85)


def all_unique_sources() -> list[Source]:
    """Return all unique sources cited across platforms and munitions."""
    seen = set()
    out = []
    for plat in PLATFORMS.values():
        for src in plat.sources:
            key = (src.publisher, src.title, src.year)
            if key not in seen:
                seen.add(key)
                out.append(src)
        for mun in plat.munitions:
            for src in mun.sources:
                key = (src.publisher, src.title, src.year)
                if key not in seen:
                    seen.add(key)
                    out.append(src)
    return out
