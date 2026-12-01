#!/usr/bin/env python3
"""
test_runner_sql.py
Test runner portable para SQL (Tema 7, Oracle SQL -> SQLite3).

Modos CLI:
  --dml: Ejecuta consultas DML desde tests/data/queries_dml.json sobre una copia
         temporal de tests/data/empleados.db (nunca altera el original en disco).
         Traduce dialecto Oracle -> SQLite al vuelo (MINUS->EXCEPT, NVL->COALESCE,
         SYSDATE, TO_DATE, TO_CHAR, ROWNUM, etc.) y guarda tests/results/resultados_dml.json.
  --ddl: Ejecuta experimentos DDL desde tests/data/tests_ddl.json en una BD aislada
         dentro de tempfile.TemporaryDirectory() que se limpia automáticamente.
         Verifica restricciones (PK, FK, CHECK, triggers, vistas) y guarda
         tests/results/resultados_ddl.json.
"""

import argparse
import json
import math
import re
import shutil
import sqlite3
import sys
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "tests" / "data"
RESULTS_DIR = REPO_ROOT / "tests" / "results"

MONTHS_MAP = {
    "JAN": "01", "FEB": "02", "MAR": "03", "APR": "04",
    "MAY": "05", "JUN": "06", "JUL": "07", "AUG": "08",
    "SEP": "09", "OCT": "10", "NOV": "11", "DEC": "12",
}

# --- Funciones auxiliares registradas en SQLite ---


def sqlite_trunc(val, decimals=0):
    if val is None:
        return None
    factor = 10 ** int(decimals)
    return math.trunc(val * factor) / factor if int(decimals) > 0 else math.trunc(val)


def sqlite_months_between(d1, d2):
    if not d1 or not d2:
        return None
    try:
        dt1 = datetime.strptime(str(d1)[:10], "%Y-%m-%d")
        dt2 = datetime.strptime(str(d2)[:10], "%Y-%m-%d")
        return round(
            (dt1.year - dt2.year) * 12 + (dt1.month - dt2.month) + (dt1.day - dt2.day) / 31.0,
            4,
        )
    except Exception:
        return None


def sqlite_add_months(d, n):
    if not d:
        return None
    try:
        dt = datetime.strptime(str(d)[:10], "%Y-%m-%d")
        month = dt.month - 1 + int(n)
        year = dt.year + month // 12
        month = month % 12 + 1
        day = min(dt.day, 28)
        return f"{year:04d}-{month:02d}-{day:02d}"
    except Exception:
        return None


def register_sqlite_helpers(conn: sqlite3.Connection) -> None:
    conn.create_function("TRUNC", 1, lambda v: sqlite_trunc(v, 0))
    conn.create_function("TRUNC", 2, sqlite_trunc)
    conn.create_function("MONTHS_BETWEEN", 2, sqlite_months_between)
    conn.create_function("ADD_MONTHS", 2, sqlite_add_months)


# --- Traductor de dialecto Oracle -> SQLite ---


def translate_oracle_to_sqlite(sql: str) -> str:
    translated = sql

    # 1. MINUS -> EXCEPT
    translated = re.sub(r"\bMINUS\b", "EXCEPT", translated, flags=re.IGNORECASE)

    # 2. NVL(expr1, expr2) -> COALESCE(expr1, expr2)
    translated = re.sub(r"\bNVL\s*\(", "COALESCE(", translated, flags=re.IGNORECASE)

    # 3. SYSDATE -> date('now')
    translated = re.sub(r"\bSYSDATE\b", "date('now')", translated, flags=re.IGNORECASE)

    # 4. TO_DATE('...', '...') -> 'YYYY-MM-DD'
    def replace_to_date(match):
        date_str = match.group(1).strip()
        m_mon = re.match(r"(\d{1,2})-([A-Za-z]{3})-(\d{2,4})", date_str)
        if m_mon:
            day = int(m_mon.group(1))
            mon = m_mon.group(2).upper()
            yr = int(m_mon.group(3))
            year = (2000 + yr if yr <= 25 else 1900 + yr) if yr < 100 else yr
            mon_num = MONTHS_MAP.get(mon, "01")
            return f"'{year:04d}-{mon_num}-{day:02d}'"
        m_iso = re.match(r"(\d{4})-(\d{2})-(\d{2})", date_str)
        if m_iso:
            return f"'{date_str}'"
        return f"'{date_str}'"

    translated = re.sub(
        r"TO_DATE\s*\(\s*'([^']+)'\s*,\s*'[^']+'\s*\)",
        replace_to_date,
        translated,
        flags=re.IGNORECASE,
    )

    # 5. Literales sueltos de fecha Oracle 'DD-MON-YY'
    def replace_oracle_literal_date(match):
        day = int(match.group(1))
        mon = match.group(2).upper()
        yr = int(match.group(3))
        if mon in MONTHS_MAP:
            year = 2000 + yr if yr <= 25 else 1900 + yr
            mon_num = MONTHS_MAP[mon]
            return f"'{year:04d}-{mon_num}-{day:02d}'"
        return match.group(0)

    translated = re.sub(r"'(\d{1,2})-([A-Za-z]{3})-(\d{2})'", replace_oracle_literal_date, translated)

    # 6. TO_CHAR(col, 'YYYY') -> strftime('%Y', col)
    def replace_to_char(match):
        col = match.group(1).strip()
        fmt = match.group(2).strip().upper()
        if fmt == "YYYY":
            return f"strftime('%Y', {col})"
        if fmt == "MM":
            return f"strftime('%m', {col})"
        if fmt == "DD":
            return f"strftime('%d', {col})"
        if "YYYY" in fmt:
            return f"strftime('%Y-%m-%d', {col})"
        return f"CAST({col} AS TEXT)"

    translated = re.sub(
        r"TO_CHAR\s*\(\s*([^,]+)\s*,\s*'([^']+)'\s*\)",
        replace_to_char,
        translated,
        flags=re.IGNORECASE,
    )

    # 7. ROWNUM <= N -> LIMIT N
    m_rownum = re.search(r"WHERE\s+ROWNUM\s*<=\s*(\d+)", translated, flags=re.IGNORECASE)
    if m_rownum:
        limit_val = m_rownum.group(1)
        translated = re.sub(r"WHERE\s+ROWNUM\s*<=\s*\d+", "", translated, flags=re.IGNORECASE)
        translated = f"{translated.rstrip(';')} LIMIT {limit_val};"

    return translated


def run_dml_tests(queries_path: Path, db_path: Path, out_path: Path) -> bool:
    if not db_path.exists():
        print(f"ERROR: Base de datos no encontrada: {db_path}", file=sys.stderr)
        return False

    if not queries_path.exists():
        print(f"ERROR: Fichero de consultas DML no encontrado: {queries_path}", file=sys.stderr)
        return False

    queries_data = json.loads(queries_path.read_text(encoding="utf-8"))
    results = []
    all_passed = True

    print(f"=== Ejecutando {len(queries_data)} consultas DML en copia temporal de {db_path.name} ===")

    with tempfile.TemporaryDirectory(prefix="tdbd_dml_") as tmpdir:
        tmp_db = Path(tmpdir) / db_path.name
        shutil.copy2(db_path, tmp_db)

        conn = sqlite3.connect(str(tmp_db))
        try:
            register_sqlite_helpers(conn)
            cur = conn.cursor()

            for item in queries_data:
                q_id = item.get("id")
                sesion = item.get("sesion")
                raw_sql = item.get("sql", "").strip()
                raw_alt_sql = item.get("alt_sql", "").strip() if item.get("alt_sql") else None

                translated_sql = translate_oracle_to_sqlite(raw_sql)
                res_entry = {
                    "id": q_id,
                    "sesion": sesion,
                    "translated_sql": translated_sql,
                }

                try:
                    cur.execute(translated_sql)
                    rows = cur.fetchall()
                    res_entry["status"] = "OK"
                    res_entry["num_rows"] = len(rows)
                    res_entry["sample_rows"] = [
                        [str(v) if v is not None else None for v in r] for r in rows[:8]
                    ]

                    if raw_alt_sql:
                        translated_alt = translate_oracle_to_sqlite(raw_alt_sql)
                        res_entry["translated_alt_sql"] = translated_alt
                        cur.execute(translated_alt)
                        alt_rows = cur.fetchall()
                        norm_rows = [tuple(r) for r in rows]
                        norm_alt = [tuple(r) for r in alt_rows]
                        alt_match = Counter(norm_rows) == Counter(norm_alt)
                        res_entry["alt_match"] = alt_match
                        res_entry["alt_num_rows"] = len(alt_rows)
                        if not alt_match:
                            all_passed = False

                except Exception as e:
                    res_entry["status"] = "ERROR"
                    res_entry["error"] = str(e)
                    all_passed = False

                results.append(res_entry)
                status_flag = "OK" if res_entry["status"] == "OK" else "FAIL"
                alt_flag = f" [AltMatch: {res_entry.get('alt_match')}]" if "alt_match" in res_entry else ""
                print(f"  Consulta {q_id} ({sesion}): {status_flag} ({res_entry.get('num_rows', 0)} filas){alt_flag}")
        finally:
            conn.close()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Resultados DML guardados en {out_path}")
    return all_passed


def run_ddl_tests(tests_path: Path, out_path: Path) -> bool:
    if not tests_path.exists():
        print(f"ERROR: Fichero de experimentos DDL no encontrado: {tests_path}", file=sys.stderr)
        return False

    tests_data = json.loads(tests_path.read_text(encoding="utf-8"))
    results = []
    all_passed = True

    print(f"=== Ejecutando {len(tests_data)} experimentos DDL en BD temporal aislada ===")

    with tempfile.TemporaryDirectory(prefix="tdbd_ddl_") as tmpdir:
        tmp_db = Path(tmpdir) / "ddl_tests.db"

        for exp in tests_data:
            exp_id = exp.get("id")
            title = exp.get("title", "")
            statements = exp.get("statements", [])

            if tmp_db.exists():
                tmp_db.unlink()

            conn = sqlite3.connect(str(tmp_db))
            exp_passed = True
            stmt_results = []

            try:
                conn.execute("PRAGMA foreign_keys = ON;")
                cur = conn.cursor()

                for idx, stmt_info in enumerate(statements):
                    if isinstance(stmt_info, str):
                        sql = stmt_info.strip()
                        expect_error = False
                    else:
                        sql = stmt_info.get("sql", "").strip()
                        expect_error = stmt_info.get("expect_error", False)

                    upper_sql = sql.upper()
                    if upper_sql in ("COMMIT", "COMMIT;"):
                        try:
                            conn.commit()
                            stmt_results.append({"step": idx + 1, "sql": sql, "status": "OK", "action": "COMMIT"})
                        except Exception as e:
                            stmt_results.append({"step": idx + 1, "sql": sql, "status": "ERROR", "error": str(e)})
                            exp_passed = False
                        continue

                    if upper_sql in ("ROLLBACK", "ROLLBACK;"):
                        try:
                            conn.rollback()
                            stmt_results.append({"step": idx + 1, "sql": sql, "status": "OK", "action": "ROLLBACK"})
                        except Exception as e:
                            stmt_results.append({"step": idx + 1, "sql": sql, "status": "ERROR", "error": str(e)})
                            exp_passed = False
                        continue

                    try:
                        cur.execute(sql)
                        if expect_error:
                            exp_passed = False
                            stmt_results.append({
                                "step": idx + 1,
                                "sql": sql,
                                "status": "UNEXPECTED_SUCCESS",
                                "error": "Se esperaba un error de restricción pero la sentencia tuvo éxito.",
                            })
                        else:
                            stmt_results.append({"step": idx + 1, "sql": sql, "status": "OK"})
                    except sqlite3.Error as e:
                        if expect_error:
                            stmt_results.append({
                                "step": idx + 1,
                                "sql": sql,
                                "status": "EXPECTED_ERROR_CAPTURED",
                                "error_message": str(e),
                            })
                        else:
                            exp_passed = False
                            stmt_results.append({
                                "step": idx + 1,
                                "sql": sql,
                                "status": "ERROR",
                                "error_message": str(e),
                            })
            finally:
                conn.close()

            if not exp_passed or any(
                s.get("status") in ("ERROR", "UNEXPECTED_SUCCESS") for s in stmt_results
            ):
                exp_passed = False
                all_passed = False

            results.append({
                "id": exp_id,
                "title": title,
                "passed": exp_passed,
                "statements": stmt_results,
            })
            print(f"  Experimento DDL {exp_id} ('{title}'): {'PASSED' if exp_passed else 'FAILED'}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Resultados DDL guardados en {out_path}")
    return all_passed


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Test runner SQL portable para consultas DML y experimentos DDL."
    )
    parser.add_argument(
        "--dml",
        action="store_true",
        help="Ejecuta consultas DML sobre una copia temporal de empleados.db",
    )
    parser.add_argument(
        "--ddl",
        action="store_true",
        help="Ejecuta experimentos DDL en una base de datos temporal aislada",
    )
    parser.add_argument(
        "--queries-file",
        type=Path,
        default=DATA_DIR / "queries_dml.json",
        help="Ruta de queries_dml.json (por defecto tests/data/queries_dml.json)",
    )
    parser.add_argument(
        "--ddl-file",
        type=Path,
        default=DATA_DIR / "tests_ddl.json",
        help="Ruta de tests_ddl.json (por defecto tests/data/tests_ddl.json)",
    )
    parser.add_argument(
        "--db-file",
        type=Path,
        default=DATA_DIR / "empleados.db",
        help="Ruta de empleados.db (por defecto tests/data/empleados.db)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=RESULTS_DIR,
        help="Directorio de salida para resultados JSON (por defecto tests/results)",
    )

    args = parser.parse_args()

    if not args.dml and not args.ddl:
        parser.print_help()
        sys.exit(0)

    overall_ok = True

    if args.dml:
        dml_ok = run_dml_tests(args.queries_file, args.db_file, args.out_dir / "resultados_dml.json")
        overall_ok = overall_ok and dml_ok

    if args.ddl:
        ddl_ok = run_ddl_tests(args.ddl_file, args.out_dir / "resultados_ddl.json")
        overall_ok = overall_ok and ddl_ok

    sys.exit(0 if overall_ok else 1)


if __name__ == "__main__":
    main()
