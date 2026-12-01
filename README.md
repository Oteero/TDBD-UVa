<div align="center">

# 📖 Apuntes Completos de TDBD (Teoría — Temas 1 a 8)

**Tecnología y Diseño de Bases de Datos · Grado en Ingeniería Informática · Universidad de Valladolid (UVa)**  
*Prof. Mercedes Martínez*

[← Volver a `main`](https://github.com/Oteero/TDBD-UVa/tree/main) · [📥 Ver / Descargar PDF (`Apuntes_Completos_TDBD.pdf`)](https://github.com/Oteero/TDBD-UVa/blob/apuntes-teoria/Apuntes_Completos_TDBD.pdf)

<br/>

![Rama](https://img.shields.io/badge/Rama-apuntes--teoria-1f6feb?style=flat-square)
![Páginas](https://img.shields.io/badge/Extensión-84_páginas-6f42c1?style=flat-square)
![Temario](https://img.shields.io/badge/Temario-Temas_1--8-2ea44f?style=flat-square)
![Tectonic](https://img.shields.io/badge/LaTeX-Tectonic_0.17.0-008080?style=flat-square&logo=latex&logoColor=white)

</div>

---

> [!NOTE]
> Documento teórico maestro de la asignatura (**84 páginas**, `568 365 bytes`, **0 errores** de compilación, **0 referencias indefinidas**). Unifica las presentaciones oficiales, las pautas metodológicas de modelado E/R y álgebra relacional, y los fundamentos de Oracle SQL y diseño relacional.

---

## 📥 Documento compilado

- **Archivo:** [`Apuntes_Completos_TDBD.pdf`](https://github.com/Oteero/TDBD-UVa/blob/apuntes-teoria/Apuntes_Completos_TDBD.pdf)
- **Extensión verificada:** `84` páginas (`568 365` bytes)
- **Calidad tipográfica:** Compilado con **Tectonic 0.17.0** (0 errores, 0 referencias indefinidas, máximo `Overfull \hbox` = `7,68 pt`)

---

## 📑 Índice completo (Temas 1–8)

| Tema | Archivo fuente | Título del capítulo y contenidos clave |
| :---: | :--- | :--- |
| **1** | [`temas/tema_01.tex`](temas/tema_01.tex) | **Introducción a las Bases de Datos** — Ámbito de aplicación, limitaciones de los sistemas de ficheros, aproximación de bases de datos, ventajas, transacciones e inconvenientes |
| **2** | [`temas/tema_02.tex`](temas/tema_02.tex) | **Entorno de las Bases de Datos** — Arquitectura ANSI-SPARC en tres niveles e independencia de datos, modelos de datos, lenguajes (DDL/DML), funciones y componentes del SGBD |
| **3** | [`temas/tema_03.tex`](temas/tema_03.tex) | **Metodología de Diseño de Bases de Datos** — Ciclo de vida de un sistema de información, fases y estrategias de modelado, criterios de selección de SGBD y casos DreamHome / Universidad |
| **4** | [`temas/tema_04.tex`](temas/tema_04.tex) | **Modelos conceptuales: Entidad-Relación y Diagramas UML** — Constructores E/R, grado, cardinalidad y participación, modelo E/R Extendido (EER), diagramas de clases UML y pautas de diseño (`pautasER.pdf`) |
| **5** | [`temas/tema_05.tex`](temas/tema_05.tex) | **El modelo de datos relacional y transformación conceptual-lógico** — Terminología relacional, integridad referencial y vistas, reglas sistemáticas de transformación E/R y EER a tablas y validación |
| **6** | [`temas/tema_06.tex`](temas/tema_06.tex) | **Álgebra Relacional** — Esquema de referencia, operadores básicos unarios, conjuntos y producto cartesiano, reuniones (*join*), división (cociente), agrupación/agregación y metodología práctica |
| **7** | [`temas/tema_07.tex`](temas/tema_07.tex) | **El lenguaje de consulta SQL** — Entorno Oracle (SQL*Plus), DDL e integridad, transacciones/vistas/permisos/índices, DML básico y avanzado, subconsultas, cocientes y PL/SQL con disparadores (*triggers*) |
| **8** | [`temas/tema_08.tex`](temas/tema_08.tex) | **Diseño relacional y normalización** — Anomalías de actualización, dependencias funcionales e inferencia (axiomas de Armstrong), cierre, claves, $F_{\min}$, propiedades de descomposición, 1FN–FNBC y algoritmos |

---

## 🗂️ Estructura del proyecto LaTeX

```text
apuntes-teoria/
├── Apuntes_Completos_TDBD.pdf   # PDF compilado listo para estudiar (84 págs.)
├── main.tex                     # Documento raíz (\documentclass, portada y \include)
├── preamble.tex                 # Paquetes, tipografía XeTeX/pdfTeX, TikZ y listings Oracle
├── macros_contrato.tex          # Contrato compartido de macros y entornos de teoría
└── temas/
    ├── tema_01.tex              # Tema 1: Introducción a las Bases de Datos
    ├── tema_02.tex              # Tema 2: Entorno de las Bases de Datos
    ├── tema_03.tex              # Tema 3: Metodología de Diseño de Bases de Datos
    ├── tema_04.tex              # Tema 4: Modelos conceptuales (E/R, EER y UML)
    ├── tema_05.tex              # Tema 5: Modelo relacional y transformación conceptual-lógico
    ├── tema_06.tex              # Tema 6: Álgebra Relacional
    ├── tema_07.tex              # Tema 7: El lenguaje de consulta SQL
    └── tema_08.tex              # Tema 8: Diseño relacional y normalización
```

---

## 🛠️ Compilación local con Tectonic

Clona únicamente esta rama y compila `main.tex`:

```bash
git clone --single-branch --branch apuntes-teoria https://github.com/Oteero/TDBD-UVa.git
cd TDBD-UVa
tectonic --keep-logs main.tex
```

> [!TIP]
> El preámbulo usa `\usepackage{iftex}` y `\usetikzlibrary{babel,...}`, por lo que compila directamente con **Tectonic 0.17.0** (XeTeX) gestionando automáticamente las pasadas para el índice de contenidos y referencias cruzadas.
