<div align="center">

# 🧪 Laboratorio Práctico de SQL — Tema 7 (Oracle SQL & CI SQLite3)

**Tecnología y Diseño de Bases de Datos · Grado en Ingeniería Informática · Universidad de Valladolid (UVa)**  
*Prof. Mercedes Martínez*

[← Volver a `main`](https://github.com/Oteero/TDBD-UVa/tree/main) · [📥 Ver / Descargar PDF (`Apuntes_Practicos_SQL_TDBD.pdf`)](https://github.com/Oteero/TDBD-UVa/blob/laboratorio-sql/Apuntes_Practicos_SQL_TDBD.pdf)

<br/>

![Rama](https://img.shields.io/badge/Rama-laboratorio--sql-1f6feb?style=flat-square)
[![SQL Tests & Metrics](https://github.com/Oteero/TDBD-UVa/actions/workflows/sql-tests.yml/badge.svg?branch=laboratorio-sql)](https://github.com/Oteero/TDBD-UVa/actions/workflows/sql-tests.yml)
<!-- SQL-BADGES-START -->
![DML SQLite3](https://img.shields.io/badge/DML_SQLite3-43%2F43_OK-brightgreen?style=flat-square)
![Equivalencias](https://img.shields.io/badge/Equivalencias-13%2F13_alt__match-brightgreen?style=flat-square)
![Suites DDL](https://img.shields.io/badge/Suites_DDL-6%2F6_PASSED-brightgreen?style=flat-square)
![Sentencias SQL](https://img.shields.io/badge/Sentencias_SQL-128_ejecutadas-blue?style=flat-square)
<!-- SQL-BADGES-END -->

![Páginas](https://img.shields.io/badge/Extensión-71_páginas-6f42c1?style=flat-square)
![Oracle SQL](https://img.shields.io/badge/Oracle_SQL-11g%2F19c-F80000?style=flat-square&logo=oracle&logoColor=white)
![SQLite3](https://img.shields.io/badge/SQLite3-Verificado-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Tectonic](https://img.shields.io/badge/LaTeX-Tectonic_0.17.0-008080?style=flat-square&logo=latex&logoColor=white)

</div>

---

> [!NOTE]
> Guía práctica exhaustiva del **Tema 7** (**71 páginas**, `506 214 bytes`, **0 errores** de compilación). Todo el código impreso en el PDF está redactado en **Oracle SQL / PL/SQL 11g/19c puro**, y todas las consultas DML y experimentos DDL se verifican de forma reproducible en **SQLite3** mediante GitHub Actions.

---

## 📥 Documento compilado

- **Archivo:** [`Apuntes_Practicos_SQL_TDBD.pdf`](https://github.com/Oteero/TDBD-UVa/blob/laboratorio-sql/Apuntes_Practicos_SQL_TDBD.pdf)
- **Extensión verificada:** `71` páginas (`506 214` bytes)
- **Calidad tipográfica:** Compilado con **Tectonic 0.17.0** (0 errores, 0 referencias indefinidas, máximo `Overfull \hbox` = `9,14 pt`)

---

## ⚙️ Arquitectura de pruebas Oracle SQL ↔ SQLite3

Para comprobar determinísticamente que cada consulta y restricción del temario funciona sobre datos reales sin alterar el repositorio:

- **`tests/data/empleados.db`**: Base de datos SQLite3 cargada a partir de `c.base.sql` e `i-todo.sql` con **47 filas** (`empleados`: 9, `departamentos`: 3, `localizaciones`: 5, `proyectos`: 6, `trabajar`: 17, `familiares`: 7) y `0` violaciones en `PRAGMA foreign_key_check`.
- **`tests/data/queries_dml.json`**: 43 entradas DML (39 consultas de las Sesiones 1–4 + 2 `INSERT` de preparación y 2 `DELETE` de limpieza en Sesión 3), incluyendo **13 consultas alternativas** (`alt_sql`) para comprobar equivalencias exactas (por ejemplo, doble `NOT EXISTS` vs `GROUP BY ... HAVING COUNT`).
- **`tests/data/tests_ddl.json`**: 6 suites DDL con **128 sentencias** que validan claves primarias/foráneas, `ON DELETE CASCADE`/`SET NULL`, `CHECK`, transacciones (`COMMIT`/`ROLLBACK`), vistas y disparadores (`INSTEAD OF`, `BEFORE INSERT`, `AFTER UPDATE`), capturando **19 errores esperados** de integridad.
- **`scripts/test_runner_sql.py`**: Ejecuta las pruebas DML sobre una copia temporal de `empleados.db` dentro de `tempfile.TemporaryDirectory()` (manteniendo intacta la BD del repositorio) y las suites DDL en una base efímera temporal. Traduce al vuelo constructos de Oracle a SQLite3 (`MINUS` → `EXCEPT`, `NVL` → `COALESCE`, `TO_DATE`/`TO_CHAR`, `SYSDATE`, `TRUNC`/`MONTHS_BETWEEN`) y devuelve código de salida `1` si falla cualquier consulta, equivalencia `alt_match` o suite DDL.
- **`scripts/update_readme_metrics.py`** + **`.github/workflows/sql-tests.yml`**: En cada `push` o `pull_request` sobre `laboratorio-sql` (o `workflow_dispatch`), GitHub Actions ejecuta `--dml` y `--ddl`, regenera los bloques dinámicos de `README.md` y sincroniza automáticamente los resultados con la portada en `main`.

---

## 📑 Guía de las 6 secciones LaTeX

| Sección | Archivo fuente | Contenidos cubiertos |
| :---: | :--- | :--- |
| **1** | [`secciones/01_entorno_y_esquema.tex`](secciones/01_entorno_y_esquema.tex) | **Entorno Oracle y Esquema de la BD `EMPLEADOS`** — Uso práctico de SQL*Plus, consulta del diccionario de datos y esquema relacional completo (con diagrama TikZ) |
| **2** | [`secciones/02_guia_ddl.tex`](secciones/02_guia_ddl.tex) | **Definición de Datos, Restricciones, Vistas y Disparadores en Oracle** — Tipos de datos, `CREATE`/`ALTER`/`DROP TABLE`, restricciones, `COMMIT`/`ROLLBACK`/`SAVEPOINT`, vistas e índices, `GRANT`/`REVOKE` y PL/SQL + *triggers* |
| **3** | [`secciones/03_guia_dml.tex`](secciones/03_guia_dml.tex) | **Manipulación y Consulta de Datos (SQL DML)** — `SELECT`/`DISTINCT`, filtros `WHERE` y lógica trivaluada `NULL`, *joins*, `GROUP BY`/`HAVING`, subconsultas, operaciones conjuntistas, patrón de división (cociente) y `INSERT`/`UPDATE`/`DELETE` |
| **4** | [`secciones/04_ejercicios_dml.tex`](secciones/04_ejercicios_dml.tex) | **Ejercicios DML Resueltos y Verificados (`EMPLEADOS`)** — Sesiones 1 a 4 (consultas sobre una tabla, anidadas y conjuntos, varias tablas y agrupaciones, cocientes y combinadas) |
| **5** | [`secciones/05_ejercicios_ddl.tex`](secciones/05_ejercicios_ddl.tex) | **Ejercicios DDL, Vistas, Permisos y Triggers en Oracle** — `ej1SQLDDL`–`ej4SQLDDL` y análisis de los scripts `intref` y `triggerDDL` (incluyendo tabla mutante `ORA-04091` y emulación de `ON UPDATE CASCADE`) |
| **6** | [`secciones/06_chuleta_examen_oracle.tex`](secciones/06_chuleta_examen_oracle.tex) | **Guía Rápida y Chuleta de Examen (Oracle SQL)** — Patrones imprescindibles, trampas frecuentes de examen y tabla comparativa SQL Estándar vs Oracle 11g/19c |

---

## 📊 Resultados de la suite de pruebas SQL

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

## 💻 Ejecución local y compilación

Clona esta rama para ejecutar las pruebas en Python 3.13 o recompilar el PDF con Tectonic:

```bash
git clone --single-branch --branch laboratorio-sql https://github.com/Oteero/TDBD-UVa.git
cd TDBD-UVa

# Ejecutar validaciones SQLite3 (los resultados JSON se guardan en tests/results/)
python scripts/test_runner_sql.py --dml
python scripts/test_runner_sql.py --ddl

# Recompilar el documento LaTeX
tectonic --keep-logs main.tex
```
