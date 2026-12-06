"""
Generate publication-grade 300-DPI data visualizations for the A0 Academic Poster
using verified real experimental datasets in ColdChain-DigitalTwin-Platform.
"""
import json
import math
from pathlib import Path

import matplotlib as mpl
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

# ── Global Styling (Unified Academic Palette + Crisp Korean Font) ──────────
mpl.rcParams["font.family"] = ["Noto Sans KR", "Malgun Gothic", "DejaVu Sans"]
mpl.rcParams["axes.unicode_minus"] = False
mpl.rcParams["figure.dpi"] = 300
mpl.rcParams["savefig.dpi"] = 300
mpl.rcParams["axes.edgecolor"] = "#CBD5E1"
mpl.rcParams["axes.linewidth"] = 0.9
mpl.rcParams["grid.color"] = "#E2E8F0"
mpl.rcParams["grid.linestyle"] = "--"
mpl.rcParams["grid.linewidth"] = 0.6

NAVY = "#0F2942"
TEAL = "#0284C7"
CYAN = "#06B6D4"
EMERALD = "#059669"
CRIMSON = "#DC2626"
AMBER = "#D97706"
SLATE = "#475569"

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "Visualization_Final_Poster" / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def magnus_psat(temp_c: np.ndarray) -> np.ndarray:
    return 0.61078 * np.exp((17.27 * temp_c) / (temp_c + 237.3))


# ═══════════════════════════════════════════════════════════════════════════
# FIG 1: Climatic Chamber 22-Hour 12-Step Time-Series Calibration
# ═══════════════════════════════════════════════════════════════════════════
def build_fig1_chamber():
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
        2, 1, figsize=(9.2, 5.4), sharex=True, gridspec_kw={"height_ratios": [1.15, 1.0], "hspace": 0.14}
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
    ax1.plot(d["elapsed_h"], d["c6_03_temp_c"], color=CRIMSON, lw=1.25, ls=":", alpha=0.85, label="보정 전 원시값 (Raw c6-03, 자체발열 +2.1°C)", zorder=3)
    ax1.plot(d["elapsed_h"], d["ref_temp_c"], color=NAVY, lw=1.9, ls="--", alpha=0.92, label="항온항습 챔버 기준 (Reference)", zorder=4)
    ax1.plot(d["elapsed_h"], d["c3_t_cal"], color=TEAL, lw=1.7, alpha=0.95, label="1차 보정 후 (MAE 0.06°C / R²=0.99999)", zorder=5)

    ax1.set_ylabel("온도 (°C)", fontsize=10, fontweight="bold", color=NAVY)
    ax1.set_ylim(-18, 69)
    ax1.set_title("항온항습 챔버 22.4시간 12스텝 시계열 교정 (carrier-c6-03, 5초 간격 16,160샘플)", fontsize=11, fontweight="bold", color=NAVY, pad=8, loc="left")

    ax1.text((h_rh_start + h_rh_end) / 2, 65.5, "Phase 1: 25°C 습도 스윕\n(40→50→60→70→80% RH)", ha="center", va="top", fontsize=7.9, fontweight="bold", color="#0369A1")
    ax1.text((h_t_start + h_t_end) / 2, 65.5, "Phase 2: 광대역 온도 스윕 (-10→0→10→20→30→40→50°C)", ha="center", va="top", fontsize=7.9, fontweight="bold", color="#B45309")
    ax1.text((h_t_end + d["elapsed_h"].max()) / 2, 65.5, "팬 정지\n무풍 구간", ha="center", va="top", fontsize=7.4, fontweight="bold", color=SLATE)

    ax1.annotate(
        "급랭 열응답 τ90 = 29.3분\n(EN 12830 ≤ 60분 합격)",
        xy=(9.6, -5.0),
        xytext=(2.6, -13.0),
        fontsize=8.0,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec=TEAL, lw=0.9),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2, connectionstyle="arc3,rad=0.14"),
        zorder=7,
    )
    ax1.legend(loc="lower right", fontsize=7.7, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    # Bottom panel: Relative Humidity + Magnus Psat
    ax2.plot(d["elapsed_h"], d["c6_03_rh_pct"], color=AMBER, lw=1.25, ls=":", alpha=0.88, label="보정 전 원시 습도 (Raw RH)", zorder=3)
    ax2.plot(d["elapsed_h"], d["ref_rh_pct"], color=NAVY, lw=1.8, ls="--", alpha=0.92, label="챔버 기준 습도 (Reference RH)", zorder=4)
    ax2.plot(d["elapsed_h"], d["c3_rh_cal"], color=EMERALD, lw=1.6, alpha=0.95, label="Magnus Psat + 선형 보정 (RMSE 8.74% → 0.35% RH)", zorder=5)

    ax2.set_ylabel("상대습도 (%RH)", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_xlabel("경과 시간 (Elapsed Time, hours)", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_ylim(10, 108)
    ax2.set_xlim(0, d["elapsed_h"].max())

    ax2.annotate(
        "Magnus Psat 물리-통계 결합 보정\n0°C 외삽 오차: -5.21% → -0.35% RH\n(약 15배 정밀도 향상)",
        xy=(11.5, 45),
        xytext=(13.2, 74),
        fontsize=7.9,
        fontweight="bold",
        color="#065F46",
        bbox=dict(boxstyle="round,pad=0.35", fc="#ECFDF5", ec=EMERALD, lw=0.9),
        arrowprops=dict(arrowstyle="->", color=EMERALD, lw=1.2, connectionstyle="arc3,rad=-0.12"),
        zorder=7,
    )
    ax2.legend(loc="upper left", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    fig.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.10)
    out = OUT_DIR / "fig1_chamber_timeseries.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


# ═══════════════════════════════════════════════════════════════════════════
# FIG 2: 400 Hz Drop-Test Impact Waveforms + Peak G vs sqrt(h) + 6-Pos Inset
# ═══════════════════════════════════════════════════════════════════════════
def build_fig2_impact():
    base = ROOT / "data" / "accel_calibration" / "carrier-c6-04"
    meta = pd.read_csv(base / "drop_metadata.csv")
    valid = meta[(meta["valid"] == 1) & (meta["saturated"] == False)].copy()

    reps = [
        (5, "h05cm_t01_id002.csv", "#0EA5E9"),
        (10, "h10cm_t01_id002.csv", "#10B981"),
        (15, "h15cm_t01_id001.csv", "#F59E0B"),
        (20, "h20cm_t02_id011.csv", "#DC2626"),
    ]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(9.4, 4.15), gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.24}
    )
    fig.patch.set_facecolor("white")

    # Left Panel: 400 Hz Overlay Waveforms
    ax1.set_facecolor("white")
    ax1.axvspan(-190, -18, color="#EFF6FF", alpha=0.78, zorder=0)
    ax1.axhline(16.0, color=CRIMSON, lw=1.0, ls="--", alpha=0.75, zorder=2)
    ax1.axhline(1.0, color=SLATE, lw=0.8, ls=":", alpha=0.6, zorder=2)
    ax1.grid(True, zorder=1)

    for h_cm, fname, col in reps:
        w = pd.read_csv(base / "drops" / fname)
        idx_peak = w["mag_g"].idxmax()
        t_peak = w.loc[idx_peak, "t_ms"]
        t_rel = w["t_ms"] - t_peak
        mask = (t_rel >= -230) & (t_rel <= 115)
        pk_val = w.loc[idx_peak, "mag_g"]
        ax1.plot(t_rel[mask], w.loc[mask, "mag_g"], color=col, lw=1.7, label=f"{h_cm} cm (Peak {pk_val:.1f} G)", zorder=4)

    ax1.text(-104, 4.3, "자유낙하 무중력 구간\n(|a| ≈ 0 g, 75~184 ms)", ha="center", va="center", fontsize=7.8, fontweight="bold", color="#1D4ED8", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#93C5FD", alpha=0.94))
    ax1.text(-225, 16.35, "MPU6050 ±16 G 포화 상한", fontsize=7.6, fontweight="bold", color=CRIMSON)
    ax1.annotate("충돌 피크\n(t = 0 ms)", xy=(2, 14.1), xytext=(36, 12.2), fontsize=7.9, fontweight="bold", color=NAVY, bbox=dict(boxstyle="round,pad=0.25", fc="#FFF1F2", ec=CRIMSON, lw=0.8), arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1))

    ax1.set_xlim(-230, 115)
    ax1.set_ylim(-0.6, 17.6)
    ax1.set_xlabel("충돌 피크 기준 상대 시간 (ms, 400 Hz 샘플링)", fontsize=9.1, fontweight="bold", color=NAVY)
    ax1.set_ylabel("보정 3축 합성 가속도 |a| (G)", fontsize=9.1, fontweight="bold", color=NAVY)
    ax1.set_title("(A) 높이별 400 Hz 자유낙하 시계열 충격 파형", fontsize=10.1, fontweight="bold", color=NAVY, loc="left", pad=7)
    ax1.legend(loc="upper left", bbox_to_anchor=(0.01, 0.88), fontsize=7.6, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right Panel: Peak G vs sqrt(h) Regression (Group-mean fit consistent with CC-DOC-2026-29)
    ax2.set_facecolor("white")
    ax2.grid(True, zorder=1)
    grp = valid.groupby("height_cm")["peak_g"].agg(["mean", "std", "count"]).reset_index()
    sh_grp = np.sqrt(grp["height_cm"].values)
    mu_grp = grp["mean"].values

    slope, intercept = np.polyfit(sh_grp, mu_grp, 1)
    y_pred_grp = slope * sh_grp + intercept
    r2_grp = 1.0 - np.sum((mu_grp - y_pred_grp) ** 2) / np.sum((mu_grp - np.mean(mu_grp)) ** 2)

    xs = np.linspace(2.0, 4.7, 100)
    ax2.plot(xs, slope * xs + intercept, color=NAVY, lw=1.8, ls="--", label=f"높이별 선형 회귀 (R² = {r2_grp:.4f})", zorder=3)
    ax2.scatter(np.sqrt(valid["height_cm"].values), valid["peak_g"].values, color=TEAL, alpha=0.45, s=28, edgecolors="none", label="개별 낙하 실측 (N=24)", zorder=4)
    ax2.errorbar(
        sh_grp,
        mu_grp,
        yerr=grp["std"].values,
        fmt="o",
        color=CRIMSON,
        ecolor=CRIMSON,
        elinewidth=1.4,
        capsize=4,
        markersize=6.2,
        label="높이별 평균 ± SD",
        zorder=5,
    )

    label_offsets = {
        5: (0.14, -1.65),
        10: (-0.05, 1.35),
        15: (-0.15, 1.45),
        20: (-0.28, 1.25),
    }
    for _, row in grp.iterrows():
        h_int = int(row["height_cm"])
        sh = math.sqrt(row["height_cm"])
        dx, dy = label_offsets[h_int]
        ax2.text(sh + dx, row["mean"] + dy, f"{h_int}cm ({row['mean']:.1f}G)", ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.82))

    ax2.set_xlim(1.95, 4.82)
    ax2.set_ylim(0, 18.4)
    ax2.set_xlabel("낙하 높이 제곱근 √h (cm¹/²)", fontsize=9.1, fontweight="bold", color=NAVY)
    ax2.set_ylabel("최대 충격 가속도 Peak G (G)", fontsize=9.1, fontweight="bold", color=NAVY)
    ax2.set_title("(B) Peak G vs √h 동적 검증 (ASTM D5276)", fontsize=10.1, fontweight="bold", color=NAVY, loc="left", pad=7)
    ax2.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#CBD5E1")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # Inset: IEEE Std 1293 Static 6-Pose RMSE reduction
    ax_in = ax2.inset_axes([0.52, 0.08, 0.45, 0.34])
    ax_in.set_facecolor("#F8FAFC")
    bars = ax_in.bar([0, 1], [35.85, 1.28], color=[CRIMSON, EMERALD], width=0.50, zorder=3)
    ax_in.set_xticks([0, 1])
    ax_in.set_xticklabels(["교정 전\n(Raw)", "교정 후\n(Cal)"])
    ax_in.set_ylim(0, 45)
    ax_in.set_ylabel("RMSE (mg)", fontsize=7.0, color=NAVY)
    ax_in.set_title("IEEE 1293 정적 교정 (-96.4%)", fontsize=7.3, fontweight="bold", color=NAVY, pad=3)
    ax_in.tick_params(axis="both", labelsize=7.0)
    ax_in.grid(axis="y", zorder=0)
    ax_in.spines["top"].set_visible(False)
    ax_in.spines["right"].set_visible(False)
    for b, val in zip(bars, [35.85, 1.28]):
        ax_in.text(b.get_x() + b.get_width() / 2, val + 1.5, f"{val:.2f}", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=NAVY)

    fig.subplots_adjust(left=0.07, right=0.98, top=0.90, bottom=0.14)
    out = OUT_DIR / "fig2_impact_400hz_validation.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


# ═══════════════════════════════════════════════════════════════════════════
# FIG 3: Real Field Driving 3h 39m Spatio-Temporal Telemetry + GPS Route
# ═══════════════════════════════════════════════════════════════════════════
def build_fig3_driving():
    jpath = ROOT / "scratch" / "backup_20261011_raw_session.json"
    df = pd.DataFrame(json.load(open(jpath, "r", encoding="utf-8")))
    df["ts"] = pd.to_datetime(df["timestamp_str"])
    df = df.sort_values("ts").reset_index(drop=True)

    gps = df[(df["lat"].notnull()) & (df["lat"] != 0) & (df["lng"] != 0)].copy()
    shocks = df[df["g_force"] >= 1.8].copy()
    shocks_gps = gps[gps["g_force"] >= 1.8].copy()

    fig = plt.figure(figsize=(9.4, 4.75))
    fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(3, 2, width_ratios=[1.62, 1.0], wspace=0.26, hspace=0.18)

    ax_t = fig.add_subplot(gs[0, 0])
    ax_v = fig.add_subplot(gs[1, 0], sharex=ax_t)
    ax_g = fig.add_subplot(gs[2, 0], sharex=ax_t)
    ax_map = fig.add_subplot(gs[:, 1])

    # Row 1: Temperature & Humidity
    ax_t.set_facecolor("white")
    ax_t.grid(True, zorder=0)
    l1 = ax_t.plot(df["ts"], df["temperature"], color=CRIMSON, lw=1.5, label="내부 온도 (°C)")
    ax_t.set_ylabel("온도 (°C)", fontsize=8.5, fontweight="bold", color=CRIMSON)
    ax_t.set_ylim(23.5, 34.2)
    ax_t.tick_params(axis="y", colors=CRIMSON, labelsize=8)
    ax_t.tick_params(axis="x", labelbottom=False)
    ax_t.spines["top"].set_visible(False)

    ax_rh = ax_t.twinx()
    l2 = ax_rh.plot(df["ts"], df["humidity"], color=TEAL, lw=1.35, alpha=0.88, label="상대습도 (%RH)")
    ax_rh.set_ylabel("습도 (%)", fontsize=8.5, fontweight="bold", color=TEAL)
    ax_rh.set_ylim(30, 66)
    ax_rh.tick_params(axis="y", colors=TEAL, labelsize=8)
    ax_rh.spines["top"].set_visible(False)

    lines = l1 + l2
    ax_t.legend(lines, [l.get_label() for l in lines], loc="upper right", fontsize=7.3, ncol=2, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")
    ax_t.set_title("(A) 실차 운송 3시간 39분 다중 센서 시계열 (647건, LittleFS 무손실)", fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=6)

    # Row 2: Speed
    ax_v.set_facecolor("white")
    ax_v.grid(True, zorder=0)
    ax_v.fill_between(df["ts"], 0, df["speed"], color=EMERALD, alpha=0.22, zorder=2)
    ax_v.plot(df["ts"], df["speed"], color=EMERALD, lw=1.35, zorder=3)
    ax_v.set_ylabel("속도 (km/h)", fontsize=8.5, fontweight="bold", color=EMERALD)
    ax_v.set_ylim(0, 88)
    ax_v.tick_params(axis="y", labelsize=8)
    ax_v.tick_params(axis="x", labelbottom=False)
    ax_v.spines["top"].set_visible(False)
    ax_v.spines["right"].set_visible(False)
    ax_v.text(df["ts"].iloc[int(len(df)*0.75)], 72, f"최고 {df['speed'].max():.1f} km/h", fontsize=7.6, fontweight="bold", color="#065F46", bbox=dict(boxstyle="round,pad=0.2", fc="#ECFDF5", ec=EMERALD, lw=0.7))

    # Row 3: Impact G-Force
    ax_g.set_facecolor("white")
    ax_g.grid(True, zorder=0)
    ax_g.axhline(1.8, color=CRIMSON, lw=1.0, ls="--", alpha=0.8, zorder=2)
    ax_g.vlines(df["ts"], 0, df["g_force"], color="#94A3B8", lw=0.75, alpha=0.7, zorder=2)
    ax_g.scatter(shocks["ts"], shocks["g_force"], color=CRIMSON, s=22, zorder=4, label=f"충격 경보 ≥1.8G ({len(shocks)}회)")
    ax_g.set_ylabel("충격 (G)", fontsize=8.5, fontweight="bold", color=NAVY)
    ax_g.set_xlabel("실제 운송 시각 (2026-10-11 KST)", fontsize=8.8, fontweight="bold", color=NAVY)
    ax_g.set_ylim(0, 8.2)
    ax_g.tick_params(axis="both", labelsize=8)
    ax_g.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax_g.spines["top"].set_visible(False)
    ax_g.spines["right"].set_visible(False)
    ax_g.legend(loc="upper left", fontsize=7.4, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    max_idx = df["g_force"].idxmax()
    ax_g.annotate(
        f"최대 {df.loc[max_idx, 'g_force']:.2f} G",
        xy=(df.loc[max_idx, "ts"], df.loc[max_idx, "g_force"]),
        xytext=(df.loc[max_idx, "ts"] - pd.Timedelta(minutes=46), 6.5),
        fontsize=7.6,
        fontweight="bold",
        color=CRIMSON,
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0),
    )

    # Right Panel: Spatio-Temporal GPS Route + Shock Map
    ax_map.set_facecolor("#F8FAFC")
    ax_map.grid(True, zorder=0)
    sc = ax_map.scatter(
        gps["lng"], gps["lat"], c=gps["speed"], cmap="viridis", s=15, alpha=0.88, zorder=3, label="GPS 궤적 (646점)"
    )
    ax_map.plot(gps["lng"], gps["lat"], color=NAVY, lw=0.8, alpha=0.35, zorder=2)
    ax_map.scatter(
        shocks_gps["lng"],
        shocks_gps["lat"],
        s=shocks_gps["g_force"] * 24,
        facecolors="none",
        edgecolors=CRIMSON,
        lw=1.4,
        zorder=5,
        label="≥1.8G 충격 지점",
    )
    ax_map.scatter(gps["lng"].iloc[0], gps["lat"].iloc[0], color=EMERALD, s=72, marker="^", edgecolors="white", lw=0.8, zorder=6, label="출발 (09:38)")
    ax_map.scatter(gps["lng"].iloc[-1], gps["lat"].iloc[-1], color=NAVY, s=66, marker="s", edgecolors="white", lw=0.8, zorder=6, label="도착 (13:18)")

    cbar = fig.colorbar(sc, ax=ax_map, orientation="horizontal", pad=0.14, fraction=0.046, aspect=24)
    cbar.set_label("운송 속도 (km/h)", fontsize=8.0, fontweight="bold", color=NAVY)
    cbar.ax.tick_params(labelsize=7.2)

    ax_map.set_title("(B) GPS 시공간 이동 궤적 & 충격 매핑", fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=6)
    ax_map.set_xlabel("경도 (Longitude, °E)", fontsize=8.2, fontweight="bold", color=NAVY)
    ax_map.set_ylabel("위도 (Latitude, °N)", fontsize=8.2, fontweight="bold", color=NAVY)
    ax_map.tick_params(labelsize=7.2)
    ax_map.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.3f°"))
    ax_map.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.3f°"))
    ax_map.xaxis.set_major_locator(mticker.MaxNLocator(4))
    ax_map.yaxis.set_major_locator(mticker.MaxNLocator(5))
    ax_map.legend(loc="upper left", fontsize=7.1, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#CBD5E1")

    fig.subplots_adjust(left=0.07, right=0.98, top=0.92, bottom=0.11)
    out = OUT_DIR / "fig3_driving_telemetry_spatiotemporal.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


# ═══════════════════════════════════════════════════════════════════════════
# FIG 4 (Discussion): Quantitative Error Reduction + 5-Axis Radar Comparison
# ═══════════════════════════════════════════════════════════════════════════
def build_fig4_discussion_metrics():
    fig = plt.figure(figsize=(9.2, 3.95))
    fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.22, 1.0], wspace=0.32)

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("white")
    metrics = [
        "통신 단절 데이터 유실\n(LittleFS 무손실 백필)",
        "가속도 6자세 RMSE\n(35.85 → 1.28 mg)",
        "습도 교정 RMSE\n(8.74 → 0.35 %RH)",
        "온도 0~50°C MAE\n(2.11 → 0.06 °C)",
    ]
    before_pct = [100.0, 100.0, 100.0, 100.0]
    after_pct = [0.0, (1.28 / 35.85) * 100, (0.35 / 8.74) * 100, (0.06 / 2.11) * 100]
    reductions = ["-100.0%", "-96.4%", "-96.0%", "-97.2%"]

    y = np.arange(len(metrics))
    h = 0.34
    ax1.barh(y + h / 2, before_pct, height=h, color="#FCA5A5", edgecolor=CRIMSON, lw=0.8, label="보정·백필 적용 전 (기준 100%)", zorder=3)
    ax1.barh(y - h / 2, [max(v, 1.2) for v in after_pct], height=h, color=EMERALD, edgecolor="#065F46", lw=0.8, label="본 연구 보정·복구 적용 후", zorder=4)

    for yi, ap, red in zip(y, after_pct, reductions):
        ax1.text(max(ap, 1.5) + 2.5, yi - h / 2, f"잔여 {ap:.1f}% ({red})", va="center", ha="left", fontsize=8.0, fontweight="bold", color="#065F46")

    ax1.set_yticks(y)
    ax1.set_yticklabels(metrics, fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.set_xlim(0, 116)
    ax1.set_xlabel("상대 오차 / 유실 비율 (적용 전 = 100%)", fontsize=8.5, fontweight="bold", color=NAVY)
    ax1.set_title("(A) 계측 보정 및 무손실 복구 정량 개선율", fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.grid(axis="x", zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", fontsize=7.3, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    ax2 = fig.add_subplot(gs[0, 1], polar=True)
    ax2.set_facecolor("#F8FAFC")
    labels = [
        "시계열 환경\n가시성",
        "실시간 충격\n감지",
        "공정 분기\n추적성",
        "소비자 신뢰\n·정보 투명성",
        "동적 품질예측\n확장성",
    ]
    N = len(labels)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    static_qr = [1.0, 0.5, 2.0, 2.0, 1.0]
    static_qr += static_qr[:1]
    proposed = [4.8, 4.7, 4.9, 4.6, 4.5]
    proposed += proposed[:1]

    ax2.set_theta_offset(np.pi / 2)
    ax2.set_theta_direction(-1)
    ax2.set_xticks(angles[:-1])
    ax2.set_xticklabels(labels, fontsize=7.9, fontweight="bold", color=NAVY)
    ax2.tick_params(axis="x", pad=13)
    ax2.set_ylim(0, 5.2)
    ax2.set_yticks([1, 2, 3, 4, 5])
    ax2.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=7.0, color=SLATE)
    ax2.grid(color="#CBD5E1", lw=0.7)

    ax2.plot(angles, static_qr, color=SLATE, lw=1.6, ls="--", label="기존 정적 QR (Static)")
    ax2.fill(angles, static_qr, color="#94A3B8", alpha=0.22)
    ax2.plot(angles, proposed, color=TEAL, lw=2.2, label="본 연구 (Dynamic QR + DT)")
    ax2.fill(angles, proposed, color=TEAL, alpha=0.25)

    ax2.set_title("(B) 기존 정적 QR vs 통합 플랫폼 역량 비교", fontsize=9.8, fontweight="bold", color=NAVY, pad=22)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=7.4, frameon=True, facecolor="white", edgecolor="#CBD5E1")

    fig.subplots_adjust(left=0.21, right=0.95, top=0.84, bottom=0.18)
    out = OUT_DIR / "fig4_discussion_error_and_radar.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


# ═══════════════════════════════════════════════════════════════════════════
# FIG 5 (Discussion): Temporal Dynamic Shelf-Life Vision Curve
# ═══════════════════════════════════════════════════════════════════════════
def build_fig5_shelflife():
    days = np.linspace(0, 14, 280)
    q_opt = 100.0 * np.exp(-0.024 * days)

    q_abuse = np.zeros_like(days)
    q = 100.0
    dt = days[1] - days[0]
    for i, d in enumerate(days):
        if i > 0:
            rate = 0.024
            if 3.2 <= d <= 4.1:
                rate = 0.145
            elif d > 4.2:
                rate = 0.055
            q = q * np.exp(-rate * dt)
            if abs(d - 4.2) < dt * 0.6:
                q -= 8.5
        q_abuse[i] = q

    idx_cross = np.argmin(np.abs(q_abuse - 60.0))
    d_cross = days[idx_cross]

    fig, ax = plt.subplots(figsize=(9.2, 3.2))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.grid(True, zorder=0)

    stages = [
        (0.0, 1.5, "#DCFCE7", "A00~A02\n농가 수확"),
        (1.5, 3.0, "#E0F2FE", "B10~B13\nAPC 선별·저장"),
        (3.0, 5.2, "#FEF3C7", "C10~C11\n콜드체인 운송"),
        (5.2, 14.0, "#F3E8FF", "D10 판매처 진열 · 소비 구간"),
    ]
    for s0, s1, col, lbl in stages:
        ax.axvspan(s0, s1, color=col, alpha=0.45, zorder=0)
        ax.text((s0 + s1) / 2, 113.5, lbl, ha="center", va="top", fontsize=7.5, fontweight="bold", color=NAVY)

    ax.axhline(60.0, color=CRIMSON, lw=1.1, ls="--", alpha=0.8, zorder=2)
    ax.text(0.25, 62.2, "상품성 한계 임계선 (Quality Threshold 60%)", fontsize=7.6, fontweight="bold", color=CRIMSON)

    ax.plot(days, q_opt, color=EMERALD, lw=2.3, label="적정 콜드체인 유지 (0~2°C, 무충격) → 잔존유통기한 14일+", zorder=4)
    ax.plot(days, q_abuse, color=CRIMSON, lw=2.3, label=f"온도 이탈(+10°C) + 충격(5.4G) 누적 → D+{d_cross:.1f}일 조기 한계 도달", zorder=5)
    ax.fill_between(days, q_abuse, q_opt, where=(days >= 3.2), color="#FECACA", alpha=0.35, zorder=2)

    ax.annotate(
        "운송 온도 이탈 + 충격 감지\n(실시간 알림 → 조기 출하 유도)",
        xy=(4.2, 74.5),
        xytext=(5.8, 95.5),
        fontsize=7.7,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec=CRIMSON, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1, connectionstyle="arc3,rad=0.12"),
        zorder=7,
    )

    ax.scatter([d_cross], [60.0], color=CRIMSON, s=58, zorder=6)
    ax.annotate(
        f"동적 유통기한 단축\n(D+{d_cross:.1f}일, 다이나믹 QR 갱신)",
        xy=(d_cross, 60.0),
        xytext=(6.2, 41.5),
        fontsize=7.7,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=NAVY, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1),
        zorder=7,
    )

    ax.set_xlim(0, 14)
    ax.set_ylim(30, 116)
    ax.set_xlabel("수확 후 경과 시간 (Days Post-Harvest, 시계열 품질 추적)", fontsize=9.0, fontweight="bold", color=NAVY)
    ax.set_ylabel("예측 품질 지수 (%)", fontsize=9.0, fontweight="bold", color=NAVY)
    ax.set_title("시계열 누적 열·충격 이력 기반 동적 잔존유통기한(Dynamic Shelf-Life) 확장 모델 (Arrhenius·VPD 개념 시뮬레이션)", fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=6)
    ax.legend(loc="lower left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    out = OUT_DIR / "fig5_discussion_shelflife_curve.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_fig1_chamber()
    build_fig2_impact()
    build_fig3_driving()
    build_fig4_discussion_metrics()
    build_fig5_shelflife()
    print("ALL 5 POLISHED FIGURES GENERATED SUCCESSFULLY.")
