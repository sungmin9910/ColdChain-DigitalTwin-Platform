"""
Generate clean English 300-DPI Discussion charts tailored specifically to match the
typography and navy (#002060) academic aesthetic of KSHS2026Fall_DQRC App_v5_hsm.pptx.
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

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
SLATE = "#475569"

OUT_DIR = Path(__file__).resolve().parents[1] / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def build_fig7_calib_radar():
    fig = plt.figure(figsize=(9.4, 3.65))
    fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.32)

    # (A) Quantitative Error / Data Loss Reduction
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("white")
    metrics = [
        "Offline Data Loss\n(LittleFS Backfill)",
        "Accel 6-Pos RMSE\n(35.85 → 1.28 mg)",
        "Magnus RH RMSE\n(8.74 → 0.35 %RH)",
        "Temp 0–50°C MAE\n(2.11 → 0.06 °C)",
    ]
    before_pct = [100.0, 100.0, 100.0, 100.0]
    after_pct = [0.0, (1.28 / 35.85) * 100, (0.35 / 8.74) * 100, (0.06 / 2.11) * 100]
    reductions = ["-100.0%", "-96.4%", "-96.0%", "-97.2%"]

    y = np.arange(len(metrics))
    h = 0.35
    ax1.barh(y + h / 2, before_pct, height=h, color="#FCA5A5", edgecolor=CRIMSON, lw=0.8, label="Before Calibration / Backfill (100%)", zorder=3)
    ax1.barh(y - h / 2, [max(v, 1.3) for v in after_pct], height=h, color=EMERALD, edgecolor="#065F46", lw=0.8, label="After Proposed Method", zorder=4)

    for yi, ap, red in zip(y, after_pct, reductions):
        ax1.text(max(ap, 1.8) + 2.5, yi - h / 2, f"{ap:.1f}% ({red})", va="center", ha="left", fontsize=8.3, fontweight="bold", color="#065F46")

    ax1.set_yticks(y)
    ax1.set_yticklabels(metrics, fontsize=8.4, fontweight="bold", color=NAVY)
    ax1.set_xlim(0, 118)
    ax1.set_xlabel("Relative Error / Loss Ratio (Baseline = 100%)", fontsize=8.6, fontweight="bold", color=NAVY)
    ax1.set_title("(A) Calibration & Lossless Recovery Improvement", fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=7)
    ax1.grid(axis="x", zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")

    # (B) 5-Axis Capability Radar
    ax2 = fig.add_subplot(gs[0, 1], polar=True)
    ax2.set_facecolor("#F8FAFC")
    labels = [
        "Time-Series\nVisibility",
        "Real-Time\nShock Alert",
        "Multi-Stage\nTraceability",
        "Consumer\nTransparency",
        "Dynamic Shelf-\nLife Readiness",
    ]
    N = len(labels)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    static_qr = [1.0, 0.5, 2.0, 2.0, 1.0] + [1.0]
    proposed = [4.8, 4.7, 4.9, 4.6, 4.5] + [4.8]

    ax2.set_theta_offset(np.pi / 2)
    ax2.set_theta_direction(-1)
    ax2.set_xticks(angles[:-1])
    ax2.set_xticklabels(labels, fontsize=8.0, fontweight="bold", color=NAVY)
    ax2.tick_params(axis="x", pad=12)
    ax2.set_ylim(0, 5.2)
    ax2.set_yticks([1, 2, 3, 4, 5])
    ax2.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=7.0, color=SLATE)
    ax2.grid(color="#CBD5E1", lw=0.7)

    ax2.plot(angles, static_qr, color=SLATE, lw=1.6, ls="--", label="Static QR")
    ax2.fill(angles, static_qr, color="#94A3B8", alpha=0.22)
    ax2.plot(angles, proposed, color=TEAL, lw=2.2, label="Proposed DQR + DT")
    ax2.fill(angles, proposed, color=TEAL, alpha=0.25)

    ax2.set_title("(B) Static QR vs. Integrated DQR + DT", fontsize=9.8, fontweight="bold", color=NAVY, pad=20)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=7.6, frameon=True, facecolor="white", edgecolor="#CBD5E1")

    fig.subplots_adjust(left=0.21, right=0.95, top=0.83, bottom=0.19)
    out = OUT_DIR / "fig_v5_discussion_calib_radar.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def build_fig8_shelflife():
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

    fig, ax = plt.subplots(figsize=(9.4, 3.05))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.grid(True, zorder=0)

    stages = [
        (0.0, 1.6, "#DCFCE7", "Farm\n(A00)"),
        (1.6, 3.1, "#E0F2FE", "APC Sorting\n(A10–A15)"),
        (3.1, 5.2, "#FEF3C7", "Cold-Chain\nTransit"),
        (5.2, 14.0, "#F3E8FF", "Retail Display & Consumer Window (A16)"),
    ]
    for s0, s1, col, lbl in stages:
        ax.axvspan(s0, s1, color=col, alpha=0.45, zorder=0)
        ax.text((s0 + s1) / 2, 113.5, lbl, ha="center", va="top", fontsize=7.8, fontweight="bold", color=NAVY)

    ax.axhline(60.0, color=CRIMSON, lw=1.1, ls="--", alpha=0.8, zorder=2)
    ax.text(0.25, 62.2, "Marketable Quality Threshold (60%)", fontsize=7.8, fontweight="bold", color=CRIMSON)

    ax.plot(days, q_opt, color=EMERALD, lw=2.3, label="Optimal Cold-Chain (0–2°C, No Shock) → Shelf-Life 14+ Days", zorder=4)
    ax.plot(days, q_abuse, color=CRIMSON, lw=2.3, label=f"Thermal Excursion (+10°C) + Shock (5.4G) → Threshold at D+{d_cross:.1f} Days", zorder=5)
    ax.fill_between(days, q_abuse, q_opt, where=(days >= 3.2), color="#FECACA", alpha=0.35, zorder=2)

    ax.annotate(
        "In-Transit Thermal + Shock Event\n(Real-Time Alert → Priority Dispatch)",
        xy=(4.2, 74.5),
        xytext=(5.8, 95.5),
        fontsize=7.8,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.26", fc="#FEF2F2", ec=CRIMSON, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1, connectionstyle="arc3,rad=0.12"),
        zorder=7,
    )

    ax.scatter([d_cross], [60.0], color=CRIMSON, s=58, zorder=6)
    ax.annotate(
        f"Dynamic Shelf-Life Shortened\n(D+{d_cross:.1f}d, Auto-Updated via DQR)",
        xy=(d_cross, 60.0),
        xytext=(6.2, 41.0),
        fontsize=7.8,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.26", fc="white", ec=NAVY, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1),
        zorder=7,
    )

    ax.set_xlim(0, 14)
    ax.set_ylim(30, 116)
    ax.set_xlabel("Postharvest Time (Days, Continuous Time-Series Tracking)", fontsize=9.0, fontweight="bold", color=NAVY)
    ax.set_ylabel("Predicted Quality (%)", fontsize=9.0, fontweight="bold", color=NAVY)
    ax.set_title("Time-Series Dynamic Shelf-Life Vision Model (Arrhenius & VPD Conceptual Simulation)", fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=6)
    ax.legend(loc="lower left", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.95, edgecolor="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    out = OUT_DIR / "fig_v5_discussion_shelflife.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_fig7_calib_radar()
    build_fig8_shelflife()
    print("ENGLISH V5 DISCUSSION FIGURES READY.")
