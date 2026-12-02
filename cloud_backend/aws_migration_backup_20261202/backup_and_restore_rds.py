"""
AWS RDS (lab225 + lab225_v2) 무손실 전체 백업 및 새 RDS 복원·검증 스크립트
- 백업: py backup_and_restore_rds.py backup
- 복원: py backup_and_restore_rds.py restore --host <NEW_RDS_ENDPOINT> [--user admin] [--password 12345678]
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, date, timedelta
from decimal import Decimal
import pymysql

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

DEFAULT_SRC_HOST = "labdb.cn26yq6q0mu6.ap-northeast-2.rds.amazonaws.com"
DEFAULT_PORT = 3306
DEFAULT_USER = "admin"
DEFAULT_PASS = "12345678"
TARGET_DBS = ["lab225", "lab225_v2"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(BASE_DIR, "backup_manifest.json")


def sql_literal(conn, val):
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, (int, float, Decimal)):
        return str(val)
    if isinstance(val, datetime):
        return conn.escape(val.strftime("%Y-%m-%d %H:%M:%S"))
    if isinstance(val, date):
        return conn.escape(val.strftime("%Y-%m-%d"))
    if isinstance(val, timedelta):
        total_sec = int(val.total_seconds())
        sign = "-" if total_sec < 0 else ""
        total_sec = abs(total_sec)
        h, rem = divmod(total_sec, 3600)
        m, s = divmod(rem, 60)
        return conn.escape(f"{sign}{h:02d}:{m:02d}:{s:02d}")
    if isinstance(val, (bytes, bytearray)):
        return "0x" + val.hex()
    return conn.escape(str(val))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_backup(host, port, user, password):
    print("=" * 64)
    print(f" [Step 1] AWS RDS 무손실 전체 백업 시작: {TARGET_DBS}")
    print(f"  - 원본 호스트: {host}:{port}")
    print(f"  - 저장 경로  : {BASE_DIR}")
    print("=" * 64)

    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        charset="utf8mb4",
        autocommit=True,
    )

    manifest = {
        "backup_created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_host": host,
        "databases": {},
    }

    try:
        with conn.cursor() as cur:
            cur.execute("SET SESSION sql_mode = ''")

            for db in TARGET_DBS:
                print(f"\n>>> 데이터베이스 `{db}` 백업 중...")
                cur.execute(f"USE `{db}`")
                cur.execute("SHOW FULL TABLES")
                all_entries = cur.fetchall()
                base_tables = [r[0] for r in all_entries if r[1] == "BASE TABLE"]
                views = [r[0] for r in all_entries if r[1] == "VIEW"]

                dump_filename = f"{db}_full_backup.sql"
                dump_path = os.path.join(BASE_DIR, dump_filename)

                db_info = {
                    "dump_file": dump_filename,
                    "tables": {},
                    "views": views,
                }

                with open(dump_path, "w", encoding="utf-8") as f:
                    f.write(f"-- ColdChain DigitalTwin Full Backup of `{db}`\n")
                    f.write(f"-- Source: {host}\n")
                    f.write(f"-- Created at: {manifest['backup_created_at']}\n")
                    f.write("SET NAMES utf8mb4;\n")
                    f.write("SET SESSION sql_mode = '';\n")
                    f.write("SET FOREIGN_KEY_CHECKS = 0;\n")
                    f.write(f"CREATE DATABASE IF NOT EXISTS `{db}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;\n")
                    f.write(f"USE `{db}`;\n\n")

                    for tbl in base_tables:
                        cur.execute(f"SHOW CREATE TABLE `{db}`.`{tbl}`")
                        create_sql = cur.fetchone()[1]
                        f.write(f"DROP TABLE IF EXISTS `{tbl}`;\n")
                        f.write(create_sql + ";\n\n")

                        cur.execute(f"SELECT * FROM `{db}`.`{tbl}`")
                        cols = [desc[0] for desc in cur.description]
                        col_list = ", ".join(f"`{c}`" for c in cols)

                        row_count = 0
                        batch = []
                        BATCH_SIZE = 500
                        while True:
                            rows = cur.fetchmany(BATCH_SIZE)
                            if not rows:
                                break
                            values_sql = []
                            for r in rows:
                                vals = ", ".join(sql_literal(conn, v) for v in r)
                                values_sql.append(f"({vals})")
                            f.write(f"INSERT INTO `{tbl}` ({col_list}) VALUES\n")
                            f.write(",\n".join(values_sql) + ";\n")
                            row_count += len(rows)

                        f.write("\n")
                        db_info["tables"][tbl] = row_count
                        print(f"  - {db}.{tbl}: {row_count:,} rows 백업 완료")

                    for v in views:
                        cur.execute(f"SHOW CREATE VIEW `{db}`.`{v}`")
                        create_view_sql = cur.fetchone()[1]
                        f.write(f"DROP VIEW IF EXISTS `{v}`;\n")
                        f.write(create_view_sql + ";\n\n")
                        print(f"  - [VIEW] {db}.{v} 백업 완료")

                    f.write("SET FOREIGN_KEY_CHECKS = 1;\n")

                db_info["size_bytes"] = os.path.getsize(dump_path)
                db_info["sha256"] = sha256_file(dump_path)
                manifest["databases"][db] = db_info
                print(
                    f"  => `{dump_filename}` 저장 완료 "
                    f"({db_info['size_bytes'] / (1024*1024):.2f} MB, SHA256={db_info['sha256'][:12]}...)"
                )

        with open(MANIFEST_PATH, "w", encoding="utf-8") as mf:
            json.dump(manifest, mf, indent=2, ensure_ascii=False)
        print(f"\n[완료] 매니페스트 저장: {MANIFEST_PATH}")
    finally:
        conn.close()


def run_restore(host, port, user, password):
    if not os.path.exists(MANIFEST_PATH):
        print(f"[오류] 매니페스트 파일이 없습니다: {MANIFEST_PATH}")
        sys.exit(1)

    with open(MANIFEST_PATH, "r", encoding="utf-8") as mf:
        manifest = json.load(mf)

    print("=" * 64)
    print(f" [Step 3] 새 AWS RDS 복원 및 무결성 검증 시작")
    print(f"  - 대상 호스트: {host}:{port}")
    print("=" * 64)

    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        charset="utf8mb4",
        autocommit=True,
    )

    all_ok = True
    try:
        with conn.cursor() as cur:
            cur.execute("SET SESSION sql_mode = ''")

            for db, db_info in manifest["databases"].items():
                dump_path = os.path.join(BASE_DIR, db_info["dump_file"])
                print(f"\n>>> `{db}` 복원 중 ({db_info['dump_file']})...")

                # Verify checksum before restore
                actual_sha = sha256_file(dump_path)
                if actual_sha != db_info["sha256"]:
                    raise RuntimeError(f"체크섬 불일치: {dump_path}")

                stmt_lines = []
                with open(dump_path, "r", encoding="utf-8") as f:
                    for line in f:
                        stripped = line.strip()
                        if not stripped or stripped.startswith("--"):
                            continue
                        stmt_lines.append(line)
                        if stripped.endswith(";"):
                            sql = "".join(stmt_lines).strip()
                            if sql:
                                cur.execute(sql)
                            stmt_lines = []

                # Verify row counts
                cur.execute(f"USE `{db}`")
                for tbl, expected_cnt in db_info["tables"].items():
                    cur.execute(f"SELECT COUNT(*) FROM `{db}`.`{tbl}`")
                    actual_cnt = cur.fetchone()[0]
                    status = "OK" if actual_cnt == expected_cnt else "MISMATCH"
                    if status != "OK":
                        all_ok = False
                    print(f"  - [{status}] {db}.{tbl}: 원본 {expected_cnt:,} vs 복원 {actual_cnt:,}")

        print("\n" + "=" * 64)
        if all_ok:
            print(" [성공] 모든 데이터베이스 및 테이블 행 수가 100% 일치합니다!")
        else:
            print(" [경고] 일부 테이블의 행 수가 일치하지 않습니다. 로그를 확인하세요.")
        print("=" * 64)
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["backup", "restore"])
    parser.add_argument("--host", default=DEFAULT_SRC_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--user", default=DEFAULT_USER)
    parser.add_argument("--password", default=DEFAULT_PASS)
    args = parser.parse_args()

    if args.action == "backup":
        run_backup(args.host, args.port, args.user, args.password)
    else:
        if args.host == DEFAULT_SRC_HOST:
            print("[안전 차단] 복원 대상 호스트(--host)에 새 RDS 엔드포인트를 지정해야 합니다.")
            sys.exit(1)
        run_restore(args.host, args.port, args.user, args.password)
