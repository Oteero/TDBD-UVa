<div align="center">

# 📝 Ejercicios Resueltos de TDBD (Boletines y Exámenes — Temas 3 a 8)

**Tecnología y Diseño de Bases de Datos · Grado en Ingeniería Informática · Universidad de Valladolid (UVa)**  
*Prof. Mercedes Martínez*

[← Volver a `main`](https://github.com/Oteero/TDBD-UVa/tree/main) · [📥 Ver / Descargar PDF (`Ejercicios_Resueltos_TDBD.pdf`)](https://github.com/Oteero/TDBD-UVa/blob/ejercicios-resueltos/Ejercicios_Resueltos_TDBD.pdf)

<br/>

![Rama](https://img.shields.io/badge/Rama-ejercicios--resueltos-1f6feb?style=flat-square)
![Páginas](https://img.shields.io/badge/Extensión-123_páginas-6f42c1?style=flat-square)
![Cobertura](https://img.shields.io/badge/Cobertura-28%2F28_archivos-2ea44f?style=flat-square)
![Normalización T8](https://img.shields.io/badge/Tema_8-14_esquemas_verificados-brightgreen?style=flat-square)
![Tectonic](https://img.shields.io/badge/LaTeX-Tectonic_0.17.0-008080?style=flat-square&logo=latex&logoColor=white)

</div>

---

> [!NOTE]
> Recopilación completa (**123 páginas**, `809 326 bytes`, **0 errores** de compilación, **0 citas indefinidas**) con cobertura **28/28** de los boletines, casos prácticos y exámenes seleccionados en la asignatura, incluyendo el caso **SEMINCI** y verificación determinista de **14 esquemas de normalización**.

---

## 📥 Documento compilado

- **Archivo:** [`Ejercicios_Resueltos_TDBD.pdf`](https://github.com/Oteero/TDBD-UVa/blob/ejercicios-resueltos/Ejercicios_Resueltos_TDBD.pdf)
- **Extensión verificada:** `123` páginas (`809 326` bytes)
- **Calidad tipográfica:** Compilado con **Tectonic 0.17.0** (0 errores, 0 citas indefinidas, máximo `Overfull \hbox` = `3,84 pt`)

---

## 📑 Desglose por temas (Temas 3–8)

| Tema | Archivo fuente | Boletines / Exámenes cubiertos y contenido resuelto |
| :---: | :--- | :--- |
| **3** | [`temas/ej_tema_03.tex`](temas/ej_tema_03.tex) | **Metodología de Diseño y Captura de Requisitos** — `ej-FasesModelado-Requisitos.pdf` (2 ejercicios: *DreamHome* y *Venta por Internet*) + caso completo **SEMINCI** (`SEMINCITDBD.pdf`: captura de requisitos y 6 preguntas analíticas) |
| **4** | [`temas/ej_tema_04.tex`](temas/ej_tema_04.tex) | **Modelado Conceptual (E/R y EER)** — 6 fuentes y 12 diagramas TikZ siguiendo `pautasER.pdf`: `pb-er-basico-1819.pdf` (*Gestor de Noticias*), `ej-apoyo-ER-3.pdf` (*ONG Solidaridad*), `ej-tema4-Modelado-CompeticionCarreras.pdf`, `ej-tema8-1516-ER.pdf` (ejercicios 1–6 y 8), `practica3-1718-enunciado.pdf` y examen `1314-disbd-ordinario.pdf` (3 problemas completos) |
| **5** | [`temas/ej_tema_05.tex`](temas/ej_tema_05.tex) | **El Modelo de Datos Relacional** — `ej-modelorelacional.pdf` (3 ejercicios, 7 apartados completos, análisis de restricciones de integridad y sentencias DDL en Oracle) |
| **6** | [`temas/ej_tema_06.tex`](temas/ej_tema_06.tex) | **Álgebra Relacional** — `ej-algebra.pdf` (4 ejercicios, 26 apartados aplicando `ej-algebra-pautas-ej4.pdf` en el Ej. 4) y `ej-evaluable-algebra-1516.pdf` (1 ejercicio, 6 apartados) |
| **7** | [`temas/ej_tema_07.tex`](temas/ej_tema_07.tex) | **El Lenguaje de Consulta SQL** — 4 boletines DDL (`ej1SQLDDL`–`ej4SQLDDL`), 36 consultas DML sobre la BD `EMPLEADOS` (Sesiones 1–4, esquema exacto de `c.base.sql`) y los 3 scripts de disparadores (*triggers*) en Oracle comentados |
| **8** | [`temas/ej_tema_08.tex`](temas/ej_tema_08.tex) | **Diseño Relacional y Normalización** — `ejNormalizacion1415.pdf` (10 ejercicios), `ej-evaluable-normalizacion-1415.pdf` (`EXAMEN` y `REVISION`) y `ej-evaluable-normalizacion-1516.pdf` (`SEGURO`). Los **14 esquemas** están verificados determinísticamente con `scripts/verify_normalizacion.py` |

---

## 🔍 Verificación determinista del Tema 8 (`scripts/verify_normalizacion.py`)

El script [`scripts/verify_normalizacion.py`](scripts/verify_normalizacion.py) calcula de forma exacta para los **14 esquemas** de normalización:
- Cierres de atributos ($X^+$) y todas las **claves candidatas**
- **Recubrimiento minimal** ($F_{\min}$)
- Verificación de formas normales (**1FN**, **2FN**, **3FN**, **FNBC**)
- Descomposiciones mediante algoritmo de **síntesis 3FN** y **FNBC**, comprobando **reunión sin pérdida** (*Chase*) y **preservación de dependencias funcionales**

> [!IMPORTANT]
> **Nota de ejecución local:** `scripts/verify_normalizacion.py` escribe su resumen JSON en `../_cache_ejercicios/verificacion_T8.json` respecto a `scripts/` sin crear previamente la carpeta padre. En un clon limpio de esta rama debes crear `_cache_ejercicios` antes de ejecutarlo:
>
> ```bash
> mkdir -p _cache_ejercicios
> python scripts/verify_normalizacion.py
> ```
>
> *(En PowerShell: `New-Item -ItemType Directory -Force _cache_ejercicios | Out-Null; python scripts/verify_normalizacion.py`)*

---

## 🗂️ Estructura del proyecto

```text
ejercicios-resueltos/
├── Ejercicios_Resueltos_TDBD.pdf   # PDF compilado completo (123 págs.)
├── main.tex                        # Documento raíz (\setcounter{chapter}{2})
├── preamble.tex                    # Entornos enunciado, solucion, \op{}, \asig y TikZ
├── macros_contrato.tex             # Contrato de macros compartido
├── scripts/
│   └── verify_normalizacion.py     # Verificador determinista de los 14 esquemas del Tema 8
└── temas/
    ├── ej_tema_03.tex              # Tema 3: Metodología y caso SEMINCI
    ├── ej_tema_04.tex              # Tema 4: Modelado Conceptual E/R y EER (12 TikZ)
    ├── ej_tema_05.tex              # Tema 5: Modelo Relacional
    ├── ej_tema_06.tex              # Tema 6: Álgebra Relacional
    ├── ej_tema_07.tex              # Tema 7: SQL DDL, DML y Triggers
    └── ej_tema_08.tex              # Tema 8: Normalización (14 esquemas verificados)
```

---

## 🛠️ Compilación local con Tectonic

```bash
git clone --single-branch --branch ejercicios-resueltos https://github.com/Oteero/TDBD-UVa.git
cd TDBD-UVa
tectonic --keep-logs main.tex
```
