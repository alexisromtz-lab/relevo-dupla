#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""¿La discrepancia M_global != M_inducida toca algún puente de wheels_29?

Contexto. `investigacion-relevo-tasa-both` demostró, en los 90 paquetes PyPI,
que `M(e)` tiene dos definiciones incompatibles cuando el grafo padre tiene
SCCs no triviales fuera de `L = SCC mayor`:

    M_G(e)   = SCC mayor de G - e        (definición "global", la guardada)
    M_L(e)   = SCC mayor de L - e        (definición "inducida", la canónica)

En PyPI divergen en 7/587 puentes y eso convierte el pico `both` primario de
`4/6` a `0/3`. Este script hace el chequeo barato que falta: repetir la
comparación sobre los 5,780 puentes de `wheels_29`, sin red y sin paquetes
nuevos.

Lema usado (exacto, ya demostrado en DISENO_H_RELEVO_DIRECCION.md): retirar
una arista intra-L no cambia las SCC ajenas a L. Por tanto

    SCC(G - e) = SCC(L - e)  ∪  {C : C SCC de G, C ∩ L = ∅}

y `M_G(e)` se obtiene comparando `M_L(e)` contra el mayor SCC externo
`max_outside` bajo la clave `(-|C|, min nodo)`. Es decir: no hace falta
recalcular el grafo completo por puente, basta `SCC(L - e)` y comparar.

Salidas: `resultado_wheels29_m_induced.json`, `salida_wheels29_m_induced.txt`.
Cero red, cero float, cero reloj. Lectura de entradas congeladas.
"""
import hashlib
import json
import pathlib
import sys
import time
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
RAIZ = HERE.parent
SALIDA_5 = RAIZ
sys.path.insert(0, str(SALIDA_5 / "relevo_direccion" / "instrumento"))
import fase_py as fp  # noqa: E402

GRAFOS = SALIDA_5 / "relevo_direccion" / "datos" / "grafos_29.json"
RELEVO = SALIDA_5 / "relevo_direccion" / "datos" / "relevo_wheels_29.json"

FASES = ("import", "deferred", "type")
FECHA = "2026-12-28"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clave_scc(c):
    return (-len(c), c[0] if c else "")


def construir_grafo(p):
    nodos = set(p["nodos"])
    clases = {c: set(map(tuple, p["clases"][c])) for c in FASES}
    all_e = set().union(*clases.values())
    ady = {}
    for o, d in all_e:
        ady.setdefault(o, set()).add(d)
        ady.setdefault(d, set())
    return nodos, all_e, ady


def mayor(comps):
    """SCC mayor bajo (-|C|, primer nodo); devuelve la lista tal cual la da
    `_scc`, para conservar el desempate exacto del corte sellado."""
    return list(min(comps, key=clave_scc)) if comps else []


def tam_c2(comps, lost):
    """`C2_size` del instrumento sellado (medir_brazo_extincion.espectro):
    tamaño del mayor SCC de G-e que **interseca** `lost`; 0 si no hay ninguno.
    """
    sizes = [len(c) for c in comps if set(c) & lost]
    return max(sizes) if sizes else 0


def main():
    t0 = time.time()
    grafos = json.loads(GRAFOS.read_text())["paquetes"]
    relevo = json.loads(RELEVO.read_text())["paquetes"]

    tot = Counter()
    divergentes = []
    relays_saved = []
    relays_ind = []
    por_paquete = {}

    for pkg in sorted(grafos):
        if pkg not in relevo:
            continue
        nodos, all_e, ady = construir_grafo(grafos[pkg])
        cs0 = fp._scc(ady)
        # L sin copiar: la identidad `c is not L` decide qué SCC son externas.
        L = min(cs0, key=clave_scc) if cs0 else []
        Lset = set(L)
        externos = [c for c in cs0 if c is not L]
        max_outside = mayor(externos)
        n_ext_no_trivial = sum(1 for c in externos if len(c) >= 2)
        adyL = {k: {w for w in v if w in Lset}
                for k, v in ady.items() if k in Lset}

        n = div_pkg = 0
        min_margen = None
        for row in relevo[pkg].get("puentes", []):
            u, v = row["u"], row["v"]
            ady_e = {k: set(s) for k, s in adyL.items()}
            if v in ady_e.get(u, ()):
                ady_e[u].discard(v)
            cs_L = fp._scc(ady_e)

            M_L = mayor(cs_L)
            cands = list(cs_L)
            if max_outside:
                cands.append(max_outside)
            M_G = mayor(cands)
            MLset, MGset = set(M_L), set(M_G)
            if max_outside:
                margen = len(M_L) - len(max_outside)
                if min_margen is None or margen < min_margen:
                    min_margen = margen

            lost_L = Lset - MLset
            lost_G = Lset - MGset
            c2_L = tam_c2(cs_L, lost_L)
            c2_G = tam_c2(cs_L, lost_G)

            # reconstrucción de lo sellado (definición global)
            mem_ok = (len(lost_G) == row["dc"] and len(M_G) == row["M"])
            c2_ok = (c2_G == row["C2_size"])
            lado_G = ("forward_only" if u in MGset else
                      ("return_only" if v in MGset else "both"))
            lado_L = ("forward_only" if u in MLset else
                      ("return_only" if v in MLset else "both"))

            n += 1
            tot["puentes"] += 1
            tot["mem_ok"] += int(mem_ok)
            tot["c2_ok"] += int(c2_ok)
            tot["lado_G_ok"] += int(lado_G == row["lado"])

            if row.get("C2_size", 0) > 0:
                relays_saved.append((pkg, u, v))
                tot["relays_saved"] += 1
                if lado_G != "forward_only":
                    tot["relays_saved_no_forward"] += 1
            if c2_L > 0:
                relays_ind.append((pkg, u, v, c2_L, c2_G))
                tot["relays_ind"] += 1
                if lado_L != "forward_only":
                    tot["relays_ind_no_forward"] += 1

            difiere = (MLset != MGset)
            if difiere:
                div_pkg += 1
                tot["divergentes"] += 1
                tot["divergentes_lado"] += int(lado_L != lado_G)
                tot["divergentes_c2"] += int(c2_L != c2_G)
                tot["divergentes_relay_bit"] += int((c2_L > 0) != (c2_G > 0))
                divergentes.append({
                    "pkg": pkg, "u": u, "v": v,
                    "MAX_OUTSIDE": len(max_outside),
                    "M_L": len(M_L), "M_G": len(M_G),
                    "lado_saved": row["lado"],
                    "lado_global": lado_G, "lado_inducido": lado_L,
                    "C2_saved": row["C2_size"],
                    "C2_global": c2_G, "C2_inducido": c2_L,
                    "relay_saved": row["C2_size"] > 0,
                    "relay_inducido": c2_L > 0,
                })
                print(f"  DIVERGE {pkg}: {u} -> {v} | M_L={len(M_L)} "
                      f"M_G={len(M_G)} (outside={len(max_outside)}) | "
                      f"{lado_G} -> {lado_L} | C2 {c2_G} -> {c2_L}", flush=True)

        if n:
            por_paquete[pkg] = {
                "L": len(L), "externos_no_triviales": n_ext_no_trivial,
                "max_outside": len(max_outside),
                "puentes": n, "divergentes": div_pkg,
                "margen_min_M_L_menos_max_outside": min_margen,
            }
        print(f"{pkg:16s} puentes={n:5d} L={len(L):5d} ext={n_ext_no_trivial:3d} "
              f"max_out={len(max_outside):3d} div={div_pkg:3d} "
              f"t={time.time() - t0:.1f}s", flush=True)

    # identidad bajo la definición inducida: C2>0 <=> hay SCC perdida de |C|>=2
    identidad_ind = sum(
        1 for pkg, u, v, c2_L, _ in relays_ind if c2_L > 0)

    checks = {
        "5_780_puentes": tot["puentes"] == 5780,
        "M_global_reproduce_M_y_dc_5780_de_5780": tot["mem_ok"] == 5780,
        "C2_global_reproduce_C2_sellado_5780_de_5780": tot["c2_ok"] == 5780,
        "lado_global_reproduce_lado_sellado_5780_de_5780":
            tot["lado_G_ok"] == 5780,
        "38_relays_sellados": tot["relays_saved"] == 38,
        "reparto_relays_29_7_2_bajo_global":
            tot["relays_saved"] == 38 and tot["relays_saved_no_forward"] == 9,
        "identidad_relay_inducida": identidad_ind == tot["relays_ind"],
    }

    out = {
        "schema": "wheels29-m-induced/1",
        "corte": "CHEQUEO_M_GLOBAL_VS_INDUCIDA_WHEELS_29",
        "fecha": FECHA,
        "pregunta": (
            "¿La diferencia de definición M_G (SCC mayor de G-e) vs M_L "
            "(SCC mayor de L-e), que en PyPI mueve 7/587 puentes y el pico "
            "both de 4/6 a 0/3, altera algún registro de wheels_29?"),
        "licencia_codigo": "GPL-3.0-or-later",
        "licencia_datos": "CC BY 4.0",
        "inputs_sha256": {
            "relevo_direccion/datos/grafos_29.json": sha256_file(GRAFOS),
            "relevo_direccion/datos/relevo_wheels_29.json": sha256_file(RELEVO),
            "relevo_direccion/instrumento/fase_py.py":
                sha256_file(SALIDA_5 / "relevo_direccion" / "instrumento" / "fase_py.py"),
        },
        "resumen": dict(tot),
        "paquetes_con_scc_externa": {
            k: v for k, v in por_paquete.items()
            if v["externos_no_triviales"] > 0
        },
        "por_paquete": por_paquete,
        "divergentes": divergentes,
        "relays_bajo_inducida": [
            {"pkg": p, "u": u, "v": v, "C2_inducido": a, "C2_global": b}
            for p, u, v, a, b in relays_ind
        ],
        "checks": checks,
        "todo_verde": all(checks.values()),
        "veredicto": ("sin efecto" if tot["divergentes"] == 0
                      else "efecto localizado"),
    }
    (HERE / "resultado_wheels29_m_induced.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n")

    Ls = [
        "CHEQUEO — M_global vs M_inducida sobre wheels_29 (5,780 puentes)",
        f"puentes={tot['puentes']}  M_global_ok={tot['mem_ok']}  "
        f"C2_ok={tot['c2_ok']}  lado_ok={tot['lado_G_ok']}",
        f"paquetes con SCC externa no trivial: "
        f"{len(out['paquetes_con_scc_externa'])}/29",
        f"puentes donde M_G != M_L: {tot['divergentes']}",
        f"de ellos cambian lado: {tot['divergentes_lado']}  "
        f"cambian C2: {tot['divergentes_c2']}  "
        f"cambian el bit relay: {tot['divergentes_relay_bit']}",
        f"relays sellados (global)={tot['relays_saved']}  "
        f"relays inducidos={tot['relays_ind']}",
        f"veredicto: {out['veredicto']}",
        "checks: " + json.dumps(checks, ensure_ascii=False),
        f"TODO_VERDE={out['todo_verde']}",
    ]
    (HERE / "salida_wheels29_m_induced.txt").write_text("\n".join(Ls) + "\n")
    print("\n".join(Ls))
    return 0 if out["todo_verde"] else 1


if __name__ == "__main__":
    sys.exit(main())
