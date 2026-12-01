#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verification Script for Tema 8 (Normalización de Bases de Datos).
Models all exercises from the three bulletins:
- ejNormalizacion1415.pdf (Exercises 1 to 10)
- ej-evaluable-normalizacion-1415.pdf (Exercises A and B)
- ej-evaluable-normalizacion-1516.pdf (Exercise A)
"""

import os
import sys
import json
from itertools import combinations
from typing import List, Set, Tuple, Dict, Any, Optional

def closure(attributes: Set[str], fds: List[Tuple[Set[str], Set[str]]]) -> Set[str]:
    """Computes the attribute closure X+ under a set of FDs."""
    clos = set(attributes)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs.issubset(clos):
                new_clos = clos.union(rhs)
                if len(new_clos) > len(clos):
                    clos = new_clos
                    changed = True
    return clos

def find_candidate_keys(R: Set[str], fds: List[Tuple[Set[str], Set[str]]]) -> List[Set[str]]:
    """Finds ALL candidate keys of relation R under F."""
    all_lhs = set().union(*[lhs for lhs, rhs in fds]) if fds else set()
    all_rhs = set().union(*[rhs for lhs, rhs in fds]) if fds else set()
    
    L = (all_lhs - all_rhs).intersection(R)
    R_only = (all_rhs - all_lhs).intersection(R)
    B = all_lhs.intersection(all_rhs).intersection(R)
    Isolated = R - (all_lhs.union(all_rhs))
    
    core = L.union(Isolated)
    if closure(core, fds).intersection(R) == R:
        return [core]
    
    found_keys = []
    pool = sorted(list(B))
    
    for r in range(1, len(pool) + 1):
        for comb in combinations(pool, r):
            candidate = core.union(comb)
            if any(k.issubset(candidate) for k in found_keys):
                continue
            if closure(candidate, fds).intersection(R) == R:
                found_keys.append(candidate)
                
    return sorted(found_keys, key=lambda s: (len(s), sorted(list(s))))

def minimal_cover(fds: List[Tuple[Set[str], Set[str]]]) -> List[Tuple[Set[str], Set[str]]]:
    """Computes the minimal cover (F_min) deterministically."""
    # Step 1: Singleton RHS
    step1 = []
    for lhs, rhs in fds:
        for attr in sorted(list(rhs)):
            step1.append((set(lhs), {attr}))
            
    # Step 2: Extraneous attributes from LHS
    step2 = []
    for lhs, rhs in step1:
        current_lhs = set(lhs)
        for attr in sorted(list(lhs)):
            if len(current_lhs) > 1:
                test_lhs = current_lhs - {attr}
                if rhs.issubset(closure(test_lhs, step1)):
                    current_lhs = test_lhs
        step2.append((current_lhs, rhs))
        
    # Step 3: Remove redundant dependencies
    step3 = list(step2)
    i = 0
    while i < len(step3):
        curr_lhs, curr_rhs = step3[i]
        other_fds = step3[:i] + step3[i+1:]
        if curr_rhs.issubset(closure(curr_lhs, other_fds)):
            step3.pop(i)
        else:
            i += 1
            
    # Group by LHS and sort
    grouped = {}
    for lhs, rhs in step3:
        key = tuple(sorted(list(lhs)))
        if key not in grouped:
            grouped[key] = set()
        grouped[key].update(rhs)
        
    result = []
    for k in sorted(grouped.keys()):
        result.append((set(k), grouped[k]))
    return result

def check_normal_forms(R: Set[str], fds: List[Tuple[Set[str], Set[str]]], keys: List[Set[str]]) -> Dict[str, Any]:
    """Checks 1FN, 2FN, 3FN, FNBC and details violating dependencies."""
    primes = set().union(*keys) if keys else set()
    non_primes = R - primes
    
    violations_2fn = []
    violations_3fn = []
    violations_fnbc = []
    
    # 2FN: no non-prime attribute depends on a proper subset of any candidate key
    for k in keys:
        if len(k) > 1:
            for r in range(1, len(k)):
                for subset in combinations(k, r):
                    s = set(subset)
                    s_clos = closure(s, fds).intersection(R)
                    bad_attrs = (s_clos - s).intersection(non_primes)
                    if bad_attrs:
                        violations_2fn.append({
                            "key": sorted(list(k)),
                            "proper_subset": sorted(list(s)),
                            "non_prime_attributes": sorted(list(bad_attrs)),
                            "reason": f"Atributo(s) no primo(s) {sorted(list(bad_attrs))} depende(n) parcialmente de la clave {sorted(list(k))}"
                        })
                        
    is_2fn = (len(violations_2fn) == 0)
    
    # Check all non-trivial singleton FDs in F (and minimal cover)
    singleton_fds = []
    for lhs, rhs in fds:
        if lhs.issubset(R):
            for attr in rhs:
                if attr in R and attr not in lhs:
                    singleton_fds.append((lhs, attr))
                    
    for lhs, attr in singleton_fds:
        lhs_clos = closure(lhs, fds).intersection(R)
        is_superkey = R.issubset(lhs_clos)
        if not is_superkey:
            violations_fnbc.append({
                "fd": f"{sorted(list(lhs))} -> {attr}",
                "reason": f"{sorted(list(lhs))} no es superclave de R"
            })
            if attr not in primes:
                violations_3fn.append({
                    "fd": f"{sorted(list(lhs))} -> {attr}",
                    "reason": f"{sorted(list(lhs))} no es superclave y {attr} no es atributo primo"
                })
                
    is_3fn = is_2fn and (len(violations_3fn) == 0)
    is_fnbc = is_3fn and (len(violations_fnbc) == 0)
    
    return {
        "is_1fn": True,
        "is_2fn": is_2fn,
        "is_3fn": is_3fn,
        "is_fnbc": is_fnbc,
        "primes": sorted(list(primes)),
        "non_primes": sorted(list(non_primes)),
        "violations_2fn": violations_2fn,
        "violations_3fn": violations_3fn,
        "violations_fnbc": violations_fnbc
    }

def bernstein_3fn_synthesis(R: Set[str], fds: List[Tuple[Set[str], Set[str]]], keys: List[Set[str]]) -> List[Set[str]]:
    """Bernstein 3FN synthesis algorithm."""
    fmin = minimal_cover(fds)
    subschemas = []
    for lhs, rhs in fmin:
        schema = lhs.union(rhs).intersection(R)
        if len(schema) > 1 and schema not in subschemas:
            subschemas.append(schema)
            
    has_key = any(any(k.issubset(sub) for k in keys) for sub in subschemas)
    if not has_key and keys:
        subschemas.append(set(keys[0]))
        
    pruned = []
    for s1 in subschemas:
        if not any(s1 < s2 for s2 in subschemas):
            if s1 not in pruned:
                pruned.append(s1)
                
    return sorted(pruned, key=lambda s: sorted(list(s)))

def find_fnbc_violation(Ri: Set[str], fds: List[Tuple[Set[str], Set[str]]]) -> Optional[Tuple[Set[str], Set[str]]]:
    """Finds a non-trivial FD X -> Y in Ri violating FNBC, if any."""
    # First test LHS of known FDs and minimal cover that are subsets of Ri
    known_lhs = [lhs for lhs, rhs in fds if lhs.issubset(Ri) and len(lhs) < len(Ri)]
    fmin = minimal_cover(fds)
    known_lhs += [lhs for lhs, rhs in fmin if lhs.issubset(Ri) and len(lhs) < len(Ri)]
    
    checked = set()
    for lhs in known_lhs:
        key = tuple(sorted(list(lhs)))
        if key in checked:
            continue
        checked.add(key)
        
        clos = closure(lhs, fds).intersection(Ri)
        if clos != Ri and len(clos - lhs) > 0:
            return (lhs, clos - lhs)
            
    # If none found from known LHS, test smaller combinations of Ri
    attrs = sorted(list(Ri))
    for r in range(1, len(attrs)):
        for comb in combinations(attrs, r):
            lhs = set(comb)
            key = tuple(sorted(list(lhs)))
            if key in checked:
                continue
            checked.add(key)
            clos = closure(lhs, fds).intersection(Ri)
            if clos != Ri and len(clos - lhs) > 0:
                return (lhs, clos - lhs)
                
    return None

def decompose_fnbc(R: Set[str], fds: List[Tuple[Set[str], Set[str]]]) -> List[Set[str]]:
    """Recursive FNBC decomposition algorithm."""
    violation = find_fnbc_violation(R, fds)
    if violation is None:
        return [R]
        
    X, Y = violation
    X_plus = closure(X, fds).intersection(R)
    R1 = X_plus
    R2 = (R - X_plus).union(X)
    
    res1 = decompose_fnbc(R1, fds)
    res2 = decompose_fnbc(R2, fds)
    
    result = []
    for r in res1 + res2:
        if r not in result and len(r) > 1:
            result.append(r)
    return sorted(result, key=lambda s: sorted(list(s)))

def check_lossless_join(R: Set[str], decomposition: List[Set[str]], fds: List[Tuple[Set[str], Set[str]]]) -> Dict[str, Any]:
    """Chase algorithm to verify lossless join."""
    attrs = sorted(list(R))
    attr_idx = {a: i for i, a in enumerate(attrs)}
    
    table = []
    for i, Ri in enumerate(decomposition):
        row = []
        for j, a in enumerate(attrs):
            if a in Ri:
                row.append(f"a{j+1}")
            else:
                row.append(f"b{i+1}_{j+1}")
        table.append(row)
        
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            lhs_indices = [attr_idx[a] for a in lhs if a in attr_idx]
            rhs_indices = [attr_idx[a] for a in rhs if a in attr_idx]
            if not lhs_indices or not rhs_indices:
                continue
                
            groups = {}
            for r_idx, row in enumerate(table):
                key = tuple(row[col] for col in lhs_indices)
                groups.setdefault(key, []).append(r_idx)
                
            for key, row_indices in groups.items():
                if len(row_indices) > 1:
                    for col in rhs_indices:
                        vals = [table[r][col] for r in row_indices]
                        a_sym = next((v for v in vals if v.startswith("a")), None)
                        target_sym = a_sym if a_sym else vals[0]
                        for r in row_indices:
                            if table[r][col] != target_sym:
                                table[r][col] = target_sym
                                changed = True
                                
    lossless = any(all(val.startswith("a") for val in row) for row in table)
    
    binary_details = None
    if len(decomposition) == 2:
        R1, R2 = decomposition[0], decomposition[1]
        inter = R1.intersection(R2)
        inter_clos = closure(inter, fds)
        r1_sub = R1.issubset(inter_clos)
        r2_sub = R2.issubset(inter_clos)
        binary_details = {
            "intersection": sorted(list(inter)),
            "intersection_closure": sorted(list(inter_clos)),
            "covers_R1": r1_sub,
            "covers_R2": r2_sub,
            "is_lossless": r1_sub or r2_sub
        }
        
    return {
        "lossless": lossless,
        "binary_details": binary_details
    }

def check_dependency_preservation(decomposition: List[Set[str]], fds: List[Tuple[Set[str], Set[str]]]) -> Dict[str, Any]:
    r"""
    Standard polynomial algorithm to check dependency preservation:
    To check if X -> Y is preserved in decomposition D:
      Z = X
      while Z changes:
        for each Ri in D:
          Z = Z U (closure(Z \cap Ri, F) \cap Ri)
      preserved if Y is subset of Z.
    """
    lost_fds = []
    preserved_fds = []
    
    for lhs, rhs in fds:
        Z = set(lhs)
        changed = True
        while changed:
            changed = False
            for Ri in decomposition:
                inter = Z.intersection(Ri)
                if inter:
                    additions = closure(inter, fds).intersection(Ri)
                    new_Z = Z.union(additions)
                    if len(new_Z) > len(Z):
                        Z = new_Z
                        changed = True
                        
        if rhs.issubset(Z):
            preserved_fds.append(f"{sorted(list(lhs))} -> {sorted(list(rhs))}")
        else:
            lost = rhs - Z
            lost_fds.append({
                "fd": f"{sorted(list(lhs))} -> {sorted(list(rhs))}",
                "lost_attributes": sorted(list(lost))
            })
            
    return {
        "preserves_dependencies": (len(lost_fds) == 0),
        "preserved_count": len(preserved_fds),
        "lost_count": len(lost_fds),
        "lost_fds": lost_fds
    }

def format_fd_set(fds: List[Tuple[Set[str], Set[str]]]) -> List[str]:
    return [f"{', '.join(sorted(list(lhs)))} -> {', '.join(sorted(list(rhs)))}" for lhs, rhs in fds]

def serialize_case(name: str, bulletin: str, description: str, R: Set[str], raw_fds: List[Tuple[Set[str], Set[str]]], notes: str = "", extra_eval: Dict[str, Any] = None) -> Dict[str, Any]:
    """Runs complete deterministic normalization pipeline for a schema."""
    keys = find_candidate_keys(R, raw_fds)
    fmin = minimal_cover(raw_fds)
    nf_check = check_normal_forms(R, raw_fds, keys)
    synth_3fn = bernstein_3fn_synthesis(R, raw_fds, keys)
    fnbc_decomp = decompose_fnbc(R, raw_fds)
    
    lossless_3fn = check_lossless_join(R, synth_3fn, raw_fds)
    preserv_3fn = check_dependency_preservation(synth_3fn, raw_fds)
    
    lossless_fnbc = check_lossless_join(R, fnbc_decomp, raw_fds)
    preserv_fnbc = check_dependency_preservation(fnbc_decomp, raw_fds)
    
    res = {
        "id": name,
        "bulletin": bulletin,
        "description": description,
        "notes": notes,
        "R": sorted(list(R)),
        "F_original": format_fd_set(raw_fds),
        "F_minimal": format_fd_set(fmin),
        "candidate_keys": [sorted(list(k)) for k in keys],
        "prime_attributes": nf_check["primes"],
        "non_prime_attributes": nf_check["non_primes"],
        "normal_form": {
            "1FN": nf_check["is_1fn"],
            "2FN": nf_check["is_2fn"],
            "3FN": nf_check["is_3fn"],
            "FNBC": nf_check["is_fnbc"],
            "highest_normal_form": "FNBC" if nf_check["is_fnbc"] else ("3FN" if nf_check["is_3fn"] else ("2FN" if nf_check["is_2fn"] else "1FN")),
            "violations_2fn": nf_check["violations_2fn"],
            "violations_3fn": nf_check["violations_3fn"],
            "violations_fnbc": nf_check["violations_fnbc"]
        },
        "decomposition_3FN": {
            "schemas": [sorted(list(s)) for s in synth_3fn],
            "lossless_join": lossless_3fn,
            "preserves_dependencies": preserv_3fn
        },
        "decomposition_FNBC": {
            "schemas": [sorted(list(s)) for s in fnbc_decomp],
            "lossless_join": lossless_fnbc,
            "preserves_dependencies": preserv_fnbc
        }
    }
    if extra_eval:
        res["extra_eval"] = extra_eval
    return res

def build_all_cases() -> List[Dict[str, Any]]:
    cases = []
    
    # =========================================================================
    # BOLETÍN 1: ejNormalizacion1415.pdf
    # =========================================================================
    
    # Ejercicio 1: INMUEBLE
    R1 = {"ciudad", "calle", "número", "bloque", "piso", "propietario", "inquilino", "precio_alquiler", "nro_registro", "fecha_contrato_alquiler"}
    F1 = [
        ({"ciudad", "calle", "número", "bloque", "piso"}, {"inquilino", "precio_alquiler", "nro_registro", "fecha_contrato_alquiler"}),
        ({"ciudad", "nro_registro", "fecha_contrato_alquiler"}, {"inquilino", "precio_alquiler"}),
        ({"ciudad", "nro_registro"}, {"calle", "número", "bloque", "piso"})
    ]
    eval_ex1 = {
        "pregunta_1": {"respuesta_correcta": "a", "explicacion": "Cada inmueble está determinado por (ciudad, calle, número, bloque, piso) o (ciudad, nro_registro), lo que determina un único inquilino en F."},
        "pregunta_2": {"respuesta_correcta": "b", "explicacion": "propietario no aparece en la parte derecha de ninguna DF, por lo que no está determinado unívocamente por el inmueble; un inmueble puede tener varios propietarios y propietario debe pertenecer a toda clave candidata."},
        "pregunta_3": {"respuesta_correcta": "b", "explicacion": "ciudad, nro_registro -> calle, número, bloque, piso muestra que nro_registro es único dentro de cada ciudad, pero requiere ciudad para identificar la dirección física."},
        "pregunta_4": {"respuesta_correcta": "b", "claves_candidatas": [["ciudad", "nro_registro", "propietario"], ["bloque", "calle", "ciudad", "número", "piso", "propietario"]]},
        "pregunta_5": {"respuesta_correcta": "b", "explicacion": "Al ser 'propietario' atributo primo presente en toda clave candidata, por integridad de entidad no puede ser NULL, impidiendo insertar inmuebles sin propietario."},
        "pregunta_6": {"respuesta_correcta": "c", "explicacion": "ciudad, nro_registro -> inquilino, precio_alquiler, fecha_contrato_alquiler incumple 2FN porque ciudad, nro_registro es subconjunto propio de la clave (ciudad, nro_registro, propietario) y determina atributos no primos."},
        "pregunta_7": {"respuesta_correcta": "c", "explicacion": "La opción c elimina la dependencia redundante (ciudad, nro_registro, fecha_contrato_alquiler -> ...) y descompone las partes derechas a atributos atómicos elementales."}
    }
    cases.append(serialize_case(
        "T8_1415_Ej1_INMUEBLE",
        "ejNormalizacion1415.pdf",
        "Ejercicio 1: INMUEBLE (Preguntas 1 a 7)",
        R1, F1,
        notes="Comprobación completa de las 7 preguntas de test.",
        extra_eval=eval_ex1
    ))
    
    # Ejercicio 2: CARTELERA
    R2 = {"título", "cine", "ciudad"}
    F2 = [
        ({"cine"}, {"ciudad"}),
        ({"título", "ciudad"}, {"cine"})
    ]
    eval_ex2 = {
        "3FN": True,
        "FNBC": False,
        "violacion_fnbc": "cine -> ciudad (cine no es superclave)",
        "motivo_3fn": "Todos los atributos {título, cine, ciudad} son primos al pertenecer a {cine, título} o {título, ciudad}."
    }
    cases.append(serialize_case(
        "T8_1415_Ej2_CARTELERA",
        "ejNormalizacion1415.pdf",
        "Ejercicio 2: CARTELERA(título, cine, ciudad)",
        R2, F2,
        notes="Ejemplo clásico de relación en 3FN que NO está en FNBC con todos los atributos primos.",
        extra_eval=eval_ex2
    ))
    
    # Ejercicio 3: ASIGNATURA
    R3 = {"código", "nro_alumnos", "nro_alumnos_grupo", "nro_grupos", "año"}
    F3 = [
        ({"código"}, {"nro_alumnos_grupo"}),
        ({"nro_alumnos", "nro_alumnos_grupo"}, {"nro_grupos"}),
        ({"código", "año"}, {"nro_alumnos"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej3_ASIGNATURA",
        "ejNormalizacion1415.pdf",
        "Ejercicio 3: ASIGNATURA(código, nro_alumnos, nro_alumnos_grupo, nro_grupos, año)",
        R3, F3,
        notes="Atributo nro_alumno en enunciado normalizado a nro_alumnos (corrección de errata del boletín)."
    ))
    
    # Ejercicio 4: NEWS
    R4 = {"userid", "nombre", "tipo", "fecha_alta", "nr", "titulo", "texto", "fecha", "fich"}
    F4 = [
        ({"userid"}, {"nombre", "tipo", "fecha_alta"}),
        ({"nr"}, {"titulo", "texto", "fecha", "userid"}),
        ({"titulo"}, {"nr"}),
        ({"texto"}, {"nr"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej4_NEWS",
        "ejNormalizacion1415.pdf",
        "Ejercicio 4: NEWS(userid, nombre, tipo, fecha_alta, nr, titulo, texto, fecha, fich)",
        R4, F4,
        notes="fich forma parte de toda clave candidata al tener relación 1:N entre noticias y ficheros."
    ))
    
    # Ejercicio 5: BIBLIOTECA
    # Interpretation A: D depends on P (loan-level due date)
    R5 = {"P", "F", "U", "I", "O", "C", "D"}
    F5_A = [
        ({"P"}, {"F", "U", "D"}),
        ({"I"}, {"O", "C"}),
        ({"C"}, {"O", "I"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej5_BIBLIOTECA_InterpA",
        "ejNormalizacion1415.pdf",
        "Ejercicio 5: BIBLIOTECA R(P, F, U, I, O, C, D) - Interp A (Devolución por Préstamo, I y C únicos)",
        R5, F5_A,
        notes="Interpretación A: la fecha de devolución D se fija a nivel de préstamo (P -> D)."
    ))
    # Interpretation B: D depends on (P, I) (item-level due date)
    F5_B = [
        ({"P"}, {"F", "U"}),
        ({"P", "I"}, {"D"}),
        ({"I"}, {"O", "C"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej5_BIBLIOTECA_InterpB",
        "ejNormalizacion1415.pdf",
        "Ejercicio 5: BIBLIOTECA R(P, F, U, I, O, C, D) - Interp B (Devolución por Ejemplar prestado P,I -> D)",
        R5, F5_B,
        notes="Interpretación B: la fecha de devolución D es específica de cada ejemplar prestado (P, I -> D)."
    ))
    
    # Ejercicio 6: R(A, B, C, D)
    R6 = {"A", "B", "C", "D"}
    F6 = [
        ({"A", "D"}, {"C"}),
        ({"C"}, {"B"}),
        ({"C"}, {"D"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej6_ABCD",
        "ejNormalizacion1415.pdf",
        "Ejercicio 6: R(A, B, C, D) con F = {AD -> C, C -> B, C -> D}",
        R6, F6,
        notes="Claves: AD y AC. La descomposición en FNBC R1(B,C,D) y R2(A,C) PIERDE la dependencia funcional AD -> C."
    ))
    
    # Ejercicio 7: CONEXION
    R7 = {"userid", "id_maq", "fecha", "hora", "ip_servidor", "nombre_servidor"}
    F7 = [
        ({"ip_servidor"}, {"nombre_servidor"}),
        ({"nombre_servidor"}, {"ip_servidor"}),
        ({"userid", "fecha", "hora", "ip_servidor"}, {"id_maq"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej7_CONEXION",
        "ejNormalizacion1415.pdf",
        "Ejercicio 7: CONEXION(userid, id_maq, fecha, hora, ip_servidor, nombre_servidor)",
        R7, F7,
        notes="Modela que un usuario no puede conectarse al mismo servidor desde varias máquinas simultáneamente."
    ))
    
    # Ejercicio 8: PARCELA
    R8 = {"Parcela", "Superficie", "Tipo", "Población", "TasaRustica", "TasaUrbana", "Impuesto"}
    F8 = [
        ({"Parcela"}, {"Superficie", "Tipo", "Población"}),
        ({"Superficie", "Tipo", "Población"}, {"Impuesto"}),
        ({"Población"}, {"TasaRustica", "TasaUrbana"}),
        ({"Parcela", "Población"}, {"Impuesto"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej8_PARCELA",
        "ejNormalizacion1415.pdf",
        "Ejercicio 8: PARCELA",
        R8, F8,
        notes="La dependencia Parcela, Población -> Impuesto es redundante y se elimina en el recubrimiento minimal."
    ))
    
    # Ejercicio 9: EXAMEN (Boletín ejNormalizacion1415)
    R9 = {"asignatura", "fecha", "aula", "convocatoria", "nro_alumnos", "capacidad_aula"}
    F9 = [
        ({"fecha", "aula"}, {"asignatura"}),
        ({"asignatura", "fecha"}, {"convocatoria"}),
        ({"asignatura", "convocatoria"}, {"nro_alumnos"}),
        ({"aula"}, {"capacidad_aula"})
    ]
    cases.append(serialize_case(
        "T8_1415_Ej9_EXAMEN",
        "ejNormalizacion1415.pdf",
        "Ejercicio 9: EXAMEN (4 DFs)",
        R9, F9,
        notes="Clave candidata única: {fecha, aula}."
    ))
    
    # Ejercicio 10: FACTORIA
    R10 = {"empresa_propietaria", "dir_sede_empresa", "NIF_empresa", "código_factoría", "dir_factoría", "año_puesta_en_marcha", "actividad_factoría", "nro_trabajadores", "año"}
    F10 = [
        ({"NIF_empresa"}, {"empresa_propietaria", "dir_sede_empresa"}),
        ({"dir_factoría"}, {"año_puesta_en_marcha", "actividad_factoría", "NIF_empresa"}),
        ({"dir_factoría", "año"}, {"nro_trabajadores"}),
        ({"dir_factoría"}, {"código_factoría"}),
        ({"código_factoría"}, {"dir_factoría"})
    ]
    eval_ex10 = {
        "a.1": {"opcion_correcta": "1.a", "texto": "Cada empresa tiene una única factoría."},
        "a.2": {"opcion_correcta": "2.b", "texto": "El año de puesta en marcha es el de la factoría, pero puede haber factorías de empresas diferentes con la misma dirección."},
        "b": {
            "b.1": {"valor": True, "motivo": "dir_factoría <-> código_factoría es biyectiva y dir_factoría -> NIF_empresa."},
            "b.2": {"valor": True, "motivo": "No hay dos factorías que compartan dirección."},
            "b.3": {"valor": True, "motivo": "dir_factoría determina NIF_empresa, por lo que una dirección sólo pertenece a una empresa."},
            "b.4": {"valor": False, "motivo": "dir_factoría -> actividad_factoría implica una única actividad."},
            "b.5_a_b.8": "Repetición textual de b.1 a b.4 en el PDF original."
        }
    }
    cases.append(serialize_case(
        "T8_1415_Ej10_FACTORIA",
        "ejNormalizacion1415.pdf",
        "Ejercicio 10: FACTORIA",
        R10, F10,
        notes="Claves candidatas: {año, dir_factoría} y {año, código_factoría}.",
        extra_eval=eval_ex10
    ))
    
    # =========================================================================
    # BOLETÍN 2: ej-evaluable-normalizacion-1415.pdf
    # =========================================================================
    
    # Ejercicio A: EXAMEN (con 5 DFs)
    RA = {"asignatura", "fecha", "aula", "convocatoria", "nro_alumnos", "capacidad_aula"}
    FA = [
        ({"fecha", "aula"}, {"asignatura"}),
        ({"asignatura", "fecha"}, {"convocatoria"}),
        ({"asignatura", "convocatoria"}, {"fecha"}),
        ({"asignatura", "convocatoria"}, {"nro_alumnos"}),
        ({"aula"}, {"capacidad_aula"})
    ]
    eval_exA = {
        "pregunta_1": {"respuesta_correcta": "b", "texto": "No es posible que dos asignaturas diferentes compartan aula durante exámenes que tienen lugar en la misma fecha (fecha, aula -> asignatura)."},
        "pregunta_2": {"respuesta_correcta": "c", "texto": "No está en ninguna de las dos (aula -> capacidad_aula viola 2FN al ser aula subconjunto propio de las dos claves)."},
        "pregunta_3": {"respuesta_correcta": "a", "texto": "Es minimal (ninguna DF es redundante y no hay atributos extraños)."},
        "pregunta_4": {"respuesta_correcta": "b", "texto": "Las claves candidatas son {asignatura, convocatoria, aula} y {fecha, aula}."}
    }
    cases.append(serialize_case(
        "T8_EVAL1415_EjA_EXAMEN",
        "ej-evaluable-normalizacion-1415.pdf",
        "Ejercicio Evaluable 14/15 - Parte A: EXAMEN (5 DFs)",
        RA, FA,
        notes="A diferencia del Ej 9 de 14/15, incluye 'asignatura, convocatoria -> fecha', generando una segunda clave candidata {asignatura, convocatoria, aula}.",
        extra_eval=eval_exA
    ))
    
    # Ejercicio B: REVISION
    RB = {"fecha", "operador", "direccion", "resultado", "nro_visita"}
    FB = [
        ({"fecha", "direccion"}, {"operador", "resultado"}),
        ({"direccion", "nro_visita"}, {"fecha", "operador"})
    ]
    cases.append(serialize_case(
        "T8_EVAL1415_EjB_REVISION",
        "ej-evaluable-normalizacion-1415.pdf",
        "Ejercicio Evaluable 14/15 - Parte B: REVISION(fecha, operador, direccion, resultado, nro_visita)",
        RB, FB,
        notes="Claves candidatas: {direccion, fecha} y {direccion, nro_visita}."
    ))
    
    # =========================================================================
    # BOLETÍN 3: ej-evaluable-normalizacion-1516.pdf
    # =========================================================================
    
    # Ejercicio A: SEGURO
    R_SEG = {
        "Número", "CompañíaSeguros", "Tipo", "Franquicia", "DNITomador", "Fecha",
        "Cuota", "Matrícula", "Modelo", "FechaVehículo", "DNI1", "Nombre1",
        "DNI2", "Nombre2", "DNI3", "Nombre3"
    }
    F_SEG = [
        ({"Número"}, {"Matrícula", "DNITomador", "CompañíaSeguros", "Fecha", "Tipo", "Franquicia"}),
        ({"Número"}, {"DNI1", "DNI2", "DNI3"}),
        ({"DNI1"}, {"Nombre1"}),
        ({"DNI2"}, {"Nombre2"}),
        ({"DNI3"}, {"Nombre3"}),
        ({"Matrícula"}, {"Modelo", "FechaVehículo"}),
        ({"Tipo", "Modelo", "Franquicia"}, {"Cuota"}),
        ({"Matrícula"}, {"Número"})
    ]
    eval_seguro = {
        "pregunta_1": {"respuesta_correcta": "c", "texto": "Para cada compañía y tipo de seguro, la cuota es la misma para todos los vehículos del mismo modelo cuya antigüedad coincide."},
        "pregunta_2": {"respuesta_correcta": "b", "texto": "Cuando una persona contrata un seguro siempre incluye a las mismas tres personas adicionales."},
        "pregunta_3": {"respuesta_correcta": "a", "texto": "No hay ninguna persona que haya contratado más de un seguro con la misma compañía, aunque puede haber contratado seguros en más de una compañía."},
        "pregunta_4": {"respuesta_correcta": "c", "texto": "En cada compañía de seguros se calcula el valor de la franquicia en función del tipo de seguro, el modelo y la fecha de contratación."},
        "pregunta_5": {"respuesta_correcta": "a", "texto": "Cada póliza de seguros se hace para un solo vehículo y con una compañía de seguros."}
    }
    cases.append(serialize_case(
        "T8_EVAL1516_EjA_SEGURO",
        "ej-evaluable-normalizacion-1516.pdf",
        "Ejercicio Evaluable 15/16: SEGURO",
        R_SEG, F_SEG,
        notes="Claves candidatas equivalentes: {Número} y {Matrícula}.",
        extra_eval=eval_seguro
    ))
    
    return cases

def main():
    print("Iniciando verificación determinista del Tema 8...")
    cases = build_all_cases()
    
    summary = {
        "total_esquemas_verificados": len(cases),
        "boletines": {
            "ejNormalizacion1415.pdf": [c["id"] for c in cases if c["bulletin"] == "ejNormalizacion1415.pdf"],
            "ej-evaluable-normalizacion-1415.pdf": [c["id"] for c in cases if c["bulletin"] == "ej-evaluable-normalizacion-1415.pdf"],
            "ej-evaluable-normalizacion-1516.pdf": [c["id"] for c in cases if c["bulletin"] == "ej-evaluable-normalizacion-1516.pdf"]
        },
        "casos": cases
    }
    
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "_cache_ejercicios", "verificacion_T8.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        
    print(f"Verificación completada exitosamente. Guardados {len(cases)} casos en: {output_path}")

if __name__ == "__main__":
    main()
