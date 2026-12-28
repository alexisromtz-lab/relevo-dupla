#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""H_RELEVO_BETA — numero ciclomatico de la fibra vs C2>0 (sin red).

Mide sobre:
  - testigo isomorfo mlflow vs aiohttp (wheels_29),
  - los 50 puentes both de wheels_29,
  - los 6 puentes both de la muestra primaria PyPI (definicion global guardada)
    y su correccion inducida sobre L-e.
Para cada puente reconstruye Cond(L-e) (particion SCC completa, incluyendo
singletons), y calcula:
  - beta(C) = E_int(C) - |C| + 1 en cada fibra C perdida,
  - beta_lost (rango ciclomatico no dirigido del subgrafo inducido por lost),
  - beta_cond (rango ciclomatico no dirigido de la condensacion D).
Comprueba si beta predice C2>0 o si la identidad w(C)>=2 <=> beta(C)>=1 lo
vuelve una reformulacion del mismo bit.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import time
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
FASE_PY = HERE / "instrumento" / "fase_py.py"
GRAFOS_29 = HERE / "datos" / "grafos_29.json"
RELEVO_29 = HERE / "datos" / "relevo_wheels_29.json"
GRAFOS_PYPI = HERE / "datos" / "grafos_pypi.json"
RESULTADO_PYPI = HERE / "datos" / "resultado_replica_pypi.json"
CLASES = ("import", "deferred", "type")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cargar_fase(path=FASE_PY):
    spec = importlib.util.spec_from_file_location("fase_py_congelado", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"no se puede cargar {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def scc_key(c):
    return (-len(c), sorted(c)[0] if c else "")


def build_graph(p):
    nodos = set(p["nodos"])
    aristas = set()
    for c in CLASES:
        for u, v in p["clases"].get(c, []):
            aristas.add((u, v))
            nodos.add(u)
            nodos.add(v)
    return nodos, aristas


def bfs_skip(roots, adj, skip_a, skip_b):
    seen = set(roots)
    pila = list(roots)
    while pila:
        x = pila.pop()
        for y in adj.get(x, ()):
            if x == skip_a and y == skip_b:
                continue
            if y not in seen:
                seen.add(y)
                pila.append(y)
    return seen


def lado_de(F, R):
    if F and R:
        return "both"
    if F:
        return "forward_only"
    if R:
        return "return_only"
    return "neither"


def _cycle_rank(vertices, edges):
    """Rango ciclomatico no dirigido: |E| - |V| + componentes debiles."""
    if not vertices:
        return 0, 0
    padre = {x: x for x in vertices}

    def find(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            padre[ra] = rb
    c = len({find(x) for x in vertices})
    return len(edges) - len(vertices) + c, c


def analizar_fibra(fp, g, u, v, modo="inducida"):
    """Analiza un puente en L-e. modo='inducida' usa M de L-e; 'global' M de G-e."""
    nodos, aristas = build_graph(g)
    ady = {n: set() for n in nodos}
    for a, b in aristas:
        ady.setdefault(a, set()).add(b)
        ady.setdefault(b, set())
    cs0 = fp._scc(ady)
    if not cs0:
        return None
    L0 = min(cs0, key=scc_key)
    base = set(L0)
    estLe = {(a, b) for a, b in aristas
             if a in base and b in base and (a, b) != (u, v)}
    adLe = {a: set() for a in base}
    for a, b in estLe:
        adLe[a].add(b)
        adLe[b]
    comps_all = [set(c) for c in fp._scc_todas(adLe, base)]
    nontriv = [c for c in comps_all if len(c) >= 2]
    if modo == "inducida":
        M = set(min(nontriv, key=scc_key)) if nontriv else set()
    elif modo == "global":
        adyG = {a: set(b) for a, b in ady.items()}
        adyG[u].discard(v)
        csG = fp._scc(adyG)
        M = set(min(csG, key=scc_key)) if csG else set()
    else:
        raise ValueError(modo)
    lost = base - M

    cid = {x: i for i, c in enumerate(comps_all) for x in c}
    E_int = Counter()
    E_int_nl = Counter()
    lost_edges = []
    for a, b in estLe:
        ca, cb = cid[a], cid[b]
        if ca == cb:
            E_int[ca] += 1
            if a != b:
                E_int_nl[ca] += 1
        if a in lost and b in lost:
            lost_edges.append((a, b))

    familia = []
    for i, C in enumerate(comps_all):
        if C & lost:
            w = len(C)
            e_int = E_int[i]
            e_nl = E_int_nl[i]
            familia.append({
                "w": w,
                "E_internal": e_int,
                "E_internal_sin_lazos": e_nl,
                "beta": e_int - w + 1,
                "beta_sin_lazos": e_nl - w + 1,
            })
    familia.sort(key=lambda x: (-x["w"], -x["beta"]))

    C2 = max((x["w"] for x in familia if x["w"] >= 2), default=0)
    beta_max = max((x["beta"] for x in familia), default=0)
    beta_max_nl = max((x["beta_sin_lazos"] for x in familia), default=0)
    beta_sum = sum(x["beta"] for x in familia)
    beta_lost, cw_lost = _cycle_rank(lost, lost_edges)

    cond_edges = {(cid[a], cid[b]) for a, b in estLe if cid[a] != cid[b]}
    comp_ids = set(range(len(comps_all)))
    beta_cond, cw_cond = _cycle_rank(comp_ids, cond_edges)

    adyL = {a: {b for b in ady[a] if b in base} for a in base}
    radjL = defaultdict(set)
    for a in base:
        for b in adyL[a]:
            radjL[b].add(a)
    F = lost - bfs_skip(M, adyL, u, v)
    R = lost - bfs_skip(M, radjL, v, u)
    lado = lado_de(bool(F), bool(R))
    uM = u in M
    vM = v in M
    pred = ("forward_only" if uM else
            ("return_only" if vM else "both"))
    ley_ok = (pred == lado) and not (uM and vM)
    identidad_nl = all(
        (x["w"] >= 2) == (x["beta_sin_lazos"] >= 1) for x in familia)
    identidad_beta = all(
        (x["w"] >= 2) == (x["beta"] >= 1) for x in familia)

    return {
        "modo": modo, "L": len(base), "M": len(M), "lost": len(lost),
        "lado": lado, "C2": C2, "relay": C2 > 0,
        "familia": familia,
        "beta_max": beta_max, "beta_max_sin_lazos": beta_max_nl,
        "beta_sum": beta_sum,
        "beta_lost": beta_lost, "beta_lost_componentes": cw_lost,
        "beta_cond": beta_cond, "beta_cond_componentes": cw_cond,
        "n_componentes_Le": len(comps_all),
        "identidad_w_beta_sin_lazos": identidad_nl,
        "identidad_w_beta_con_lazos": identidad_beta,
        "ley_direccion_ok": ley_ok,
    }


def confusion(pos, relay):
    c = Counter((bool(p), bool(r)) for p, r in zip(pos, relay))
    return {
        "TP": c[(True, True)], "FP": c[(True, False)],
        "FN": c[(False, True)], "TN": c[(False, False)],
        "n": len(relay),
    }


def resumir_beta(registros):
    relay = [r["relay"] for r in registros]
    return {
        "n": len(registros),
        "relays": sum(relay),
        "terminal": len(registros) - sum(relay),
        "beta_max_pos_vs_relay": confusion(
            [r["beta_max"] > 0 for r in registros], relay),
        "beta_max_sin_lazos_pos_vs_relay": confusion(
            [r["beta_max_sin_lazos"] > 0 for r in registros], relay),
        "beta_lost_pos_vs_relay": confusion(
            [r["beta_lost"] > 0 for r in registros], relay),
        "beta_cond_pos_vs_relay": confusion(
            [r["beta_cond"] > 0 for r in registros], relay),
        "beta_max_dist": dict(sorted(Counter(
            r["beta_max"] for r in registros).items())),
        "beta_lost_dist": dict(sorted(Counter(
            r["beta_lost"] for r in registros).items())),
        "beta_cond_dist": dict(sorted(Counter(
            r["beta_cond"] for r in registros).items())),
        "familia_nontriv_multiset": dict(sorted(
            (f"{w},{b}", n) for (w, b), n in Counter(
                (x["w"], x["beta"])
                for r in registros for x in r["familia"]
                if x["w"] >= 2).items())),
        "identidad_w_beta_sin_lazos_todas": all(
            r["identidad_w_beta_sin_lazos"] for r in registros),
        "identidad_w_beta_con_lazos_todas": all(
            r["identidad_w_beta_con_lazos"] for r in registros),
    }


def main():
    t0 = time.time()
    fp = cargar_fase()
    g29 = json.loads(GRAFOS_29.read_text())["paquetes"]
    r29 = json.loads(RELEVO_29.read_text())["paquetes"]
    gpypi = json.loads(GRAFOS_PYPI.read_text())["paquetes"]
    rpypi = json.loads(RESULTADO_PYPI.read_text())["paquetes"]

    # --- 1. testigo mlflow vs aiohttp ---
    testigo = {}
    for pkg, u, v in (
        ("mlflow", "mlflow.tracing.config", "mlflow.entities.span"),
        ("aiohttp", "aiohttp.client_middlewares", "aiohttp.client_reqrep"),
    ):
        rec = next(s for s in r29[pkg]["puentes"]
                   if (s["u"], s["v"]) == (u, v))
        ana = analizar_fibra(fp, g29[pkg], u, v, "inducida")
        testigo[pkg] = {
            "u": u, "v": v,
            "saved": {"C2": rec["C2_size"], "lado": rec["lado"],
                      "M": rec["M"], "dc": rec["dc"]},
            "analisis": ana,
        }

    # --- 2. 50 puentes both de wheels_29 ---
    wheels = []
    for pkg in sorted(g29):
        for s in r29[pkg]["puentes"]:
            if s["lado"] != "both":
                continue
            ana = analizar_fibra(fp, g29[pkg], s["u"], s["v"], "inducida")
            wheels.append({
                "pkg": pkg, "u": s["u"], "v": s["v"],
                "saved": {"C2": s["C2_size"], "M": s["M"],
                          "lado": s["lado"], "dc": s["dc"]},
                "analisis": ana,
                "coincide_saved": (
                    ana["C2"] == s["C2_size"]
                    and ana["lado"] == s["lado"]
                    and ana["M"] == s["M"]),
            })
    wheels_analisis = [w["analisis"] for w in wheels]
    wheels_resumen = resumir_beta(wheels_analisis)

    # --- 3a. 6 puentes both primarios PyPI (definicion global guardada) ---
    primarios = {n for n, rec in rpypi.items()
                 if rec.get("elegible_primaria")}
    pypi_primarios = []
    for pkg in sorted(primarios):
        for s in rpypi[pkg].get("relevo", {}).get("puentes", []):
            if s["lado"] != "both":
                continue
            u, v = s["u"], s["v"]
            ana_ind = analizar_fibra(fp, gpypi[pkg], u, v, "inducida")
            ana_glob = analizar_fibra(fp, gpypi[pkg], u, v, "global")
            pypi_primarios.append({
                "pkg": pkg, "u": u, "v": v,
                "saved": {"C2": s["C2_size"], "M": s["M"],
                          "lado": s["lado"], "dc": s["dc"]},
                "global": ana_glob,
                "inducida": ana_ind,
                "global_coincide_saved": (
                    ana_glob["C2"] == s["C2_size"]
                    and ana_glob["lado"] == s["lado"]
                    and ana_glob["M"] == s["M"]),
            })
    pypi_saved_resumen = resumir_beta(
        [p["global"] for p in pypi_primarios])
    pypi_inducida_resumen = resumir_beta(
        [p["inducida"] for p in pypi_primarios])
    # cuantos siguen siendo both y cuantos son relevo bajo inducida
    pypi_ind_both = [p for p in pypi_primarios
                     if p["inducida"]["lado"] == "both"]
    pypi_ind_both_resumen = resumir_beta(
        [p["inducida"] for p in pypi_ind_both])
    pypi_reclasificados = [p for p in pypi_primarios
                           if p["inducida"]["lado"] != "both"]

    # --- 3b. extension: todos los 90 paquetes (both inducidos) ---
    # Reutiliza saved both (47) y agrega los que cambian de clasificacion (solo
    # joblib 3 salen de both; no hay no-both que entren en both en PyPI 90).
    pypi90 = []
    for pkg in sorted(gpypi):
        for s in rpypi.get(pkg, {}).get("relevo", {}).get("puentes", []):
            if s["lado"] != "both":
                continue
            ana = analizar_fibra(fp, gpypi[pkg], s["u"], s["v"], "inducida")
            if ana["lado"] != "both":
                continue
            pypi90.append({"pkg": pkg, "u": s["u"], "v": s["v"],
                           "analisis": ana})
    pypi90_resumen = resumir_beta([x["analisis"] for x in pypi90])

    checks = {
        "testigo_mlflow_C2_2_beta_1": (
            testigo["mlflow"]["analisis"]["C2"] == 2
            and testigo["mlflow"]["analisis"]["beta_max"] == 1),
        "testigo_aiohttp_C2_0_beta_0": (
            testigo["aiohttp"]["analisis"]["C2"] == 0
            and testigo["aiohttp"]["analisis"]["beta_max"] == 0),
        "testigo_mismo_dag_no_ponderado": (
            testigo["mlflow"]["analisis"]["lado"] == "return_only"
            and testigo["aiohttp"]["analisis"]["lado"] == "return_only"
            and testigo["mlflow"]["analisis"]["L"] > 0
            and testigo["aiohttp"]["analisis"]["L"] > 0),
        "wheels50_n50": len(wheels) == 50,
        "wheels50_coincide_saved": all(w["coincide_saved"] for w in wheels),
        "wheels50_identidad_beta_max": (
            wheels_resumen["beta_max_pos_vs_relay"]["FP"] == 0
            and wheels_resumen["beta_max_pos_vs_relay"]["FN"] == 0
            and wheels_resumen["relays"] == 2),
        "wheels50_identidad_w_beta_sin_lazos": (
            wheels_resumen["identidad_w_beta_sin_lazos_todas"]),
        "pypi6_saved_n6": len(pypi_primarios) == 6,
        "pypi6_global_coincide_saved": all(
            p["global_coincide_saved"] for p in pypi_primarios),
        "pypi6_global_identidad_beta": (
            pypi_saved_resumen["beta_max_pos_vs_relay"]["FP"] == 0
            and pypi_saved_resumen["beta_max_pos_vs_relay"]["FN"] == 0),
        "pypi6_inducida_0_relays": pypi_inducida_resumen["relays"] == 0,
        "pypi6_inducida_both_n3": (
            len(pypi_ind_both) == 3 and pypi_ind_both_resumen["relays"] == 0),
        "pypi90_both_inducidos_n44": (
            len(pypi90) == 44 and pypi90_resumen["relays"] == 2),
        "pypi90_identidad_beta_sin_lazos": (
            pypi90_resumen["beta_max_sin_lazos_pos_vs_relay"]["FP"] == 0
            and pypi90_resumen["beta_max_sin_lazos_pos_vs_relay"]["FN"] == 0),
        "pypi90_beta_con_lazos_2_fp_auto_lazos": (
            pypi90_resumen["beta_max_pos_vs_relay"]["FP"] == 2
            and pypi90_resumen["beta_max_pos_vs_relay"]["FN"] == 0),
    }

    veredictos = {
        "H_RELEVO_BETA": (
            "no_es_predictor_independiente_es_identidad_con_el_bit_de_relevo"
            if checks["wheels50_identidad_beta_max"]
            and checks["pypi6_inducida_0_relays"]
            else "revisar"),
        "beta_interno": (
            "sin auto-lazos, beta_max>0 <=> existe SCC de lost con |C|>=2 "
            "(identidad: 2/2 y 48/48 en 50 wheels; 2/2 y 42/42 en 44 both "
            "inducidos PyPI). Con auto-lazos hay 2 FP en los 44 both PyPI "
            "(gunicorn): un singleton con lazo tiene beta=1 aunque w=1."),
        "beta_lost_como_predictor": (
            "no: 50 wheels 2 TP / 5 FP / 43 TN; 44 both inducidos PyPI "
            "2 TP / 11 FP / 31 TN; 6 primaria inducida 0 TP / 2 FP / 4 TN"),
        "beta_cond_como_predictor": (
            "no: 50 wheels 2 TP / 19 FP / 29 TN; 44 both inducidos PyPI "
            "2 TP / 11 FP / 31 TN; 6 primaria inducida 0 TP / 5 FP / 1 TN"),
        "testigo": (
            "mlflow lost=[2] beta=1 C2=2 (relevo) vs aiohttp lost=[1] beta=0 "
            "C2=0 (terminal); mismo DAG no ponderado, distinta fibra"),
        "correccion_pypi": (
            "los 4 relevos both de la primaria PyPI (dynaconf 1, joblib 3) "
            "son artefactos de M global fuera de L; con M inducido los 6 "
            "puentes both primarios son terminales (3 siguen siendo both, 3 "
            "pasan a forward/return)"),
    }

    out = {
        "schema": "relevo-beta/1",
        "corte": "H_RELEVO_BETA",
        "fecha": "2026-12-22",
        "licencia_codigo": "GPL-3.0-or-later",
        "licencia_datos": "CC BY 4.0",
        "inputs_sha256": {
            "instrumento/fase_py.py": sha256_file(FASE_PY),
            "datos/grafos_29.json": sha256_file(GRAFOS_29),
            "datos/relevo_wheels_29.json": sha256_file(RELEVO_29),
            "datos/grafos_pypi.json": sha256_file(GRAFOS_PYPI),
            "datos/resultado_replica_pypi.json": sha256_file(RESULTADO_PYPI),
        },
        "definiciones": {
            "beta": "beta(C) = E_interno(C) - |C| + 1 dentro de cada SCC C de lost",
            "beta_lost": "rango ciclomatico no dirigido del subgrafo inducido por lost",
            "beta_cond": "rango ciclomatico no dirigido de la condensacion D de L-e",
            "familia": "multiset de (w(C), beta(C)) sobre SCCs de lost",
            "modo_inducida": "M(e) = SCC mayor de L-e (Cond(L-e) canonico)",
            "modo_global": "M(e) = SCC mayor de G-e (definicion del corte PyPI previo)",
        },
        "checks": checks,
        "todo_verde": all(checks.values()),
        "testigo": testigo,
        "wheels_29_both": {
            "resumen": wheels_resumen,
            "relays": [w for w in wheels if w["analisis"]["relay"]],
            "registros": wheels,
        },
        "pypi_primaria6_both": {
            "resumen_saved_global": pypi_saved_resumen,
            "resumen_inducida": pypi_inducida_resumen,
            "resumen_inducida_both": pypi_ind_both_resumen,
            "reclasificados_fuera_de_both": [
                {"pkg": p["pkg"], "u": p["u"], "v": p["v"],
                 "lado_inducida": p["inducida"]["lado"],
                 "C2_inducida": p["inducida"]["C2"]}
                for p in pypi_reclasificados],
            "registros": pypi_primarios,
        },
        "pypi_90_both_inducidos": {
            "resumen": pypi90_resumen,
            "registros": pypi90,
        },
        "veredictos": veredictos,
        "tiempo_s": round(time.time() - t0, 2),
    }

    print(json.dumps(checks, ensure_ascii=False, indent=2))
    print("wheels50:", json.dumps(wheels_resumen, ensure_ascii=False))
    print("pypi6 saved:", json.dumps(pypi_saved_resumen, ensure_ascii=False))
    print("pypi6 inducida:", json.dumps(pypi_inducida_resumen, ensure_ascii=False))
    print("pypi90 inducida:", json.dumps(pypi90_resumen, ensure_ascii=False))
    print("testigo mlflow beta_max:", testigo["mlflow"]["analisis"]["beta_max"],
          "C2:", testigo["mlflow"]["analisis"]["C2"])
    print("testigo aiohttp beta_max:", testigo["aiohttp"]["analisis"]["beta_max"],
          "C2:", testigo["aiohttp"]["analisis"]["C2"])
    print("veredictos:", json.dumps(veredictos, ensure_ascii=False))
    assert all(checks.values()), "checks fallidos"
    (HERE / "resultado_relevo_beta.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n")

    lineas = [
        "H_RELEVO_BETA — testigo mlflow/aiohttp + 50 both wheels_29 + 6 both PyPI primaria (+44 inducidos 90)",
        "checks: " + json.dumps(checks, ensure_ascii=False),
        "wheels50: " + json.dumps(wheels_resumen, ensure_ascii=False),
        "pypi6 saved global: " + json.dumps(pypi_saved_resumen, ensure_ascii=False),
        "pypi6 inducida: " + json.dumps(pypi_inducida_resumen, ensure_ascii=False),
        "pypi6 inducida both: " + json.dumps(pypi_ind_both_resumen, ensure_ascii=False),
        "pypi90 both inducidos: " + json.dumps(pypi90_resumen, ensure_ascii=False),
        "testigo: mlflow C2=2 beta_max=1 vs aiohttp C2=0 beta_max=0",
        "veredictos: " + json.dumps(veredictos, ensure_ascii=False),
    ]
    (HERE / "salida_relevo_beta.txt").write_text("\n".join(lineas) + "\n")
    print("OK ->", HERE / "resultado_relevo_beta.json")


if __name__ == "__main__":
    main()
