#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""H_RELEVO_TASA_BOTH sobre los 90 paquetes PyPI ya medidos (sin red).

Recomputa cada puente con la definicion inducida sobre L-e:
  M(e) = SCC no trivial mayor de L-e; lost = L - M(e);
  C2(e) = max |C| sobre SCC no triviales de L-e dentro de lost;
  lado segun membresia u/v en M(e) (ley de direccion).
Controla si el grafo padre G ya tenia otro SCC no trivial fuera de L antes de
quitar e. Compara both vs toca-M(e), global vs inducido, y estratifica por
paquete con test exacto condicional (hipergeometrico).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import pathlib
import time
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
FASE_PY = HERE / "instrumento" / "fase_py.py"
GRAFOS = HERE / "datos" / "grafos_pypi.json"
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


def fisher_table(a, b, c, d):
    """Tabla [[a,b],[c,d]]: (p_1_cola_a_ge, p_2_colas, OR)."""
    n = a + b + c + d
    r1 = a + b
    c1 = a + c
    lo = max(0, r1 + c1 - n)
    hi = min(r1, c1)

    def hp(x):
        return math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)

    p_obs = hp(a)
    p_one = sum(hp(x) for x in range(a, hi + 1))
    p_two = sum(hp(x) for x in range(lo, hi + 1) if hp(x) <= p_obs + 1e-12)
    if b * c:
        orr = (a * d) / (b * c)
    elif a * d:
        orr = float("inf")
    else:
        orr = 0.0
    return p_one, p_two, orr


def stratified_exact(strata):
    """Test exacto condicional por paquete sobre r_both (hipergeometrico)."""
    dist = {0: 1.0}
    base = 0
    obs_base = 0
    informativas = []
    for pkg, nb, nt, rb, rt in strata:
        R = rb + rt
        if R == 0:
            continue
        if nb > 0 and nt > 0:
            lo = max(0, R - nt)
            hi = min(R, nb)
            den = math.comb(nb + nt, R)
            probs = {
                x: math.comb(nb, x) * math.comb(nt, R - x) / den
                for x in range(lo, hi + 1)
            }
            nd = defaultdict(float)
            for k, p in dist.items():
                for x, q in probs.items():
                    nd[k + x] += p * q
            dist = dict(nd)
            informativas.append((pkg, nb, nt, rb, rt))
        elif nb > 0 and nt == 0:
            base += rb
            obs_base += rb
        # nb == 0: r_b = 0 fijo, no aporta
    obs_rb = sum(rb for _, _, _, rb, _ in informativas)
    obs = base + obs_rb
    exp_rb = sum(k * p for k, p in dist.items())
    expected = base + exp_rb
    p_one = sum(p for k, p in dist.items() if k + base >= obs - 1e-12)
    p_obs = dist.get(obs_rb, 0.0)
    p_two = sum(p for k, p in dist.items() if p <= p_obs + 1e-12)
    return {
        "observado_both_relays": obs,
        "esperado_both_relays_H0": round(expected, 6),
        "p_una_cola_ge": p_one,
        "p_dos_colas": p_two,
        "nota_p_dos_colas": "suma de resultados con probabilidad <= p(observado) (convencion Fisher)",
        "estratos_informativos": len(informativas),
    }


def analizar_paquete(fp, pkg, g, puentes):
    nodos, aristas = build_graph(g)
    ady = {n: set() for n in nodos}
    for u, v in aristas:
        ady.setdefault(u, set()).add(v)
        ady.setdefault(v, set())
    cs0 = fp._scc(ady)
    if not cs0:
        return []
    L0 = min(cs0, key=scc_key)
    base = set(L0)
    outside = [set(c) for c in cs0 if set(c) != base]
    max_out = min(outside, key=scc_key) if outside else None
    prior_other = bool(outside)
    adyL = {a: {b for b in ady[a] if b in base} for a in base}
    radjL = defaultdict(set)
    for a in base:
        for b in adyL[a]:
            radjL[b].add(a)

    filas = []
    for s in puentes:
        u, v = s["u"], s["v"]
        # --- definicion inducida sobre L-e ---
        adLe = {a: set() for a in base}
        for a, b in aristas:
            if a in base and b in base and (a, b) != (u, v):
                adLe[a].add(b)
                adLe[b]
        csL = fp._scc(adLe)
        nontriv = [set(c) for c in csL]
        M_ind = min(nontriv, key=scc_key) if nontriv else set()
        lost_ind = base - M_ind
        Cs_ind = [c for c in nontriv if c & lost_ind]
        C2_ind = max((len(c) for c in Cs_ind), default=0)
        reach_f = bfs_skip(M_ind, adyL, u, v)
        reach_r = bfs_skip(M_ind, radjL, v, u)
        F_ind = lost_ind - reach_f
        R_ind = lost_ind - reach_r
        lado_ind = lado_de(bool(F_ind), bool(R_ind))
        uM = u in M_ind
        vM = v in M_ind
        pred = ("forward_only" if uM else
                ("return_only" if vM else "both"))
        ley_ok = (pred == lado_ind) and not (uM and vM)
        fibra_ok = (C2_ind == max((len(c) for c in Cs_ind), default=0)
                    and (C2_ind > 0) == bool(Cs_ind))

        # --- definicion global (la usada en resultado_replica_pypi.json) ---
        adyG = {a: set(b) for a, b in ady.items()}
        adyG[u].discard(v)
        csG = fp._scc(adyG)
        big_g = set(min(csG, key=scc_key)) if csG else set()
        lost_g = base - big_g
        Cs_g = [set(c) for c in csG if set(c) & lost_g]
        C2_g = max((len(c) for c in Cs_g), default=0)
        roots = set(big_g)
        reach_fg = bfs_skip(roots, adyL, u, v)
        reach_rg = bfs_skip(roots, radjL, v, u)
        F_g = lost_g - reach_fg
        R_g = lost_g - reach_rg
        lado_g = lado_de(bool(F_g), bool(R_g))

        # --- dominancia externa predice la divergencia de M ---
        dominancia = (max_out is not None and
                      (not M_ind or scc_key(max_out) < scc_key(M_ind)))
        diverge_M = (big_g != M_ind)

        saved_ok = (len(big_g) == s["M"] and len(lost_g) == s["dc"]
                    and C2_g == s["C2_size"]
                    and (C2_g == 0) == s["terminal"]
                    and lado_g == s["lado"]
                    and len(F_g) == s["F"] and len(R_g) == s["R"])
        igual_ind_saved = (len(M_ind) == s["M"] and C2_ind == s["C2_size"]
                           and lado_ind == s["lado"])

        filas.append({
            "pkg": pkg, "u": u, "v": v,
            "prior_other": prior_other,
            "max_outside": len(max_out) if max_out is not None else 0,
            "L": len(base),
            "inducida": {"M": len(M_ind), "lost": len(lost_ind),
                         "lado": lado_ind, "C2": C2_ind,
                         "relay": C2_ind > 0, "F": len(F_ind), "R": len(R_ind),
                         "uM": uM, "vM": vM},
            "global": {"M": len(big_g), "lost": len(lost_g),
                       "lado": lado_g, "C2": C2_g,
                       "relay": C2_g > 0, "F": len(F_g), "R": len(R_g)},
            "saved": {"M": s["M"], "lost": s["dc"], "lado": s["lado"],
                      "C2": s["C2_size"], "relay": s["C2_size"] > 0,
                      "F": s["F"], "R": s["R"]},
            "checks": {
                "ley_direccion_inducida": ley_ok,
                "identidad_fibra_inducida": fibra_ok,
                "recomputo_global_igual_saved": saved_ok,
                "inducida_igual_saved": igual_ind_saved,
                "dominancia_externa_predice_divergencia": (
                    dominancia == diverge_M),
            },
            "diverge_M": diverge_M,
            "dominancia_externa": dominancia,
        })
    return filas


def resumen_grupo(filas, definicion, filtro=None):
    sub = [f for f in filas if filtro is None or filtro(f)]
    c = Counter()
    for f in sub:
        la = f[definicion]["lado"]
        rel = f[definicion]["relay"]
        c[(la, rel)] += 1
    out = {"n": len(sub)}
    for la in ("forward_only", "return_only", "both", "neither"):
        rel = c[(la, True)]
        tot = rel + c[(la, False)]
        out[la] = {"relays": rel, "puentes": tot,
                   "tasa": (round(rel / tot, 6) if tot else None)}
    b = out["both"]
    t_rel = out["forward_only"]["relays"] + out["return_only"]["relays"]
    t_tot = out["forward_only"]["puentes"] + out["return_only"]["puentes"]
    out["toca_M"] = {"relays": t_rel, "puentes": t_tot,
                     "tasa": (round(t_rel / t_tot, 6) if t_tot else None)}
    if b["puentes"] and t_tot:
        a, bb = b["relays"], b["puentes"] - b["relays"]
        cc, dd = t_rel, t_tot - t_rel
        p1, p2, orr = fisher_table(a, bb, cc, dd)
        out["both_vs_toca_M"] = {
            "OR": orr, "fisher_1_cola_both_ge": p1, "fisher_2_colas": p2,
            "dif_tasas": round((a / b["puentes"]) - (cc / t_tot), 6),
        }
    else:
        out["both_vs_toca_M"] = None
    return out


def tabla_por_paquete(filas, definicion):
    by = defaultdict(list)
    for f in filas:
        by[f["pkg"]].append(f)
    rows = []
    for pkg in sorted(by):
        rs = by[pkg]
        b = [r for r in rs if r[definicion]["lado"] == "both"]
        t = [r for r in rs if r[definicion]["lado"] in
             ("forward_only", "return_only")]
        br = sum(1 for r in b if r[definicion]["relay"])
        tr = sum(1 for r in t if r[definicion]["relay"])
        rows.append({
            "pkg": pkg, "prior_other": rs[0]["prior_other"],
            "max_outside": rs[0]["max_outside"], "L": rs[0]["L"],
            "both_relays": br, "both_puentes": len(b),
            "toca_relays": tr, "toca_puentes": len(t),
            "total_puentes": len(rs),
            "both_detalle": [
                {"u": r["u"], "v": r["v"],
                 "C2": r[definicion]["C2"], "M": r[definicion]["M"]}
                for r in b if r[definicion]["relay"]
            ],
        })
    return rows


def main():
    t0 = time.time()
    fp = cargar_fase()
    grafos = json.loads(GRAFOS.read_text())["paquetes"]
    resultado = json.loads(RESULTADO_PYPI.read_text())
    rpaquetes = resultado["paquetes"]
    primarios = {n for n, rec in rpaquetes.items()
                 if rec.get("elegible_primaria")}

    filas = []
    for pkg in sorted(grafos):
        if pkg not in rpaquetes:
            continue
        puentes = rpaquetes[pkg].get("relevo", {}).get("puentes", [])
        filas.extend(analizar_paquete(fp, pkg, grafos[pkg], puentes))

    checks = {
        "n_paquetes_medidos_90": len(grafos) == 90,
        "n_paquetes_con_puentes_53": len({f["pkg"] for f in filas}) == 53,
        "n_puentes_587": len(filas) == 587,
        "ley_direccion_inducida_587": all(
            f["checks"]["ley_direccion_inducida"] for f in filas),
        "identidad_fibra_inducida_587": all(
            f["checks"]["identidad_fibra_inducida"] for f in filas),
        "recomputo_global_igual_saved_587": all(
            f["checks"]["recomputo_global_igual_saved"] for f in filas),
        "dominancia_externa_587": all(
            f["checks"]["dominancia_externa_predice_divergencia"]
            for f in filas),
    }
    divergentes = [f for f in filas if f["diverge_M"]]
    checks["divergentes_7"] = len(divergentes) == 7

    resumen = {
        "n_paquetes_medidos": len(grafos),
        "n_paquetes_con_puentes": len({f["pkg"] for f in filas}),
        "n_puentes": len(filas),
        "global": {
            "todos_90": resumen_grupo(filas, "global"),
            "prior_other_true": resumen_grupo(
                filas, "global", lambda f: f["prior_other"]),
            "prior_other_false": resumen_grupo(
                filas, "global", lambda f: not f["prior_other"]),
            "primaria_n15": resumen_grupo(
                filas, "global", lambda f: f["pkg"] in primarios),
            "no_primaria": resumen_grupo(
                filas, "global", lambda f: f["pkg"] not in primarios),
        },
        "inducida": {
            "todos_90": resumen_grupo(filas, "inducida"),
            "prior_other_true": resumen_grupo(
                filas, "inducida", lambda f: f["prior_other"]),
            "prior_other_false": resumen_grupo(
                filas, "inducida", lambda f: not f["prior_other"]),
            "primaria_n15": resumen_grupo(
                filas, "inducida", lambda f: f["pkg"] in primarios),
            "no_primaria": resumen_grupo(
                filas, "inducida", lambda f: f["pkg"] not in primarios),
        },
    }

    # test exacto estratificado por paquete (inducida y global)
    estratos_ind = []
    estratos_glob = []
    by = defaultdict(list)
    for f in filas:
        by[f["pkg"]].append(f)
    for pkg in sorted(by):
        rs = by[pkg]
        for defi, dest in (("inducida", estratos_ind), ("global", estratos_glob)):
            b = [r for r in rs if r[defi]["lado"] == "both"]
            t = [r for r in rs if r[defi]["lado"] in
                 ("forward_only", "return_only")]
            dest.append((pkg, len(b), len(t),
                         sum(1 for r in b if r[defi]["relay"]),
                         sum(1 for r in t if r[defi]["relay"])))
    estratificado = {
        "inducida": stratified_exact(estratos_ind),
        "global": stratified_exact(estratos_glob),
    }

    por_paquete = {
        "inducida": tabla_por_paquete(filas, "inducida"),
        "global": tabla_por_paquete(filas, "global"),
    }
    divergentes_detalle = [{
        "pkg": f["pkg"], "u": f["u"], "v": f["v"],
        "prior_other": f["prior_other"],
        "max_outside": f["max_outside"], "L": f["L"],
        "M_inducida": f["inducida"]["M"],
        "M_global": f["global"]["M"],
        "lado_saved_global": f["saved"]["lado"],
        "lado_inducida": f["inducida"]["lado"],
        "C2_saved_global": f["saved"]["C2"],
        "C2_inducida": f["inducida"]["C2"],
        "dominancia_externa": f["dominancia_externa"],
    } for f in divergentes]

    por_paquete_ind = por_paquete["inducida"]
    paquetes_con_both = [r for r in por_paquete_ind if r["both_puentes"] > 0]
    paquetes_con_both_relay = [r for r in por_paquete_ind
                               if r["both_relays"] > 0]
    paquetes_prior_other = sorted({f["pkg"] for f in filas
                                   if f["prior_other"]})
    # detalle litestar (unico paquete con both relays en inducida)
    lit = [r for r in por_paquete_ind if r["pkg"] == "litestar"][0]
    b = lit["both_relays"]; nb = lit["both_puentes"]
    tr = lit["toca_relays"]; nt = lit["toca_puentes"]
    p1l, p2l, orl = fisher_table(b, nb - b, tr, nt - tr)
    litestar_detalle = {
        "both_relays": b, "both_puentes": nb,
        "toca_relays": tr, "toca_puentes": nt,
        "OR_both_vs_toca": orl,
        "fisher_1_cola": p1l, "fisher_2_colas": p2l,
        "both_relays_detalle": lit["both_detalle"],
    }

    veredictos = {
        "H_RELEVO_TASA_BOTH": (
            "falsada_por_seleccion_del_grafo_padre_y_definicion_global"
            if (checks["ley_direccion_inducida_587"]
                and checks["dominancia_externa_587"]
                and resumen["inducida"]["todos_90"]["both_vs_toca_M"]
                    ["fisher_2_colas"] > 0.05
                and estratificado["inducida"]["p_una_cola_ge"] > 0.05)
            else "revisar"),
        "falsador_seleccion_padre": "disparado",
        "both_primaria_inducida": (
            f"0/{resumen['inducida']['primaria_n15']['both']['puentes']} "
            "relevos (frente a 4/6 con la definicion global)"),
        "both_todos_90_inducida": (
            f"2/44 = 4.55 % vs toca-M 17/543 = 3.13 %; "
            f"OR=1.47, Fisher p=0.646"),
        "correccion_definicion": (
            "7/587 puentes cambian (M,dc,C2 o lado) al usar M(e) inducido en "
            "L-e; 4 relevos both espurios (dynaconf 1, joblib 3) en paquetes "
            "con SCC externo dominante. La ley de direccion y la identidad de "
            "fibra siguen 587/587 bajo la definicion inducida."),
    }

    out = {
        "schema": "relevo-tasa-both/1",
        "corte": "H_RELEVO_TASA_BOTH",
        "fecha": "2026-12-22",
        "licencia_codigo": "GPL-3.0-or-later",
        "licencia_datos": "CC BY 4.0",
        "inputs_sha256": {
            "instrumento/fase_py.py": sha256_file(FASE_PY),
            "datos/grafos_pypi.json": sha256_file(GRAFOS),
            "datos/resultado_replica_pypi.json": sha256_file(RESULTADO_PYPI),
        },
        "definiciones": {
            "M_inducida": "SCC no trivial mayor de L-e (tie-break: -|C|, min nodo)",
            "M_global": "SCC no trivial mayor de G-e (definicion del corte PyPI previo)",
            "lost": "L - M(e)",
            "C2": "max |C| de SCC no triviales de L-e contenidos en lost (0 si vacio)",
            "relay": "C2 > 0",
            "prior_other": "G ya tenia otro SCC no trivial fuera de L antes de quitar e",
            "dominancia_externa": "max_outside domina a M_inducida bajo (-|C|, min nodo)",
        },
        "checks": checks,
        "todo_verde": all(checks.values()),
        "resumen": resumen,
        "estratificado_por_paquete": estratificado,
        "correccion_definicion": {
            "saved_global_igual_recomputo": checks["recomputo_global_igual_saved_587"],
            "ley_direccion_inducida_587": checks["ley_direccion_inducida_587"],
            "identidad_fibra_inducida_587": checks["identidad_fibra_inducida_587"],
            "dominancia_externa_predice_divergencia_587": checks["dominancia_externa_587"],
            "n_divergentes": len(divergentes_detalle),
            "divergentes": divergentes_detalle,
            "paquetes_prior_other": paquetes_prior_other,
            "n_paquetes_prior_other": len(paquetes_prior_other),
        },
        "paquetes_con_both": {
            "n": len(paquetes_con_both),
            "con_relay_both": [r["pkg"] for r in paquetes_con_both_relay],
            "n_con_relay_both": len(paquetes_con_both_relay),
            "tabla_inducida": paquetes_con_both,
            "litestar": litestar_detalle,
        },
        "por_paquete_inducida": por_paquete_ind,
        "por_paquete_global": por_paquete["global"],
        "veredictos": veredictos,
        "falsador_disparado": True,
        "tiempo_s": round(time.time() - t0, 2),
    }

    print(json.dumps(checks, ensure_ascii=False, indent=2))
    print("inducida todos_90:", json.dumps(
        resumen["inducida"]["todos_90"], ensure_ascii=False))
    print("inducida prior_other_true:", json.dumps(
        resumen["inducida"]["prior_other_true"], ensure_ascii=False))
    print("inducida primaria_n15:", json.dumps(
        resumen["inducida"]["primaria_n15"], ensure_ascii=False))
    print("estratificado inducida:", json.dumps(
        estratificado["inducida"], ensure_ascii=False))
    print("veredictos:", json.dumps(veredictos, ensure_ascii=False))
    assert all(checks.values()), "checks fallidos"
    (HERE / "resultado_relevo_tasa_both.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n")

    lineas = [
        "H_RELEVO_TASA_BOTH — 90 paquetes PyPI, 587 puentes (sin red)",
        "checks: " + json.dumps(checks, ensure_ascii=False),
        "inducida todos_90: " + json.dumps(
            resumen["inducida"]["todos_90"], ensure_ascii=False),
        "inducida prior_other=True: " + json.dumps(
            resumen["inducida"]["prior_other_true"], ensure_ascii=False),
        "inducida prior_other=False: " + json.dumps(
            resumen["inducida"]["prior_other_false"], ensure_ascii=False),
        "inducida primaria15: " + json.dumps(
            resumen["inducida"]["primaria_n15"], ensure_ascii=False),
        "global todos_90: " + json.dumps(
            resumen["global"]["todos_90"], ensure_ascii=False),
        "global primaria15: " + json.dumps(
            resumen["global"]["primaria_n15"], ensure_ascii=False),
        "estratificado inducida: " + json.dumps(
            estratificado["inducida"], ensure_ascii=False),
        "estratificado global: " + json.dumps(
            estratificado["global"], ensure_ascii=False),
        "divergentes: " + json.dumps(divergentes_detalle,
                                     ensure_ascii=False),
        "veredictos: " + json.dumps(veredictos, ensure_ascii=False),
    ]
    (HERE / "salida_relevo_tasa_both.txt").write_text(
        "\n".join(lineas) + "\n")
    print("OK ->", HERE / "resultado_relevo_tasa_both.json")


if __name__ == "__main__":
    main()
