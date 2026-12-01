<div align="center">

# 🗄️ TDBD-UVa — Tecnología y Diseño de Bases de Datos

**Apuntes completos, boletines y exámenes resueltos, y laboratorio práctico de Oracle SQL**  
*Grado en Ingeniería Informática · Universidad de Valladolid (UVa) · Prof. Mercedes Martínez*

[Arquitectura](#-arquitectura-del-repositorio) · [Ramas y PDFs](#-distribución-de-ramas-y-descargas) · [Panel CI](#-panel-de-validación-automática-bloque-7--sql) · [Uso local](#-uso-local-y-recompilación)

<br/>

[![SQL Tests & Metrics](https://github.com/Oteero/TDBD-UVa/actions/workflows/sql-tests.yml/badge.svg?branch=laboratorio-sql)](https://github.com/Oteero/TDBD-UVa/actions/workflows/sql-tests.yml)
<!-- SQL-BADGES-START -->
![DML SQLite3](https://img.shields.io/badge/DML_SQLite3-43%2F43_OK-brightgreen?style=flat-square)
![Equivalencias](https://img.shields.io/badge/Equivalencias-13%2F13_alt__match-brightgreen?style=flat-square)
![Suites DDL](https://img.shields.io/badge/Suites_DDL-6%2F6_PASSED-brightgreen?style=flat-square)
![Sentencias SQL](https://img.shields.io/badge/Sentencias_SQL-128_ejecutadas-blue?style=flat-square)
<!-- SQL-BADGES-END -->

![LaTeX Tectonic](https://img.shields.io/badge/LaTeX-Tectonic_0.17.0-008080?style=flat-square&logo=latex&logoColor=white)
![Oracle SQL](https://img.shields.io/badge/Oracle_SQL-11g%2F19c-F80000?style=flat-square&logo=oracle&logoColor=white)
![SQLite3](https://img.shields.io/badge/SQLite3-Verificado-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![278 Páginas Totales](https://img.shields.io/badge/Extensión_Total-278_páginas-6f42c1?style=flat-square)

</div>

---

> [!TIP]
> **Diseño modular en ramas huérfanas (`--orphan`):** Cada bloque de la asignatura vive en una rama independiente sin historial compartido. Así puedes descargar un PDF concreto desde GitHub o clonar exclusivamente la rama que necesites con `--single-branch`, manteniendo árboles de trabajo limpios y ligeros.

---

## 🏗️ Arquitectura del repositorio

El repositorio separa la portada y coordinación global (`main`) de los tres proyectos LaTeX compilables (`apuntes-teoria`, `ejercicios-resueltos` y `laboratorio-sql`). Además, el flujo automático de **GitHub Actions** (`sql-tests.yml`) ejecuta la batería de pruebas SQLite3 en cada cambio sobre `laboratorio-sql` y sincroniza las métricas y badges tanto en `laboratorio-sql` como en esta portada (`main`).

```mermaid
flowchart LR
    M["main (Portada y Panel Global)"]
    T["apuntes-teoria (Temas 1-8, 84 págs.)"]
    E["ejercicios-resueltos (Boletines T3-T8, 123 págs.)"]
    L["laboratorio-sql (Guía Oracle SQL T7, 71 págs.)"]
    CI["GitHub Actions (sql-tests.yml)"]
    DB["Suite SQLite3 (43 DML + 6 DDL)"]

    M --> T
    M --> E
    M --> L
    L -->|"Push / PR / Dispatch"| CI
    CI -->|"test_runner_sql.py"| DB
    DB -->|"update_readme_metrics.py"| L
    DB -->|"Sincronización automática"| M
```

---

## 📚 Distribución de ramas y descargas

| Rama | Contenido | PDF Compilado | Extensión | Enfoque |
| :--- | :--- | :---: | :---: | :--- |
| [`main`](https://github.com/Oteero/TDBD-UVa/tree/main) | Portada, mapa del repositorio, workflow CI y panel de métricas | — | Portada | Punto de entrada y sincronización de resultados |
| [`apuntes-teoria`](https://github.com/Oteero/TDBD-UVa/tree/apuntes-teoria) | Temario completo (Temas 1–8) en LaTeX con diagramas TikZ | [Apuntes_Completos_TDBD.pdf](https://github.com/Oteero/TDBD-UVa/blob/apuntes-teoria/Apuntes_Completos_TDBD.pdf) | **84 págs.** | Síntesis teórica rigurosa, arquitectura SGBD, E/R–UML, relacional, álgebra, SQL y normalización |
| [`ejercicios-resueltos`](https://github.com/Oteero/TDBD-UVa/tree/ejercicios-resueltos) | 28/28 boletines y exámenes resueltos (Temas 3–8) + verificador T8 | [Ejercicios_Resueltos_TDBD.pdf](https://github.com/Oteero/TDBD-UVa/blob/ejercicios-resueltos/Ejercicios_Resueltos_TDBD.pdf) | **123 págs.** | Casos E/R (incluido SEMINCI), álgebra relacional, DML/DDL y 14 esquemas de normalización verificados |
| [`laboratorio-sql`](https://github.com/Oteero/TDBD-UVa/tree/laboratorio-sql) | Guía práctica de Oracle SQL (Tema 7), chuleta de examen y suite CI | [Apuntes_Practicos_SQL_TDBD.pdf](https://github.com/Oteero/TDBD-UVa/blob/laboratorio-sql/Apuntes_Practicos_SQL_TDBD.pdf) | **71 págs.** | Esquema `EMPLEADOS`, sesiones DML/DDL, triggers PL/SQL y validación reproducible en SQLite3 |

---

## 🧪 Panel de validación automática (Bloque 7 — SQL)

Todas las consultas DML sobre la base de datos `EMPLEADOS` (47 filas cargadas sin violaciones de integridad referencial en `PRAGMA foreign_key_check`) y los experimentos DDL/triggers del Tema 7 se validan automáticamente en SQLite3 mediante [`scripts/test_runner_sql.py`](https://github.com/Oteero/TDBD-UVa/blob/laboratorio-sql/scripts/test_runner_sql.py) y el workflow [`sql-tests.yml`](https://github.com/Oteero/TDBD-UVa/blob/main/.github/workflows/sql-tests.yml).

<!-- SQL-REPORT-START -->
| Categoría | Métrica | Resultado | Estado |
| :--- | :--- | :---: | :---: |
| **Consultas DML** | Ejecución en SQLite3 (`empleados.db`) | `43 / 43` | ✅ OK |
| **Equivalencias SQL** | Validación `alt_sql` (`alt_match`) | `13 / 13` | ✅ 100% |
| **Suites DDL** | Experimentos de restricciones y triggers | `6 / 6` | ✅ PASSED |
| **Sentencias DDL** | Total ejecutado / esperados / inesperados | `128` / `19` esperados / `0` inesperados | ✅ Sin errores |

<details>
<summary>Ver desglose por sesión DML y suite DDL</summary>

#### Desglose DML por sesión

| Sesión | Consultas OK | Equivalencias (`alt_match`) | Estado |
| :--- | :---: | :---: | :---: |
| Sesion 1 | `8 / 8` | — | ✅ OK |
| Sesion 2 | `12 / 12` | `6 / 6` | ✅ OK |
| Sesion 3 (Prep) | `2 / 2` | — | ✅ OK |
| Sesion 3 | `14 / 14` | `2 / 2` | ✅ OK |
| Sesion 3 (Cleanup) | `2 / 2` | — | ✅ OK |
| Sesion 4 | `5 / 5` | `5 / 5` | ✅ OK |

#### Desglose DDL por suite

| Suite (`id`) | Descripción | Sentencias | Errores esperados | Inesperados | Estado |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `ej1_tablas_pk_fk_y_orden` | Ej1 pasos 1-6: sin restricciones vs PK/FK, orden de insercion y errores UPDATE/DELETE | `29` | `7` | `0` | ✅ PASSED |
| `ej1_cascade_setnull_y_check` | Ej1 pasos 7-9: ON DELETE CASCADE, ON UPDATE CASCADE, ON DELETE SET NULL y CHECK | `17` | `3` | `0` | ✅ PASSED |
| `ej1_transacciones_vistas_trigger` | Ej1 pasos 10-18: COMMIT/ROLLBACK, vista EMP_DEP1, errata y trigger INSTEAD OF | `16` | `1` | `0` | ✅ PASSED |
| `ej3_vistas_y_bailarines` | Ej3: vista agrupada RESUMEN_DEPTO (Elmasri 8.19) y trigger BAILARINES/PAREJAS | `20` | `3` | `0` | ✅ PASSED |
| `ej4_triggers_despachos_cuenta_premios` | Ej4: salario minimo, DESPACHOS_SIN_EQUIPO, Tcuenta corregido y PREMIO | `29` | `5` | `0` | ✅ PASSED |
| `scripts_intref_y_act_jefe` | Scripts intref + triggerDDL: FK diferida, carga circular, act_jefe y emulacion ON UPDATE CASCADE | `17` | `0` | `0` | ✅ PASSED |

</details>

_Última validación automática: `2026-12-01 20:46 UTC` · Commit `9557fc4`_
<!-- SQL-REPORT-END -->

---

## 💻 Uso local y recompilación

<details>
<summary>Desplegar instrucciones para clonar una rama, recompilar con Tectonic o ejecutar los verificadores Python</summary>

### 1. Clonar una sola rama (`--single-branch`)

Sustituye `<rama>` por `apuntes-teoria`, `ejercicios-resueltos` o `laboratorio-sql`:

```bash
git clone --single-branch --branch <rama> https://github.com/Oteero/TDBD-UVa.git
cd TDBD-UVa
```

### 2. Recompilar los apuntes LaTeX con Tectonic

Los tres proyectos están configurados con `iftex` + `babel` (`spanish`) + `tikz` para compilar de forma reproducible con **Tectonic 0.17.0** (motor XeTeX con múltiples pasadas automáticas):

```bash
tectonic --keep-logs main.tex
```

### 3. Ejecutar los verificadores deterministas en Python 3.13

- **En la rama `laboratorio-sql` (tests DML y DDL en SQLite3):**

```bash
python scripts/test_runner_sql.py --dml
python scripts/test_runner_sql.py --ddl
```

- **En la rama `ejercicios-resueltos` (verificación de 14 esquemas de normalización del Tema 8):**

```bash
mkdir -p _cache_ejercicios
python scripts/verify_normalizacion.py
```

*(En PowerShell: `New-Item -ItemType Directory -Force _cache_ejercicios | Out-Null; python scripts/verify_normalizacion.py`)*

</details>
