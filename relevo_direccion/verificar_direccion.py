#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""H_RELEVO_DIRECCION — ley de direccion de puentes sobre wheels_29.

Ley verificada (para todo puente e=(u,v) de L=SCC mayor, con M(e)=SCC mayor de G-e,
lost(e)=L-M(e)):
    forward_only <=> u in M(e)
    return_only  <=> v in M(e)
    both         <=> u not in M(e) and v not in M(e)
    (u in M(e) y v in M(e) imposible)

No modifica arboles sellados. Lee entradas congeladas en datos/:
  - grafos_29.json        (nodos y clases import/deferred/type; reconstruye G)
  - relevo_wheels_29.json (puentes, lado, F/R/dc/M/C2 medidos con el instrumento)
y el instrumento vendorizado en instrumento/ (fase_py v0.4.0 + modulo congelado).

Optimizacion exacta: al retirar una arista e intra-L, las SCC ajenas a L no
cambian (lema demostrado en DISENO_H_RELEVO_DIRECCION.md), asi que _scc se
calcula solo sobre el subgrafo inducido por L. La exactitud se valida contra
los dc y M sellados de los 5,780 puentes (0 tolerancia).
"""
import datetime
import hashlib
import json
import pathlib
import sys
import time
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "instrumento"))
import medir_redundancia_peeler as prev  # noqa: E402

GRAFOS = HERE / "datos" / "grafos_29.json"
RELEVO = HERE / "datos" / "relevo_wheels_29.json"
FASES = ("import", "deferred", "type")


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
    return nodos, clases, all_e, ady


def scc_mayor_base(cs):
    if not cs:
        return []
    return min(cs, key=clave_scc)


def elegir_M(cs_L, max_outside):
    cands = list(cs_L)
    if max_outside is not None:
        cands.append(max_outside)
    if not cands:
        return set()
    return set(min(cands, key=clave_scc))


def condensacion(adyL, base, u, v, cs_L):
    """Devuelve (fuente_ok, sumidero_ok, todo_desde_v, todo_hacia_u)."""
    comp = {}
    for i, c in enumerate(cs_L):
        for x in c:
            comp[x] = i
    nxt = len(cs_L)
    for x in base:
        if x not in comp:
            comp[x] = nxt
            nxt += 1
    out = [set() for _ in range(nxt)]
    inn = [set() for _ in range(nxt)]
    for a in base:
        ca = comp[a]
        for b in adyL.get(a, ()):
            if b in base and not (a == u and b == v):
                cb = comp[b]
                if ca != cb:
                    out[ca].add(cb)
                    inn[cb].add(ca)
    cv, cu = comp[v], comp[u]
    fuente_ok = len(inn[cv]) == 0
    sumidero_ok = len(out[cu]) == 0
    # alcanzabilidad desde cv
    seen = {cv}
    st = [cv]
    while st:
        x = st.pop()
        for y in out[x]:
            if y not in seen:
                seen.add(y)
                st.append(y)
    todo_desde_v = len(seen) == nxt
    # alcanzabilidad hacia cu (en el reverso)
    seen = {cu}
    st = [cu]
    while st:
        x = st.pop()
        for y in inn[x]:
            if y not in seen:
                seen.add(y)
                st.append(y)
    todo_hacia_u = len(seen) == nxt
    return fuente_ok, sumidero_ok, todo_desde_v, todo_hacia_u


def main():
    t0 = time.time()
    grafos = json.loads(GRAFOS.read_text())["paquetes"]
    relevo = json.loads(RELEVO.read_text())["paquetes"]

    por_paquete = {}
    mismatches = []
    premisas_relays = []
    tot = {
        "puentes": 0, "ley_ok": 0, "fr_ok": 0, "membresia_ok": 0,
        "relays": 0, "relays_ley_ok": 0,
        "relay_forward_only": 0, "relay_return_only": 0, "relay_both": 0,
        "relay_neither": 0, "lado_counts": Counter(),
        "uM": 0, "vM": 0, "ninguno": 0, "ambos_M": 0,
    }
    for pkg in sorted(grafos):
        if pkg not in relevo:
            continue
        nodos, clases, all_e, ady = construir_grafo(grafos[pkg])
        cs0 = prev.fp._scc(ady)
        L = scc_mayor_base(cs0)
        base = set(L)
        outside = [c for c in cs0 if c is not L]
        max_outside = min(outside, key=clave_scc) if outside else None
        adyL = {k: {w for w in v if w in base} for k, v in ady.items() if k in base}

        filas = relevo[pkg].get("puentes", [])
        n = ley = fr = mem = 0
        rel = 0
        rel_ley = 0
        c_lado = Counter()
        c_rel_pred = Counter()
        rel_por_pkg = []
        for row in filas:
            u, v = row["u"], row["v"]
            ady_e = {k: set(s) for k, s in adyL.items()}
            if v in ady_e.get(u, ()):
                ady_e[u].discard(v)
            cs_L = prev.fp._scc(ady_e)
            M = elegir_M(cs_L, max_outside)
            lost = base - M
            memb_ok = (len(lost) == row["dc"] and len(M) == row["M"])
            uM = u in M
            vM = v in M
            pred = ("forward_only" if uM else
                    ("return_only" if vM else "both"))
            lado = row["lado"]
            ok = (pred == lado) if not (uM and vM) else False
            if uM:
                f_ok = (row["F"] == row["dc"] and row["R"] == 0)
            elif vM:
                f_ok = (row["F"] == 0 and row["R"] == row["dc"])
            else:
                f_ok = (row["F"] > 0 and row["R"] > 0)
            n += 1
            mem += int(memb_ok)
            ley += int(ok)
            fr += int(f_ok)
            c_lado[lado] += 1
            tot["uM"] += int(uM)
            tot["vM"] += int(vM)
            tot["ninguno"] += int(not uM and not vM)
            tot["ambos_M"] += int(uM and vM)
            if not ok or not f_ok or not memb_ok:
                mismatches.append({
                    "pkg": pkg, "u": u, "v": v, "lado": lado, "pred": pred,
                    "F": row["F"], "R": row["R"], "dc": row["dc"], "M": row["M"],
                    "len_lost": len(lost), "len_M": len(M),
                    "uM": uM, "vM": vM, "memb_ok": memb_ok,
                })
            if row.get("C2_size", 0) > 0:
                rel += 1
                rel_ley += int(ok)
                c_rel_pred[pred] += 1
                rel_por_pkg.append((u, v, pred))
                if len(premisas_relays) < 100000:
                    fo, so, tdv, th = condensacion(adyL, base, u, v, cs_L)
                    premisas_relays.append({
                        "pkg": pkg, "u": u, "v": v, "lado": lado, "pred": pred,
                        "fuente_es_v": fo, "sumidero_es_u": so,
                        "todo_desde_v": tdv, "todo_hacia_u": th,
                        "ok": fo and so and tdv and th,
                    })

        por_paquete[pkg] = {
            "N": len(nodos), "E_all": len(all_e), "L": len(base),
            "puentes": n, "membresia_ok": mem, "ley_ok": ley, "fr_ok": fr,
            "lado_counts": dict(c_lado),
            "relays": rel, "relays_ley_ok": rel_ley,
            "relays_pred": dict(c_rel_pred),
            "relays_detalle": rel_por_pkg,
        }
        tot["puentes"] += n
        tot["ley_ok"] += ley
        tot["fr_ok"] += fr
        tot["membresia_ok"] += mem
        tot["relays"] += rel
        tot["relays_ley_ok"] += rel_ley
        tot["relay_forward_only"] += c_rel_pred.get("forward_only", 0)
        tot["relay_return_only"] += c_rel_pred.get("return_only", 0)
        tot["relay_both"] += c_rel_pred.get("both", 0)
        tot["relay_neither"] += c_rel_pred.get("neither", 0)
        tot["lado_counts"].update(c_lado)
        print(f"{pkg:16s} puentes={n:5d} ley={ley:5d} memb={mem:5d} "
              f"relays={rel:3d} {dict(c_rel_pred)} t={time.time()-t0:.1f}s",
              flush=True)

    # paquetes donde fallaba c2_implies_forward_only (relay no forward_only)
    fallan_forward = {
        pkg: [x for x in v["relays_detalle"] if x[2] != "forward_only"]
        for pkg, v in por_paquete.items() if v["relays_pred"].get("return_only") or v["relays_pred"].get("both")
    }

    premisas_ok = sum(1 for x in premisas_relays if x["ok"])
    checks = {
        "5_780_puentes": tot["puentes"] == 5780,
        "ley_5780_de_5780": tot["ley_ok"] == tot["puentes"] == 5780,
        "fr_5780_de_5780": tot["fr_ok"] == tot["puentes"] == 5780,
        "membresia_5780_de_5780": tot["membresia_ok"] == tot["puentes"] == 5780,
        "38_relays": tot["relays"] == 38,
        "relays_ley_38_de_38": tot["relays_ley_ok"] == 38,
        "reparto_relays_29_7_2": (
            tot["relay_forward_only"] == 29
            and tot["relay_return_only"] == 7
            and tot["relay_both"] == 2
            and tot["relay_neither"] == 0),
        "interestriccion_uM_vM_imposible": tot["ambos_M"] == 0,
        "paquetes_contraejemplo_exactos": sorted(fallan_forward) == [
            "anthropic", "dagster", "huggingface_hub", "mlflow", "pinecone"],
        "premisas_teorema_relays_38_de_38": (
            len(premisas_relays) == 38 and premisas_ok == 38),
        "cero_mismatches": len(mismatches) == 0,
    }

    out = {
        "schema": "relevo-direccion/1",
        "corte": "H_RELEVO_DIRECCION",
        "fecha": datetime.date.today().isoformat(),
        "licencia_codigo": "GPL-3.0-or-later",
        "licencia_datos": "CC BY 4.0",
        "inputs_sha256": {
            "datos/grafos_29.json": sha256_file(GRAFOS),
            "datos/relevo_wheels_29.json": sha256_file(RELEVO),
            "instrumento/fase_py.py": sha256_file(HERE / "instrumento" / "fase_py.py"),
        },
        "ley": {
            "enunciado": (
                "Para todo puente e=(u,v) de L=SCC mayor, con M(e)=SCC mayor de G-e, "
                "lost=L-M: forward_only<=>u in M; return_only<=>v in M; "
                "both<=>u not in M and v not in M; (u,v in M) imposible."),
            "equivalencia_FR": (
                "u in M: F=dc,R=0; v in M: F=0,R=dc; ninguno: F>0 y R>0"),
        },
        "resumen": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in tot.items()},
        "checks": checks,
        "todo_verde": all(checks.values()),
        "paquetes_donde_falla_forward_only": fallan_forward,
        "premisas_teorema_relays": {
            "n": len(premisas_relays), "ok": premisas_ok,
            "detalle": premisas_relays,
        },
        "por_paquete": por_paquete,
        "mismatches": mismatches,
        "tiempo_s": round(time.time() - t0, 1),
    }
    (HERE / "resultado_relevo_direccion.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    L = []
    L.append("H_RELEVO_DIRECCION — ley de direccion sobre wheels_29")
    L.append(f"puentes={tot['puentes']}  ley_ok={tot['ley_ok']}  "
             f"fr_ok={tot['fr_ok']}  membresia_ok={tot['membresia_ok']}")
    L.append(f"uM={tot['uM']}  vM={tot['vM']}  ninguno={tot['ninguno']}  "
             f"ambos_M={tot['ambos_M']}")
    L.append(f"relays={tot['relays']}  forward_only={tot['relay_forward_only']}  "
             f"return_only={tot['relay_return_only']}  both={tot['relay_both']}  "
             f"neither={tot['relay_neither']}")
    L.append("checks: " + json.dumps(checks, ensure_ascii=False))
    L.append("paquetes contraejemplo (relays no forward_only): " +
             json.dumps(fallan_forward, ensure_ascii=False))
    L.append(f"premisas del teorema en relays: {premisas_ok}/{len(premisas_relays)}")
    txt = "\n".join(L) + "\n"
    (HERE / "salida_relevo_direccion.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
