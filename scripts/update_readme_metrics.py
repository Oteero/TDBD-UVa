#!/usr/bin/env python3
"""
update_readme_metrics.py
Lee los JSON reales generados por test_runner_sql.py (resultados_dml.json y resultados_ddl.json),
calcula métricas verificadas y actualiza de forma idempotente los bloques marcados en los README:
  - <!-- SQL-BADGES-START --> ... <!-- SQL-BADGES-END -->
  - <!-- SQL-REPORT-START --> ... <!-- SQL-REPORT-END -->
También escribe un resumen Markdown en GITHUB_STEP_SUMMARY si la variable de entorno está definida.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DML_RESULTS = REPO_ROOT / "tests" / "results" / "resultados_dml.json"
DEFAULT_DDL_RESULTS = REPO_ROOT / "tests" / "results" / "resultados_ddl.json"

BADGES_START = "<!-- SQL-BADGES-START -->"
BADGES_END = "<!-- SQL-BADGES-END -->"
REPORT_START = "<!-- SQL-REPORT-START -->"
REPORT_END = "<!-- SQL-REPORT-END -->"


def shield_encode(text: str) -> str:
    """Codifica texto para segmentos de URL de Shields.io."""
    escaped = text.replace("_", "__").replace("-", "--").replace(" ", "_")
    return quote(escaped, safe="_-")


def make_badge(alt: str, label: str, message: str, color: str, style: str = "flat-square") -> str:
    url = f"https://img.shields.io/badge/{shield_encode(label)}-{shield_encode(message)}-{color}?style={style}"
    return f"![{alt}]({url})"


def get_short_sha() -> str:
    env_sha = os.environ.get("GITHUB_SHA", "").strip()
    if env_sha:
        return env_sha[:7]
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        sha = proc.stdout.strip()
        if sha:
            return sha
    except Exception:
        pass
    return "local"


def compute_metrics(dml_data: list[dict], ddl_data: list[dict]) -> dict:
    dml_total = len(dml_data)
    dml_ok = sum(1 for item in dml_data if item.get("status") == "OK")

    alt_items = [item for item in dml_data if "alt_match" in item]
    alt_total = len(alt_items)
    alt_ok = sum(1 for item in alt_items if item.get("alt_match") is True)

    sessions: dict[str, dict] = {}
    for item in dml_data:
        sesion = item.get("sesion") or "Sin sesión"
        entry = sessions.setdefault(sesion, {"total": 0, "ok": 0, "alt_total": 0, "alt_ok": 0})
        entry["total"] += 1
        if item.get("status") == "OK":
            entry["ok"] += 1
        if "alt_match" in item:
            entry["alt_total"] += 1
            if item.get("alt_match") is True:
                entry["alt_ok"] += 1

    ddl_total = len(ddl_data)
    ddl_passed = sum(1 for exp in ddl_data if exp.get("passed") is True)
    total_stmts = 0
    total_expected_errors = 0
    total_unexpected_errors = 0
    suites: list[dict] = []

    for exp in ddl_data:
        stmts = exp.get("statements", [])
        n_stmts = len(stmts)
        n_expected = sum(1 for s in stmts if s.get("status") == "EXPECTED_ERROR_CAPTURED")
        n_unexpected = sum(1 for s in stmts if s.get("status") in ("ERROR", "UNEXPECTED_SUCCESS"))

        total_stmts += n_stmts
        total_expected_errors += n_expected
        total_unexpected_errors += n_unexpected

        suites.append({
            "id": exp.get("id", ""),
            "title": exp.get("title", ""),
            "passed": bool(exp.get("passed")) and n_unexpected == 0,
            "stmts": n_stmts,
            "expected_errors": n_expected,
            "unexpected_errors": n_unexpected,
        })

    return {
        "dml_total": dml_total,
        "dml_ok": dml_ok,
        "alt_total": alt_total,
        "alt_ok": alt_ok,
        "sessions": sessions,
        "ddl_total": ddl_total,
        "ddl_passed": ddl_passed,
        "total_stmts": total_stmts,
        "total_expected_errors": total_expected_errors,
        "total_unexpected_errors": total_unexpected_errors,
        "suites": suites,
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "commit_sha": get_short_sha(),
    }


def build_badges_block(metrics: dict) -> str:
    dml_pass = metrics["dml_total"] > 0 and metrics["dml_ok"] == metrics["dml_total"]
    alt_pass = metrics["alt_total"] > 0 and metrics["alt_ok"] == metrics["alt_total"]
    ddl_pass = (
        metrics["ddl_total"] > 0
        and metrics["ddl_passed"] == metrics["ddl_total"]
        and metrics["total_unexpected_errors"] == 0
    )

    badges = [
        make_badge(
            "DML SQLite3",
            "DML SQLite3",
            f"{metrics['dml_ok']}/{metrics['dml_total']} {'OK' if dml_pass else 'FAIL'}",
            "brightgreen" if dml_pass else "red",
        ),
        make_badge(
            "Equivalencias",
            "Equivalencias",
            f"{metrics['alt_ok']}/{metrics['alt_total']} alt_match",
            "brightgreen" if alt_pass else "red",
        ),
        make_badge(
            "Suites DDL",
            "Suites DDL",
            f"{metrics['ddl_passed']}/{metrics['ddl_total']} {'PASSED' if ddl_pass else 'FAILED'}",
            "brightgreen" if ddl_pass else "red",
        ),
        make_badge(
            "Sentencias SQL",
            "Sentencias SQL",
            f"{metrics['total_stmts']} ejecutadas",
            "blue",
        ),
    ]
    return "\n".join(badges)


def build_report_block(metrics: dict) -> str:
    dml_pass = metrics["dml_total"] > 0 and metrics["dml_ok"] == metrics["dml_total"]
    alt_pass = metrics["alt_total"] > 0 and metrics["alt_ok"] == metrics["alt_total"]
    ddl_pass = metrics["ddl_total"] > 0 and metrics["ddl_passed"] == metrics["ddl_total"]
    no_unexp = metrics["total_unexpected_errors"] == 0

    lines = [
        "| Categoría | Métrica | Resultado | Estado |",
        "| :--- | :--- | :---: | :---: |",
        (
            f"| **Consultas DML** | Ejecución en SQLite3 (`empleados.db`) | "
            f"`{metrics['dml_ok']} / {metrics['dml_total']}` | "
            f"{'✅ OK' if dml_pass else '❌ FAIL'} |"
        ),
        (
            f"| **Equivalencias SQL** | Validación `alt_sql` (`alt_match`) | "
            f"`{metrics['alt_ok']} / {metrics['alt_total']}` | "
            f"{'✅ 100%' if alt_pass else '❌ Desajuste'} |"
        ),
        (
            f"| **Suites DDL** | Experimentos de restricciones y triggers | "
            f"`{metrics['ddl_passed']} / {metrics['ddl_total']}` | "
            f"{'✅ PASSED' if ddl_pass else '❌ FAILED'} |"
        ),
        (
            f"| **Sentencias DDL** | Total ejecutado / esperados / inesperados | "
            f"`{metrics['total_stmts']}` / `{metrics['total_expected_errors']}` esperados / "
            f"`{metrics['total_unexpected_errors']}` inesperados | "
            f"{'✅ Sin errores' if no_unexp else '❌ Errores'} |"
        ),
        "",
        "<details>",
        "<summary>Ver desglose por sesión DML y suite DDL</summary>",
        "",
        "#### Desglose DML por sesión",
        "",
        "| Sesión | Consultas OK | Equivalencias (`alt_match`) | Estado |",
        "| :--- | :---: | :---: | :---: |",
    ]

    for sesion, sdata in metrics["sessions"].items():
        s_ok = sdata["ok"] == sdata["total"] and sdata["alt_ok"] == sdata["alt_total"]
        alt_str = f"`{sdata['alt_ok']} / {sdata['alt_total']}`" if sdata["alt_total"] > 0 else "—"
        lines.append(
            f"| {sesion} | `{sdata['ok']} / {sdata['total']}` | {alt_str} | "
            f"{'✅ OK' if s_ok else '❌ FAIL'} |"
        )

    lines.extend([
        "",
        "#### Desglose DDL por suite",
        "",
        "| Suite (`id`) | Descripción | Sentencias | Errores esperados | Inesperados | Estado |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ])

    for suite in metrics["suites"]:
        safe_title = str(suite["title"]).replace("|", "\\|")
        lines.append(
            f"| `{suite['id']}` | {safe_title} | `{suite['stmts']}` | "
            f"`{suite['expected_errors']}` | `{suite['unexpected_errors']}` | "
            f"{'✅ PASSED' if suite['passed'] else '❌ FAILED'} |"
        )

    lines.extend([
        "",
        "</details>",
        "",
        f"_Última validación automática: `{metrics['timestamp_utc']}` · Commit `{metrics['commit_sha']}`_",
    ])

    return "\n".join(lines)


def replace_marker_block(content: str, start_marker: str, end_marker: str, body: str) -> tuple[str, bool]:
    pattern = re.compile(
        rf"({re.escape(start_marker)})(.*?)({re.escape(end_marker)})",
        flags=re.DOTALL,
    )
    if not pattern.search(content):
        return content, False
    updated = pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", content, count=1)
    return updated, True


def update_file(path: Path, badges_block: str, report_block: str) -> None:
    if not path.exists():
        print(f"ERROR: Fichero destino no encontrado: {path}", file=sys.stderr)
        sys.exit(1)

    original = path.read_text(encoding="utf-8")
    updated, found_badges = replace_marker_block(original, BADGES_START, BADGES_END, badges_block)
    updated, found_report = replace_marker_block(updated, REPORT_START, REPORT_END, report_block)

    if not found_badges and not found_report:
        print(f"AVISO: No se encontraron marcadores SQL-* en {path}", file=sys.stderr)
        return

    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"Actualizado: {path}")
    else:
        print(f"Sin cambios: {path}")


def write_step_summary(report_block: str) -> None:
    summary_env = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not summary_env:
        return
    summary_path = Path(summary_env)
    summary_md = f"## 📊 Resultados SQLite3 (Bloque 7 — SQL)\n\n{report_block}\n"
    with summary_path.open("a", encoding="utf-8") as fh:
        fh.write(summary_md)
    print(f"Resumen escrito en GITHUB_STEP_SUMMARY ({summary_path})")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Actualiza métricas y badges SQL en ficheros Markdown de forma idempotente."
    )
    parser.add_argument(
        "--files",
        nargs="+",
        type=Path,
        required=True,
        help="Rutas de ficheros Markdown (ej. README.md) a actualizar.",
    )
    parser.add_argument(
        "--dml-results",
        type=Path,
        default=DEFAULT_DML_RESULTS,
        help="Ruta de resultados_dml.json (por defecto tests/results/resultados_dml.json).",
    )
    parser.add_argument(
        "--ddl-results",
        type=Path,
        default=DEFAULT_DDL_RESULTS,
        help="Ruta de resultados_ddl.json (por defecto tests/results/resultados_ddl.json).",
    )

    args = parser.parse_args()

    if not args.dml_results.exists():
        print(f"ERROR: No se encontró resultados DML: {args.dml_results}", file=sys.stderr)
        sys.exit(1)
    if not args.ddl_results.exists():
        print(f"ERROR: No se encontró resultados DDL: {args.ddl_results}", file=sys.stderr)
        sys.exit(1)

    dml_data = json.loads(args.dml_results.read_text(encoding="utf-8"))
    ddl_data = json.loads(args.ddl_results.read_text(encoding="utf-8"))

    metrics = compute_metrics(dml_data, ddl_data)
    badges_block = build_badges_block(metrics)
    report_block = build_report_block(metrics)

    for target_file in args.files:
        update_file(target_file, badges_block, report_block)

    write_step_summary(report_block)


if __name__ == "__main__":
    main()
