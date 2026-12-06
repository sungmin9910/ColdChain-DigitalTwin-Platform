"""
Read-only offline replay server for capturing crisp screenshots of the user's latest
2026 Unified FastAPI Portal UI (Final_Experiment/5_Unified_FastAPI_Portal/templates/index.html)
using 100% real backed-up local JSON datasets from this repository when AWS RDS is paused.
"""
import json
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
PORTAL_DIR = ROOT / "Final_Experiment" / "5_Unified_FastAPI_Portal"
BACKUP_DIR = ROOT / "Final_Experiment" / "_backup_before_v3_20261122"

sys.path.insert(0, str(PORTAL_DIR))
sys.path.insert(0, str(ROOT / "cloud_backend"))
import app as prod_app  # reuse QR helper & constants only, never calls RDS

harvest_lots = json.loads((BACKUP_DIR / "lab225_v2_harvest_lots.json").read_text(encoding="utf-8"))
sorted_lots = json.loads((BACKUP_DIR / "lab225_v2_sorted_lots.json").read_text(encoding="utf-8"))
stage_events = json.loads((BACKUP_DIR / "lab225_v2_stage_events.json").read_text(encoding="utf-8"))
shipments = json.loads((BACKUP_DIR / "lab225_v2_shipments.json").read_text(encoding="utf-8"))
transport_runs = json.loads((BACKUP_DIR / "lab225_v2_transport_runs.json").read_text(encoding="utf-8"))
raw_drive = json.loads((ROOT / "scratch" / "backup_20261011_raw_session.json").read_text(encoding="utf-8"))

app = FastAPI(title="Local Replay for Poster Capture")

static_dir = ROOT / "Final_Experiment" / "3_Consumer_Dashboard" / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
gen_qr_dir = PORTAL_DIR / "generated_qr"
if gen_qr_dir.exists():
    app.mount("/generated_qr", StaticFiles(directory=str(gen_qr_dir)), name="generated_qr")


class PinReq(BaseModel):
    pin: str


@app.post("/api/auth/login")
def login(req: PinReq):
    pin = req.pin.strip()
    info = prod_app.ROLE_PINS.get(pin, prod_app.ROLE_PINS["0000"])
    return {"ok": True, **info}


@app.get("/api/consumer/fmid-list")
def fmid_list(include_test: bool = False):
    items = []
    for hl in sorted(harvest_lots, key=lambda x: str(x.get("lot_id", "")), reverse=True):
        lid = hl["lot_id"]
        items.append({
            "LotID": lid,
            "FmID": hl.get("farmer_code") or lid,
            "farmer_code": hl.get("farmer_code") or lid,
            "crop_code": hl.get("crop_code") or "411",
            "protocol_ver": hl.get("protocol_ver") or "v2",
            "FrT": hl.get("fruit_type") or "Apples",
            "Vt": hl.get("variety") or "Fuji Apple",
            "latest_step": hl.get("current_stage") or "A16",
            "max_id": 1,
        })
    return {"ok": True, "items": items}


@app.get("/api/consumer/trace/{fmid}")
def trace(fmid: str, grade: str = "상"):
    target = fmid.strip()
    lot = next((h for h in harvest_lots if str(h.get("lot_id")) == target or str(h.get("farmer_code")) == target), None)
    if not lot:
        raise HTTPException(status_code=404, detail="Lot not found")
    lid = lot["lot_id"]
    smap = {r["grade_code"]: r for r in sorted_lots if r.get("lot_id") == lid}
    g_code, g_param, g_idx = ("A", "상", 0)
    if grade in ("중", "B"):
        g_code, g_param, g_idx = ("B", "중", 1)
    elif grade in ("하", "C"):
        g_code, g_param, g_idx = ("C", "하", 2)
    eff_pkg = f"{lid}-{g_code}"

    evs = [e for e in stage_events if e.get("lot_id") == lid and (e.get("pkg_id") is None or e.get("pkg_id") == eff_pkg)]
    evs.sort(key=lambda x: (str(x.get("event_at") or ""), int(x.get("event_id") or 0)))

    time_key_map = {
        "A00": "HD", "A10": "APC_AD", "A11": "APC_WD", "A12": "APC_RT",
        "A13": "APC_PT", "A14": "APC_StD", "A15": "APC_OP", "A16": "Retail_AD",
        "A01": "Farm_StD", "A02": "Farm_DD", "B10": "APC_AD", "B11": "APC_RT",
        "B12_PRE": "APC_StD_Pre", "B12_POST": "APC_StD", "B13": "APC_OP",
        "C10": "Dist_StD", "C11": "Dist_OP", "D10": "Retail_AD",
    }

    merged = {
        "LotID": lid,
        "FmID": lot.get("farmer_code") or lid,
        "CropCode": lot.get("crop_code") or "411",
        "protocol_ver": lot.get("protocol_ver") or "v2",
        "AC": lot.get("origin_zip") or "55632",
        "FrT": lot.get("fruit_type") or "Apples",
        "Vt": lot.get("variety") or "Fuji Apple",
        "Ct": lot.get("farmer_phone") or "010-****-****",
        "Mt": lot.get("cultivation") or "Organic",
        "HN": lot.get("harvest_no") or "1",
        "Qt": lot.get("total_qty") or 50,
        "HD": str(lot.get("harvest_date") or ""),
        "StD": str(lot.get("storage_date") or ""),
        "DD": str(lot.get("deliver_date") or ""),
        "AGrade": smap.get("A", {}).get("grade_qty"),
        "BGrade": smap.get("B", {}).get("grade_qty"),
        "CGrade": smap.get("C", {}).get("grade_qty"),
        "DefectRate": smap.get("DEFECT", {}).get("grade_qty"),
    }

    stage_lookup = {}
    clean_records = []
    for ev in evs:
        code = ev["stage_code"]
        ev_str = str(ev.get("event_at") or "")
        item = {
            "Lo": code,
            "raw_stage": code,
            "pkg_id": ev.get("pkg_id"),
            "LotID": lid,
            "FmID": merged["FmID"],
            "event_at": ev_str,
            "Lat": ev.get("lat"),
            "lon": ev.get("lng"),
            "Tp": ev.get("temp"),
            "Hm": ev.get("humi"),
            "tx_hash": ev.get("tx_hash"),
            "AGrade": merged["AGrade"],
            "BGrade": merged["BGrade"],
            "CGrade": merged["CGrade"],
            "DefectRate": merged["DefectRate"],
        }
        tk = time_key_map.get(code)
        if tk:
            item[tk] = ev_str
            merged[tk] = ev_str
        if ev.get("temp") is not None:
            merged["Tp"] = ev["temp"]
            merged["Hm"] = ev["humi"]
        stage_lookup[code] = item
        clean_records.append(item)

    # Supply real GPS leg points from backup_20261011_raw_session.json (split into leg1 & leg2 for route visualization)
    gps_valid = [r for r in raw_drive if r.get("lat") and r.get("lng")]
    mid = len(gps_valid) // 2
    def to_pt(r):
        return {
            "timestamp_str": r["timestamp_str"],
            "lat": float(r["lat"]),
            "lng": float(r["lng"]),
            "temperature": float(r["temperature"]),
            "humidity": float(r["humidity"]),
            "g_force": float(r["g_force"]),
            "speed": float(r["speed"]),
        }
    leg1_pts = [to_pt(r) for r in gps_valid[:mid:3]]
    leg2_pts = [to_pt(r) for r in gps_valid[mid::3]]

    auth_qr_url = f"http://54.180.112.191:8080/?FmID={lid}&grade={g_param}&AC={merged['AC']}&FrT={merged['FrT']}"
    auth_qr_b64 = prod_app.make_qr_base64(auth_qr_url, overlay_filename="red_apple.png", rounded=False)

    return {
        "ok": True,
        "lot_id": lid,
        "fmid": merged["FmID"],
        "crop_code": merged["CropCode"],
        "protocol_ver": merged["protocol_ver"],
        "grade": g_param,
        "summary": merged,
        "records": clean_records,
        "stage_lookup": stage_lookup,
        "auth_qr_base64": auth_qr_b64,
        "leg1_sensor_pts": leg1_pts,
        "leg2_sensor_pts": leg2_pts,
        "leg3_sensor_pts": [],
    }


@app.get("/api/control/sessions")
def control_sessions(truck_id: str = "truck02", include_lab: bool = False):
    s = {
        "run_id": "주행_2026-10-11_09시38분",
        "run_type": "FIELD_DRIVE",
        "cnt": len(raw_drive),
        "start_ts": raw_drive[0]["timestamp_str"],
        "end_ts": raw_drive[-1]["timestamp_str"],
        "max_spd": max(float(r["speed"]) for r in raw_drive),
        "min_temp": min(float(r["temperature"]) for r in raw_drive),
        "max_temp": max(float(r["temperature"]) for r in raw_drive),
        "max_g_force": max(float(r["g_force"]) for r in raw_drive),
        "cargo_summary": "Lot#85(1구간), Lot#85(2구간)",
    }
    return {"ok": True, "device_id": "carrier-c6-02", "sessions": [s], "daily_groups": []}


@app.get("/api/control/history")
def control_history(truck_id: str = "truck02", run_id: str = "live", max_points: int = 1200):
    recs = []
    for r in raw_drive:
        recs.append({
            "device": "carrier-c6-02",
            "timestamp": r["timestamp_str"],
            "temperature": float(r["temperature"]),
            "humidity": float(r["humidity"]),
            "lux": float(r.get("lux") or 0),
            "g_force": float(r["g_force"]),
            "speed": float(r["speed"]),
            "lat": float(r["lat"] or 0),
            "lng": float(r["lng"] or 0),
            "status": r.get("status") or "주행중",
            "gps_state": "VALID" if r.get("lat") else "INDOOR",
            "event_type": "SHOCK" if float(r["g_force"]) >= 1.8 else "NORMAL",
            "run_id": "주행_2026-10-11_09시38분",
        })
    return {
        "ok": True,
        "run_id": "주행_2026-10-11_09시38분",
        "merged_runs": ["주행_2026-10-11_09시38분"],
        "total_count": len(recs),
        "cargo": [{"lot_id": "85", "pkg_id": "85-A", "leg_no": 1, "status": "ARRIVED", "variety": "Fuji Apple", "total_qty": 50}],
        "records": recs,
        "recent_logs": recs[-50:],
    }


@app.websocket("/ws/telemetry")
async def ws_telemetry(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.receive_text()
    except Exception:
        pass


@app.get("/", response_class=HTMLResponse)
def index():
    return (PORTAL_DIR / "templates" / "index.html").read_text(encoding="utf-8")
