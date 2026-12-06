"""
Generate a publication-grade 300-DPI English Climatic Chamber 22.4-Hour 12-Step
Time-Series Calibration chart (Temp & Magnus Psat RH) matching KSHS2026Fall v5/v6.
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

mpl.rcParams["font.family"] = ["Arial", "DejaVu Sans"]
mpl.rcParams["axes.unicode_minus"] = False
mpl.rcParams["figure.dpi"] = 300
mpl.rcParams["savefig.dpi"] = 300
mpl.rcParams["axes.edgecolor"] = "#CBD5E1"
mpl.rcParams["axes.linewidth"] = 0.9
mpl.rcParams["grid.color"] = "#E2E8F0"
mpl.rcParams["grid.linestyle"] = "--"
mpl.rcParams["grid.linewidth"] = 0.6

NAVY = "#002060"
TEAL = "#0284C7"
EMERALD = "#059669"
CRIMSON = "#DC2626"
AMBER = "#D97706"
SLATE = "#475569"

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "Visualization_Final_Poster" / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def magnus_psat(temp_c: np.ndarray) -> np.ndarray:
    return 0.61078 * np.exp((17.27 * temp_c) / (temp_c + 237.3))


def build_english_chamber_fig():
    csv_path = (
        ROOT
        / "data"
        / "chamber_calibration"
        / "merged_20261127_to_20261128_111804"
        / "chamber_and_boards_merged_20261128_111804.csv"
    )
    df = pd.read_csv(csv_path)
    df["ts"] = pd.to_datetime(df["timestamp_kst"])
    df["elapsed_h"] = (df["ts"] - df["ts"].iloc[0]).dt.total_seconds() / 3600.0
    d = df.iloc[::4].copy()

    # Exact calibrated equations from CC-DOC-2026-28 (carrier-c6-03)
    d["c3_t_cal"] = 0.99960 * d["c6_03_temp_c"] - 2.1382
    rh_psat = d["c6_03_rh_pct"] * (magnus_psat(d["c6_03_temp_c"]) / magnus_psat(d["c3_t_cal"]))
    d["c3_rh_cal"] = np.clip(1.26708 * rh_psat - 27.5804, 0, 100)

    t0 = df["ts"].iloc[0]
    h_rh_start = (pd.Timestamp("2026-11-27 13:46:00") - t0).total_seconds() / 3600.0
    h_rh_end = (pd.Timestamp("2026-11-27 21:40:00") - t0).total_seconds() / 3600.0
    h_t_start = (pd.Timestamp("2026-11-27 22:10:00") - t0).total_seconds() / 3600.0
    h_t_end = (pd.Timestamp("2026-11-28 08:12:00") - t0).total_seconds() / 3600.0

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9.4, 5.55), sharex=True, gridspec_kw={"height_ratios": [1.14, 1.0], "hspace": 0.14}
    )
    fig.patch.set_facecolor("white")

    for ax in (ax1, ax2):
        ax.set_facecolor("white")
        ax.axvspan(h_rh_start, h_rh_end, color="#E0F2FE", alpha=0.42, zorder=0)
        ax.axvspan(h_t_start, h_t_end, color="#FEF3C7", alpha=0.35, zorder=0)
        ax.axvspan(h_t_end, d["elapsed_h"].max(), color="#F1F5F9", alpha=0.75, zorder=0)
        ax.grid(True, zorder=1)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Top panel: Temperature
    ax1.plot(d["elapsed_h"], d["c6_03_temp_c"], color=CRIMSON, lw=1.3, ls=":", alpha=0.88, label="Raw FDT Pod (+2.1°C Self-Heating)", zorder=3)
    ax1.plot(d["elapsed_h"], d["ref_temp_c"], color=NAVY, lw=1.9, ls="--", alpha=0.92, label="Climatic Chamber Reference", zorder=4)
    ax1.plot(d["elapsed_h"], d["c3_t_cal"], color=TEAL, lw=1.75, alpha=0.95, label="Calibrated (MAE 0.06°C, R²=0.99999)", zorder=5)

    ax1.set_ylabel("Temperature (°C)", fontsize=10, fontweight="bold", color=NAVY)
    ax1.set_ylim(-18, 69)
    ax1.set_title("22.4-Hour 12-Step Climatic Chamber Calibration Time-Series (carrier-c6-03, 5-s Interval)", fontsize=10.8, fontweight="bold", color=NAVY, pad=8, loc="left")

    ax1.text((h_rh_start + h_rh_end) / 2, 65.5, "Phase 1: 25°C RH Sweep\n(40→50→60→70→80% RH)", ha="center", va="top", fontsize=8.0, fontweight="bold", color="#0369A1")
    ax1.text((h_t_start + h_t_end) / 2, 65.5, "Phase 2: Wide Temp Sweep (−10→0→10→20→30→40→50°C)", ha="center", va="top", fontsize=8.0, fontweight="bold", color="#B45309")
    ax1.text((h_t_end + d["elapsed_h"].max()) / 2, 65.5, "Fan-Off\nCool-Down", ha="center", va="top", fontsize=7.5, fontweight="bold", color=SLATE)

    ax1.annotate(
        "Rapid Cooling τ90 = 29.3 min\n(BS EN 12830 ≤ 60 min PASS)",
        xy=(9.6, -5.0),
        xytext=(2.3, -13.0),
        fontsize=8.0,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec=TEAL, lw=0.9),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2, connectionstyle="arc3,rad=0.14"),
        zorder=7,
    )
    ax1.legend(loc="lower right", fontsize=7.9, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    # Bottom panel: Relative Humidity + Magnus Psat
    ax2.plot(d["elapsed_h"], d["c6_03_rh_pct"], color=AMBER, lw=1.3, ls=":", alpha=0.88, label="Raw FDT RH (%)", zorder=3)
    ax2.plot(d["elapsed_h"], d["ref_rh_pct"], color=NAVY, lw=1.85, ls="--", alpha=0.92, label="Chamber Reference RH (%)", zorder=4)
    ax2.plot(d["elapsed_h"], d["c3_rh_cal"], color=EMERALD, lw=1.65, alpha=0.95, label="Magnus Psat + Linear (RMSE 8.74 → 0.35% RH)", zorder=5)

    ax2.set_ylabel("Relative Humidity (%RH)", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Elapsed Time (hours)", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_ylim(10, 108)
    ax2.set_xlim(0, d["elapsed_h"].max())

    ax2.annotate(
        "Magnus Psat Physics-Linear Model\n0°C Extrapolation: −5.21% → −0.35% RH\n(~15× Accuracy Improvement)",
        xy=(11.5, 45),
        xytext=(13.1, 74),
        fontsize=8.0,
        fontweight="bold",
        color="#065F46",
        bbox=dict(boxstyle="round,pad=0.35", fc="#ECFDF5", ec=EMERALD, lw=0.9),
        arrowprops=dict(arrowstyle="->", color=EMERALD, lw=1.2, connectionstyle="arc3,rad=-0.12"),
        zorder=7,
    )
    ax2.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    fig.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.10)
    out = OUT_DIR / "fig_v6_chamber_en.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_english_chamber_fig()
