#!/usr/bin/env python3
"""
Merge Climatic Chamber raw reference CSV and all available CarrierBoard raw dump CSVs
into one unified time-aligned CSV (RAW DATA ONLY) up to a specified end timestamp (KST).
"""

import argparse
from pathlib import Path

import pandas as pd


def _read_csv_auto(path: Path) -> pd.DataFrame:
    for enc in ("utf-8-sig", "cp949", "euc-kr", "latin1"):
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception:
            continue
    raise RuntimeError(f"Failed to read CSV: {path}")


def latest_raw_csv(dev_dir: Path) -> Path | None:
    files = sorted(dev_dir.glob("chamber_raw_*.csv"))
    return files[-1] if files else None


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge chamber raw + board raw CSVs into one CSV")
    parser.add_argument("--chamber-csv", default="data/chamber_calibration/전북대_사과모형_온습도.csv")
    parser.add_argument("--data-root", default="data/chamber_calibration")
    parser.add_argument("--start-kst", default=None, help="시작 KST 시각 (미지정 시 챔버 시작 직후 자동 정렬)")
    parser.add_argument("--end-kst", default="2026-11-28 11:18:04", help="종료 KST 시각 (inclusive)")
    parser.add_argument("--freq-sec", type=int, default=5, help="통합 타임라인 간격(초, 기본 5초 / 1분 원하면 60)")
    parser.add_argument("--out-dir", default="data/chamber_calibration/merged_20261127_to_20261128_111804")
    parser.add_argument("--out-name", default="chamber_and_boards_merged_20261128_111804.csv")
    args = parser.parse_args()

    # 1. Load raw chamber reference CSV (1s, no smoothing/averaging)
    ref = _read_csv_auto(Path(args.chamber_csv))
    t_col = "Local Time" if "Local Time" in ref.columns else ref.columns[0]
    temp_col = "온도(기준)[℃]" if "온도(기준)[℃]" in ref.columns else ref.columns[1]
    rh_col = "습도(기준)[%]" if "습도(기준)[%]" in ref.columns else ref.columns[2]

    ref["dt"] = pd.to_datetime(ref[t_col]).astype("datetime64[ns]")
    ref_clean = (
        pd.DataFrame(
            {
                "dt": ref["dt"],
                "ref_temp_c": pd.to_numeric(ref[temp_col], errors="coerce"),
                "ref_rh_pct": pd.to_numeric(ref[rh_col], errors="coerce"),
            }
        )
        .dropna(subset=["dt", "ref_temp_c"])
        .sort_values("dt")
    )

    end_dt = pd.to_datetime(args.end_kst)
    if args.start_kst:
        start_dt = pd.to_datetime(args.start_kst)
    else:
        raw_start = ref_clean["dt"].iloc[0].ceil("s")
        rem = int((end_dt - raw_start).total_seconds()) % args.freq_sec
        start_dt = raw_start + pd.Timedelta(seconds=rem)

    grid = pd.DataFrame(
        {"dt": pd.date_range(start=start_dt, end=end_dt, freq=f"{args.freq_sec}s").astype("datetime64[ns]")}
    )

    # Exact nearest raw chamber measurement at each grid timestamp
    merged = pd.merge_asof(
        grid,
        ref_clean,
        on="dt",
        direction="nearest",
        tolerance=pd.Timedelta(seconds=max(2, args.freq_sec)),
    )

    # 2. Attach raw measurements from all available boards (carrier-c6-01 ~ 04)
    data_root = Path(args.data_root)
    attached_boards: list[str] = []
    for dev_dir in sorted(data_root.glob("carrier-c6-*")):
        if not dev_dir.is_dir():
            continue
        raw_csv = latest_raw_csv(dev_dir)
        if not raw_csv:
            continue

        dev_name = dev_dir.name
        prefix = dev_name.replace("carrier-", "").replace("-", "_")
        pod = _read_csv_auto(raw_csv)
        pod["dt"] = pd.to_datetime(pod["timestamp_kst"]).astype("datetime64[ns]")
        pod["temp_c"] = pd.to_numeric(pod["temp_c"], errors="coerce")
        pod["rh_pct"] = pd.to_numeric(pod["rh_pct"], errors="coerce")
        pod = pod.dropna(subset=["dt", "temp_c"]).sort_values("dt")
        pod = pod[(pod["dt"] >= start_dt - pd.Timedelta("30s")) & (pod["dt"] <= end_dt + pd.Timedelta("30s"))].copy()
        pod = pod.drop_duplicates(subset=["dt"], keep="last")

        pod_sub = pod[["dt", "temp_c", "rh_pct"]].rename(
            columns={
                "temp_c": f"{prefix}_temp_c",
                "rh_pct": f"{prefix}_rh_pct",
            }
        )
        merged = pd.merge_asof(
            merged,
            pod_sub.sort_values("dt"),
            on="dt",
            direction="nearest",
            tolerance=pd.Timedelta(seconds=max(6, args.freq_sec + 2)),
        )
        attached_boards.append(dev_name)

    merged.insert(0, "timestamp_kst", merged["dt"].dt.strftime("%Y-%m-%d %H:%M:%S"))
    merged.drop(columns=["dt"], inplace=True)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / args.out_name
    merged.to_csv(out_csv, index=False, encoding="utf-8-sig")

    print("=" * 70)
    print(f"[OK] 원본 통합 CSV 저장 완료: {out_csv}")
    print(f"  - 시각 범위   : {merged['timestamp_kst'].iloc[0]} ~ {merged['timestamp_kst'].iloc[-1]}")
    print(f"  - 총 행 수    : {len(merged):,} 행 ({args.freq_sec}초 간격)")
    print(f"  - 포함된 보드 : {', '.join(attached_boards)}")
    print(f"  - 컬럼 목록   : {', '.join(merged.columns)}")
    print("  - 컬럼별 결측 :", merged.isna().sum().to_dict())
    print("=" * 70)


if __name__ == "__main__":
    main()
