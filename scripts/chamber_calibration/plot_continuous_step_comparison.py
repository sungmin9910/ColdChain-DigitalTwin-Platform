#!/usr/bin/env python3
"""
Generate continuous step-input time-series comparison graphs (Chamber Ref vs Unit 2 vs Unit 3):
  1) continuous_temp_step_input_ref_c6_02_c6_03.png   (Continuous temperature staircase -10..50 C)
  2) continuous_rh_step_input_ref_c6_02_c6_03.png     (Continuous humidity staircase 40..80% RH @ 25 C)
  3) continuous_temp_and_rh_ref_c6_02_c6_03.png       (Full continuous 12-step T & RH combined)
Reads existing merged CSV read-only.
"""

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


def main() -> None:
    configure_korean_font()
    merged_csv = Path(
        "data/chamber_calibration/merged_20261127_to_20261128_111804/chamber_and_boards_merged_20261128_111804.csv"
    )
    df = pd.read_csv(merged_csv, encoding="utf-8-sig")
    df["dt"] = pd.to_datetime(df["timestamp_kst"])

    out_dir = Path("data/chamber_calibration/comparison_c6_02_03")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Continuous Temperature Step-Input (-10 -> 0 -> 10 -> 20 -> 30 -> 40 -> 50 C)
    sub_t = df[(df["dt"] >= "2026-11-27 21:20:00") & (df["dt"] <= "2026-11-28 08:25:00")]
    fig, ax = plt.subplots(figsize=(13.5, 5.6), dpi=160)
    ax.plot(sub_t["dt"], sub_t["ref_temp_c"], color="#2563eb", lw=2.2, label="챔버 기준 온도 (°C)")
    ax.plot(sub_t["dt"], sub_t["c6_02_temp_c"], color="#ea580c", lw=1.8, label="2호기 온도 (carrier-c6-02)")
    ax.plot(sub_t["dt"], sub_t["c6_03_temp_c"], color="#16a34a", lw=1.8, label="3호기 온도 (carrier-c6-03)")

    # Annotate each temperature plateau cleanly
    t_labels = [
        ("2026-11-27 22:50:00", -12.8, "-10°C"),
        ("2026-11-28 00:22:00", -2.8, "0°C"),
        ("2026-11-28 01:52:00", 7.2, "10°C"),
        ("2026-11-28 03:22:00", 16.8, "20°C"),
        ("2026-11-28 04:52:00", 27.0, "30°C"),
        ("2026-11-28 06:22:00", 37.0, "40°C"),
        ("2026-11-28 07:50:00", 47.2, "50°C"),
    ]
    for ts, y, txt in t_labels:
        ax.text(pd.to_datetime(ts), y, txt, ha="center", va="top", fontsize=9, fontweight="bold", color="#1d4ed8")

    ax.set_ylim(-16, 58)
    ax.set_title("온도 스텝 인풋 연속 응답 비교 (-10 → 0 → 10 → 20 → 30 → 40 → 50°C)", fontsize=13, fontweight="bold")
    ax.set_xlabel("시각 (KST)", fontsize=10)
    ax.set_ylabel("온도 (°C)", fontsize=10)
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d\n%H:%M"))
    ax.grid(True, alpha=0.28, linestyle="--")
    ax.legend(loc="upper left", fontsize=10, frameon=True)
    fig.tight_layout()
    p1 = out_dir / "continuous_temp_step_input_ref_c6_02_c6_03.png"
    fig.savefig(p1)
    plt.close(fig)

    # 2. Continuous Humidity Step-Input (40 -> 50 -> 60 -> 70 -> 80% RH @ 25 C)
    sub_h = df[(df["dt"] >= "2026-11-27 13:55:00") & (df["dt"] <= "2026-11-27 21:42:00")]
    fig, ax = plt.subplots(figsize=(13.5, 5.6), dpi=160)
    ax.plot(sub_h["dt"], sub_h["ref_rh_pct"], color="#2563eb", lw=2.2, label="챔버 기준 습도 (%RH)")
    ax.plot(sub_h["dt"], sub_h["c6_02_rh_pct"], color="#ea580c", lw=1.8, label="2호기 습도 (carrier-c6-02)")
    ax.plot(sub_h["dt"], sub_h["c6_03_rh_pct"], color="#16a34a", lw=1.8, label="3호기 습도 (carrier-c6-03)")

    h_labels = [
        ("2026-11-27 15:05:00", 36.8, "40% RH"),
        ("2026-11-27 16:40:00", 47.6, "50% RH"),
        ("2026-11-27 18:10:00", 63.4, "60% RH"),
        ("2026-11-27 19:40:00", 74.2, "70% RH"),
        ("2026-11-27 21:08:00", 85.2, "80% RH"),
    ]
    for ts, y, txt in h_labels:
        ax.text(pd.to_datetime(ts), y, txt, ha="center", va="center", fontsize=9, fontweight="bold", color="#1d4ed8")

    ax.set_ylim(34, 89)
    ax.set_title("습도 스텝 인풋 연속 응답 비교 (25°C 정온: 40 → 50 → 60 → 70 → 80% RH)", fontsize=13, fontweight="bold")
    ax.set_xlabel("시각 (KST)", fontsize=10)
    ax.set_ylabel("상대습도 (%RH)", fontsize=10)
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d\n%H:%M"))
    ax.grid(True, alpha=0.28, linestyle="--")
    ax.legend(loc="upper left", fontsize=10, frameon=True)
    fig.tight_layout()
    p2 = out_dir / "continuous_rh_step_input_ref_c6_02_c6_03.png"
    fig.savefig(p2)
    plt.close(fig)

    # 3. Full Continuous Combined (12:51 ~ 11:18:04, both Temp & RH stacked)
    fig, axes = plt.subplots(2, 1, figsize=(13.5, 8.2), dpi=160, sharex=True)
    ax = axes[0]
    ax.plot(df["dt"], df["ref_temp_c"], color="#2563eb", lw=2.0, label="챔버 기준 온도 (°C)")
    ax.plot(df["dt"], df["c6_02_temp_c"], color="#ea580c", lw=1.6, label="2호기 온도 (c6-02)")
    ax.plot(df["dt"], df["c6_03_temp_c"], color="#16a34a", lw=1.6, label="3호기 온도 (c6-03)")
    ax.axvline(pd.to_datetime("2026-11-28 08:12:00"), color="#6b7280", ls=":", lw=1.2)
    ax.text(pd.to_datetime("2026-11-28 08:22:00"), 8, "프로그램 종료\n(08:12 팬 OFF)", fontsize=8.5, color="#374151", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d1d5db", alpha=0.9))
    ax.set_ylabel("온도 (°C)", fontsize=10)
    ax.set_title("전체 연속 시계열 비교 (2026-11-27 12:51 ~ 11-28 11:18) — 챔버 기준 vs 2호기 vs 3호기", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", ncol=3, fontsize=9.5, frameon=True)
    ax.grid(True, alpha=0.28, linestyle="--")

    ax = axes[1]
    ax.plot(df["dt"], df["ref_rh_pct"], color="#2563eb", lw=2.0, label="챔버 기준 습도 (%RH)")
    ax.plot(df["dt"], df["c6_02_rh_pct"], color="#ea580c", lw=1.6, label="2호기 습도 (c6-02)")
    ax.plot(df["dt"], df["c6_03_rh_pct"], color="#16a34a", lw=1.6, label="3호기 습도 (c6-03)")
    ax.axvline(pd.to_datetime("2026-11-28 08:12:00"), color="#6b7280", ls=":", lw=1.2)
    ax.set_ylabel("상대습도 (%RH)", fontsize=10)
    ax.set_xlabel("시각 (KST)", fontsize=10)
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d\n%H:%M"))
    ax.legend(loc="upper right", ncol=3, fontsize=9.5, frameon=True)
    ax.grid(True, alpha=0.28, linestyle="--")

    fig.tight_layout()
    p3 = out_dir / "continuous_temp_and_rh_ref_c6_02_c6_03.png"
    fig.savefig(p3)
    plt.close(fig)

    print(f"[OK] Saved:\n  - {p1}\n  - {p2}\n  - {p3}")


if __name__ == "__main__":
    main()
