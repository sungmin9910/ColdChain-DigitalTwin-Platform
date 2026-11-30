#!/usr/bin/env python3
"""
Plot per-temperature-step (8 panels: -10..50 C) and per-humidity-step (5 panels + overview: 40..80% RH)
time-series graphs comparing Chamber Reference vs Unit 2 (carrier-c6-02) vs Unit 3 (carrier-c6-03).
Reads the existing raw merged CSV without modifying any CSV files.
"""

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


def configure_korean_font() -> None:
    plt.rcParams["axes.unicode_minus"] = False
    for font_name in ("Malgun Gothic", "NanumGothic", "AppleGothic", "DejaVu Sans"):
        try:
            plt.rcParams["font.family"] = font_name
            break
        except Exception:
            continue


TEMP_STEPS = [
    ("-10°C 구간", "2026-11-27 21:38:00", "2026-11-27 23:12:00"),
    ("0°C 구간", "2026-11-27 23:12:00", "2026-11-28 00:42:00"),
    ("10°C 구간", "2026-11-28 00:42:00", "2026-11-28 02:12:00"),
    ("20°C 구간", "2026-11-28 02:12:00", "2026-11-28 03:42:00"),
    ("25°C 정온 구간 (습도 스윕)", "2026-11-27 14:00:00", "2026-11-27 21:38:00"),
    ("30°C 구간", "2026-11-28 03:42:00", "2026-11-28 05:12:00"),
    ("40°C 구간", "2026-11-28 05:12:00", "2026-11-28 06:42:00"),
    ("50°C 구간", "2026-11-28 06:42:00", "2026-11-28 08:12:00"),
]

RH_STEPS = [
    ("40% RH 구간 (25°C)", "2026-11-27 14:00:00", "2026-11-27 15:40:00"),
    ("50% RH 구간 (25°C)", "2026-11-27 15:40:00", "2026-11-27 17:10:00"),
    ("60% RH 구간 (25°C)", "2026-11-27 17:10:00", "2026-11-27 18:40:00"),
    ("70% RH 구간 (25°C)", "2026-11-27 18:40:00", "2026-11-27 20:10:00"),
    ("80% RH 구간 (25°C)", "2026-11-27 20:10:00", "2026-11-27 21:38:00"),
    ("25°C 습도 전체 (40→80% RH)", "2026-11-27 14:00:00", "2026-11-27 21:38:00"),
]


def plot_temp_grid(df: pd.DataFrame, out_path: Path) -> None:
    fig, axes = plt.subplots(2, 4, figsize=(16, 8.2), dpi=160)
    axes_flat = axes.ravel()

    for ax, (title, s0, s1) in zip(axes_flat, TEMP_STEPS):
        sub = df[(df["dt"] >= s0) & (df["dt"] <= s1)]
        ax.plot(sub["dt"], sub["ref_temp_c"], color="#2563eb", lw=1.9, label="챔버 기준")
        ax.plot(sub["dt"], sub["c6_02_temp_c"], color="#ea580c", lw=1.6, label="2호기 (c6-02)")
        ax.plot(sub["dt"], sub["c6_03_temp_c"], color="#16a34a", lw=1.6, label="3호기 (c6-03)")

        tail = sub.iloc[-180:]
        r_m = tail["ref_temp_c"].mean()
        c2_m = tail["c6_02_temp_c"].mean()
        c3_m = tail["c6_03_temp_c"].mean()
        note = f"안정구간 평균\n기준: {r_m:.2f}°C\n2호: {c2_m:.2f}°C ({c2_m - r_m:+.2f})\n3호: {c3_m:.2f}°C ({c3_m - r_m:+.2f})"
        # Place info box cleanly without colliding with curves
        y_loc = 0.05 if ("-10" not in title and "25°C" not in title) else 0.52
        if "25°C" in title:
            ax.set_ylim(22.0, 31.5)
            y_loc = 0.05
        ax.text(
            0.97,
            y_loc,
            note,
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=7.8,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d1d5db", alpha=0.92),
        )

        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel("온도 (°C)", fontsize=8.5)
        ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=4))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        ax.tick_params(axis="both", labelsize=8)
        ax.grid(True, alpha=0.28, linestyle="--")

    handles, labels = axes_flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=3, fontsize=10.5, frameon=True)
    fig.suptitle("온도 스텝별 시계열 비교 — 챔버 기준 vs 2호기 vs 3호기 (원본)", fontsize=13.5, fontweight="bold", y=1.03)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_rh_grid(df: pd.DataFrame, out_path: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.2), dpi=160)
    axes_flat = axes.ravel()

    for ax, (title, s0, s1) in zip(axes_flat, RH_STEPS):
        sub = df[(df["dt"] >= s0) & (df["dt"] <= s1)]
        ax.plot(sub["dt"], sub["ref_rh_pct"], color="#2563eb", lw=1.9, label="챔버 기준")
        ax.plot(sub["dt"], sub["c6_02_rh_pct"], color="#ea580c", lw=1.6, label="2호기 (c6-02)")
        ax.plot(sub["dt"], sub["c6_03_rh_pct"], color="#16a34a", lw=1.6, label="3호기 (c6-03)")

        if "전체" not in title:
            tail = sub.iloc[-180:]
            r_m = tail["ref_rh_pct"].mean()
            c2_m = tail["c6_02_rh_pct"].mean()
            c3_m = tail["c6_03_rh_pct"].mean()
            note = f"안정구간 평균\n기준: {r_m:.2f}%\n2호: {c2_m:.2f}% ({c2_m - r_m:+.2f})\n3호: {c3_m:.2f}% ({c3_m - r_m:+.2f})"
            ax.text(
                0.97,
                0.05,
                note,
                transform=ax.transAxes,
                ha="right",
                va="bottom",
                fontsize=8.2,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d1d5db", alpha=0.92),
            )

        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel("상대습도 (%RH)", fontsize=8.8)
        ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=5))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        ax.tick_params(axis="both", labelsize=8.2)
        ax.grid(True, alpha=0.28, linestyle="--")

    handles, labels = axes_flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=3, fontsize=10.5, frameon=True)
    fig.suptitle("습도 스텝별 시계열 비교 (25°C) — 챔버 기준 vs 2호기 vs 3호기 (원본)", fontsize=13.5, fontweight="bold", y=1.03)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    configure_korean_font()
    merged_csv = Path("data/chamber_calibration/merged_20261127_to_20261128_111804/chamber_and_boards_merged_20261128_111804.csv")
    df = pd.read_csv(merged_csv, encoding="utf-8-sig")
    df["dt"] = pd.to_datetime(df["timestamp_kst"])

    out_dir = Path("data/chamber_calibration/comparison_c6_02_03")
    out_dir.mkdir(parents=True, exist_ok=True)
    p_t = out_dir / "temp_by_step_ref_c6_02_c6_03.png"
    p_h = out_dir / "rh_by_step_ref_c6_02_c6_03.png"

    plot_temp_grid(df, p_t)
    plot_rh_grid(df, p_h)
    print(f"[OK] Saved:\n  - {p_t}\n  - {p_h}")


if __name__ == "__main__":
    main()
