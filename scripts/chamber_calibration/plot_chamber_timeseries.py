#!/usr/bin/env python3
"""
Generate separate & overlaid time-series plots comparing Climatic Chamber reference CSV
against a CarrierBoard dump CSV (Raw + Optional Calibrated).

Outputs inside <out-dir>:
  1) <device>_temp_separate_and_overlay.png   (Ref alone | Pod alone | Overlaid + dT)
  2) <device>_rh_separate_and_overlay.png     (Ref alone | Pod alone | Overlaid + dRH)
  3) <device>_full_37h_overview.png           (Full recording including post-program fan-off drift)
"""

import argparse
import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _read_csv_auto(path: Path) -> pd.DataFrame:
    for enc in ("utf-8-sig", "cp949", "euc-kr", "latin1"):
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception:
            continue
    raise RuntimeError(f"Failed to decode CSV: {path}")


def psat_kpa(temp_c: np.ndarray | pd.Series) -> np.ndarray | pd.Series:
    return 0.61078 * np.exp((17.27 * temp_c) / (temp_c + 237.3))


def configure_korean_font() -> None:
    plt.rcParams["axes.unicode_minus"] = False
    for font_name in ("Malgun Gothic", "NanumGothic", "AppleGothic", "DejaVu Sans"):
        try:
            plt.rcParams["font.family"] = font_name
            break
        except Exception:
            continue


def load_aligned(chamber_csv: Path, pod_csv: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ref = _read_csv_auto(chamber_csv)
    t_col = "Local Time" if "Local Time" in ref.columns else ref.columns[0]
    temp_col = "온도(기준)[℃]" if "온도(기준)[℃]" in ref.columns else ref.columns[1]
    rh_col = "습도(기준)[%]" if "습도(기준)[%]" in ref.columns else ref.columns[2]

    ref["dt"] = pd.to_datetime(ref[t_col]).astype("datetime64[ns]")
    ref = ref.sort_values("dt").set_index("dt")
    ref_5s = (
        pd.DataFrame(
            {
                "ref_temp_c": pd.to_numeric(ref[temp_col], errors="coerce"),
                "ref_rh_pct": pd.to_numeric(ref[rh_col], errors="coerce"),
            },
            index=ref.index,
        )
        .resample("5s")
        .mean()
        .dropna(subset=["ref_temp_c"])
        .reset_index()
    )
    ref_5s["dt"] = ref_5s["dt"].astype("datetime64[ns]")

    pod = _read_csv_auto(pod_csv)
    pod["dt"] = pd.to_datetime(pod["timestamp_kst"]).astype("datetime64[ns]")
    pod["temp_c"] = pd.to_numeric(pod["temp_c"], errors="coerce")
    pod["rh_pct"] = pd.to_numeric(pod["rh_pct"], errors="coerce")
    pod = pod.dropna(subset=["dt", "temp_c"]).sort_values("dt").reset_index(drop=True)

    merged = pd.merge_asof(
        pod,
        ref_5s,
        on="dt",
        direction="nearest",
        tolerance=pd.Timedelta("6s"),
    ).dropna(subset=["ref_temp_c"])
    return ref_5s, pod, merged


def format_time_axis(ax: plt.Axes, major_hours: int = 2) -> None:
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=major_hours))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d\n%H:%M"))
    ax.grid(True, alpha=0.28, linestyle="--")


def plot_metric_3panel(
    df: pd.DataFrame,
    device: str,
    metric: str,
    out_path: Path,
    params: dict | None = None,
) -> None:
    is_temp = metric == "temp"
    ref_col = "ref_temp_c" if is_temp else "ref_rh_pct"
    pod_col = "temp_c" if is_temp else "rh_pct"
    cal_col = "temp_cal" if is_temp else "rh_cal"
    unit = "°C" if is_temp else "%RH"
    title_kr = "온도 (°C)" if is_temp else "상대습도 (%RH)"
    ref_color = "#2563eb"
    pod_color = "#ea580c"
    cal_color = "#16a34a"

    fig, axes = plt.subplots(4, 1, figsize=(13, 11.5), dpi=160, sharex=True, gridspec_kw={"height_ratios": [1, 1, 1.35, 0.85]})

    y_min = min(df[ref_col].min(), df[pod_col].min()) - (3.0 if is_temp else 5.0)
    y_max = max(df[ref_col].max(), df[pod_col].max()) + (3.0 if is_temp else 5.0)

    # Panel 1: Chamber Ref Alone
    ax = axes[0]
    ax.plot(df["dt"], df[ref_col], color=ref_color, lw=1.6, label=f"챔버 기준 {title_kr}")
    ax.set_ylim(y_min, y_max)
    ax.set_ylabel(f"기준 ({unit})")
    ax.set_title(f"[{device}] {title_kr} — ① 챔버 기준 단독 / ② 보드 원본 단독 / ③ 겹쳐 비교 / ④ 편차", fontsize=12, fontweight="bold")
    ax.legend(loc="upper right", fontsize=9)
    format_time_axis(ax)

    # Panel 2: Pod Raw Alone
    ax = axes[1]
    ax.plot(df["dt"], df[pod_col], color=pod_color, lw=1.6, label=f"{device} 원본 (Raw)")
    ax.set_ylim(y_min, y_max)
    ax.set_ylabel(f"보드 ({unit})")
    ax.legend(loc="upper right", fontsize=9)
    format_time_axis(ax)

    # Panel 3: Overlay (Ref vs Raw vs Calibrated)
    ax = axes[2]
    ax.plot(df["dt"], df[ref_col], color=ref_color, lw=1.9, label="챔버 기준 (Reference)")
    ax.plot(df["dt"], df[pod_col], color=pod_color, lw=1.4, alpha=0.82, ls="--", label=f"{device} 원본 (Raw)")
    if cal_col in df.columns:
        ax.plot(df["dt"], df[cal_col], color=cal_color, lw=1.6, alpha=0.92, label=f"{device} 보정 후 (Calibrated)")
    ax.set_ylim(y_min, y_max)
    ax.set_ylabel(f"겹침 비교 ({unit})")
    ax.legend(loc="upper right", fontsize=9, ncol=3)
    format_time_axis(ax)

    # Panel 4: Difference (Pod - Ref & Cal - Ref)
    ax = axes[3]
    ax.axhline(0.0, color="#111827", lw=0.9, ls="--")
    ax.plot(df["dt"], df[pod_col] - df[ref_col], color=pod_color, lw=1.2, alpha=0.75, label=f"보정 전 오차 (Raw - Ref)")
    if cal_col in df.columns:
        ax.plot(df["dt"], df[cal_col] - df[ref_col], color=cal_color, lw=1.3, label="보정 후 잔차 (Cal - Ref)")
    ax.set_ylabel(f"편차 ({unit})")
    ax.set_xlabel("시각 (KST)")
    ax.legend(loc="upper right", fontsize=9, ncol=2)
    format_time_axis(ax)

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_full_overview(df: pd.DataFrame, device: str, out_path: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(13, 7.2), dpi=160, sharex=True)

    ax = axes[0]
    ax.plot(df["dt"], df["ref_temp_c"], color="#2563eb", lw=1.6, label="챔버 기준 온도 (°C)")
    ax.plot(df["dt"], df["temp_c"], color="#ea580c", lw=1.4, label=f"{device} 원본 온도 (°C)")
    if "temp_cal" in df.columns:
        ax.plot(df["dt"], df["temp_cal"], color="#16a34a", lw=1.4, alpha=0.9, label=f"{device} 보정 온도 (°C)")
    ax.axvline(pd.to_datetime("2026-11-28 08:12:00"), color="#6b7280", ls=":", lw=1.3)
    ax.text(pd.to_datetime("2026-11-28 08:40:00"), 6, "프로그램 종료 (08:12)\n챔버 팬 OFF → 무풍 발열 증가", fontsize=9, color="#374151", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d1d5db", alpha=0.9))
    ax.set_ylabel("온도 (°C)")
    ax.set_title(f"[{device}] 전체 37시간 챔버 기록 겹쳐 보기 (교정 12스텝 + 종료 후 무풍 구간)", fontsize=12, fontweight="bold")
    ax.legend(loc="upper right", fontsize=9, ncol=3)
    format_time_axis(ax, major_hours=4)

    ax = axes[1]
    ax.plot(df["dt"], df["ref_rh_pct"], color="#2563eb", lw=1.6, label="챔버 기준 습도 (%RH)")
    ax.plot(df["dt"], df["rh_pct"], color="#ea580c", lw=1.4, label=f"{device} 원본 습도 (%RH)")
    if "rh_cal" in df.columns:
        ax.plot(df["dt"], df["rh_cal"], color="#16a34a", lw=1.4, alpha=0.9, label=f"{device} 보정 습도 (%RH)")
    ax.axvline(pd.to_datetime("2026-11-28 08:12:00"), color="#6b7280", ls=":", lw=1.3)
    ax.set_ylabel("상대습도 (%RH)")
    ax.set_xlabel("시각 (KST)")
    ax.legend(loc="upper left", fontsize=9, ncol=3)
    format_time_axis(ax, major_hours=4)

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot separate & overlaid chamber vs pod time-series")
    parser.add_argument("--pod-csv", required=True)
    parser.add_argument("--chamber-csv", required=True)
    parser.add_argument("--device", required=True)
    parser.add_argument("--params-json", default=None)
    parser.add_argument("--active-start", default="2026-11-27 12:51:00")
    parser.add_argument("--active-end", default="2026-11-28 08:30:00")
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()

    configure_korean_font()
    _, _, merged = load_aligned(Path(args.chamber_csv), Path(args.pod_csv))

    params = None
    if args.params_json and Path(args.params_json).exists():
        params = json.loads(Path(args.params_json).read_text(encoding="utf-8"))
        a_t = params["temperature_calibration"]["a_T"]
        b_t = params["temperature_calibration"]["b_T"]
        a_rh = params["humidity_calibration"]["a_RH"]
        b_rh = params["humidity_calibration"]["b_RH"]
        merged["temp_cal"] = a_t * merged["temp_c"] + b_t
        merged["rh_psat"] = merged["rh_pct"] * (psat_kpa(merged["temp_c"]) / psat_kpa(merged["temp_cal"]))
        merged["rh_cal"] = np.clip(a_rh * merged["rh_psat"] + b_rh, 0.0, 100.0)

    out_dir = Path(args.out_dir) if args.out_dir else (Path("data/chamber_calibration") / args.device)
    out_dir.mkdir(parents=True, exist_ok=True)

    active = merged[(merged["dt"] >= pd.to_datetime(args.active_start)) & (merged["dt"] <= pd.to_datetime(args.active_end))].copy()
    p_temp = out_dir / f"{args.device}_temp_separate_and_overlay.png"
    p_rh = out_dir / f"{args.device}_rh_separate_and_overlay.png"
    p_full = out_dir / f"{args.device}_full_37h_overview.png"

    plot_metric_3panel(active, args.device, "temp", p_temp, params)
    plot_metric_3panel(active, args.device, "rh", p_rh, params)
    plot_full_overview(merged, args.device, p_full)

    print(f"[OK] Saved plots:\n  - {p_temp}\n  - {p_rh}\n  - {p_full}")


if __name__ == "__main__":
    main()
