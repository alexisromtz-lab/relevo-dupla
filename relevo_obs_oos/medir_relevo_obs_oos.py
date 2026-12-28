#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""H_RELEVO_OBS — prueba fuera de muestra con los estados independientes cohorte:*.

Mide relay_rate_links con el instrumento congelado sobre los grafos de
`datos/fuente_estados65_min.json.gz` y lo contrasta con delta_obs_jaccard
sellado en `datos/resultado_orto_3e.json`. Muestra primaria: cohorte:* con
dom=deferred. No modifica arboles sellados.
"""
import datetime
import gzip
import hashlib
import itertools
import json
import math
import pathlib
import random
import sys
import time
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "instrumento"))
import medir_redundancia_peeler as prev  # noqa: E402

ESTADOS = HERE / "datos" / "fuente_estados65_min.json.gz"
ORTO = HERE / "datos" / "resultado_orto_3e.json"
FASES = ("import", "deferred", "type")
SEED = 20261222


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clave_scc(c):
    return (-len(c), c[0] if c else "")


def spearman(xs, ys):
    n = len(xs)
    if n < 2:
        return None

    def rk(v):
        o = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i + 1
            while j < n and v[o[j]] == v[o[i]]:
                j += 1
            for k in range(i, j):
                r[o[k]] = (i + j + 1) / 2.0
            i = j
        return r

    rx, ry = rk(xs), rk(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def medir_estado(x):
    nodos = set(x["nodos"])
    clases = {c: set(map(tuple, x["clases"][c])) for c in FASES}
    all_e = set().union(*clases.values())
    ady = {}
    for o, d in all_e:
        ady.setdefault(o, set()).add(d)
        ady.setdefault(d, set())
    cs0 = prev.fp._scc(ady)
    if not cs0:
        return {"bridges": 0, "links": 0, "relay_links": None, "relay_rate": None,
                "terminal": 0, "relay": 0, "validacion_dc_ok": True,
                "N": len(nodos), "E_all": len(all_e), "L": 0}
    L = min(cs0, key=clave_scc)
    base = set(L)
    outside = [c for c in cs0 if c is not L]
    max_out = min(outside, key=clave_scc) if outside else None
    adyL = {k: {w for w in v if w in base} for k, v in ady.items() if k in base}

    pf = prev.mn.fast_puentes(all_e, nodos)
    puentes = pf["puentes"]
    filas = []
    dc_ok = True
    for u, v, dc in puentes:
        ady_e = {k: set(s) for k, s in adyL.items()}
        if v in ady_e.get(u, ()):
            ady_e[u].discard(v)
        csL = prev.fp._scc(ady_e)
        cands = list(csL) + ([max_out] if max_out is not None else [])
        M = set(min(cands, key=clave_scc)) if cands else set()
        lost = base - M
        if len(lost) != dc:
            dc_ok = False
        # terminal <=> lost no contiene SCC de tamano > 1
        lost_comps = [c for c in csL if set(c) != M]
        terminal = len(lost_comps) == 0
        filas.append((u, v, terminal))

    term_by = {(u, v): t for u, v, t in filas}
    byu = defaultdict(list)
    for u, v, _t in filas:
        byu[u].append(v)
    links = []
    for u, v, _t in filas:
        for w in byu.get(v, ()):
            if (u, v) != (v, w):
                links.append(((u, v), (v, w)))
    relay_links = sum(1 for a, b in links
                      if not (term_by[a] and term_by[b]))
    terminal = sum(1 for _, _, t in filas if t)
    relay = len(filas) - terminal
    return {
        "N": len(nodos), "E_all": len(all_e), "L": len(base),
        "bridges": len(puentes), "terminal": terminal, "relay": relay,
        "links": len(links), "relay_links": relay_links,
        "relay_rate": (round(relay_links / len(links), 6) if links else None),
        "relay_rate_puentes": (round(relay / len(puentes), 6) if puentes else None),
        "validacion_dc_ok": dc_ok,
    }


def main():
    t0 = time.time()
    estados = json.load(gzip.open(ESTADOS))["estados"]
    orto = json.loads(ORTO.read_text())
    met = {x["id"]: x for x in orto["metricas"] if x.get("corpus") == "estados65"}

    cohorte = [x for x in estados if x["id"].startswith("cohorte:")]
    result = {}
    for x in sorted(cohorte, key=lambda z: z["id"]):
        t1 = time.time()
        rec = medir_estado(x)
        m = met[x["id"]]
        rec.update({
            "id": x["id"], "pkg": x.get("pkg"), "dom": m["dom"],
            "delta_obs_jaccard": m["delta_obs_jaccard"],
            "phi_ciclos": m.get("phi_ciclos"),
            "cycles_rt_L2_L4": m.get("cycles_rt_L2_L4"),
            "tiempo_s": round(time.time() - t1, 2),
        })
        result[x["id"]] = rec
        print(f"{x['id']:20s} dom={m['dom']:9s} L={rec['L']:4d} "
              f"puentes={rec['bridges']:4d} links={rec['links']:4d} "
              f"relay_links={rec['relay_links']} rr={rec['relay_rate']} "
              f"dJ={m['delta_obs_jaccard']:.6f} t={rec['tiempo_s']}s",
              flush=True)

    prim_ids = sorted(i for i, r in result.items()
                      if r["dom"] == "deferred")
    prim = [result[i] for i in prim_ids]
    evaluables = [r for r in prim if r["relay_rate"] is not None]
    xs = [r["relay_rate"] for r in evaluables]
    ys = [r["delta_obs_jaccard"] for r in evaluables]
    rho = spearman(xs, ys)
    # permutacion exacta (n=6 -> 720)
    perms = list(itertools.permutations(ys))
    ge = sum(1 for p in perms
             if spearman(xs, p) is not None
             and abs(spearman(xs, p)) >= abs(rho) - 1e-12) if rho is not None else 0
    p_exact = (ge / len(perms)) if perms else None
    # bootstrap por pares (10,000)
    rng = random.Random(SEED)
    boots = []
    n = len(xs)
    if n >= 2 and rho is not None:
        for _ in range(10000):
            idx = [rng.randrange(n) for _ in range(n)]
            r = spearman([xs[i] for i in idx], [ys[i] for i in idx])
            if r is not None:
                boots.append(r)
    boots.sort()
    ci = ([boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]]
          if boots else None)
    # AUC binaria (rr>0 vs rr=0)
    pos = [r["delta_obs_jaccard"] for r in evaluables if r["relay_rate"] > 0]
    neg = [r["delta_obs_jaccard"] for r in evaluables if r["relay_rate"] == 0]
    auc = None
    if pos and neg:
        auc = sum(1 for a in pos for b in neg if a > b) / (len(pos) * len(neg))

    cubre_cero = ci is not None and ci[0] <= 0 <= ci[1]
    falsador = (rho is not None and rho <= 0) or cubre_cero
    checks = {
        "muestra_primaria_6": len(prim_ids) == 6,
        "primaria_todos_cohorte": all(i.startswith("cohorte:") for i in prim_ids),
        "sin_overlap_nombres_wheels_29": not (
            {result[i]["pkg"] for i in prim_ids}
            & {"aiohttp", "anthropic", "celery", "cohere", "dagster",
               "databricks-sdk", "dbt-core", "fastapi", "gradio", "httpx",
               "huggingface_hub", "jupyter_server", "mercadopago", "mlflow",
               "nbconvert", "openai", "pinecone", "prefect", "qdrant-client",
               "safetensors", "sentry-sdk", "sqlalchemy", "starlette", "stripe",
               "tokenizers", "tornado", "twilio", "uvicorn", "wandb"}),
        "evaluables_6": len(evaluables) == 6,
        "dc_ok_todos": all(r["validacion_dc_ok"] for r in result.values()),
        "prediccion_signo_positivo": (rho is not None and rho > 0),
        "prediccion_auc_ge_075": (auc is not None and auc >= 0.75),
        "falsador_no_dispara": not falsador,
    }
    out = {
        "schema": "relevo-obs-oos/1",
        "corte": "H_RELEVO_OBS_FUERA_DE_MUESTRA",
        "fecha": datetime.date.today().isoformat(),
        "licencia_codigo": "GPL-3.0-or-later",
        "licencia_datos": "CC BY 4.0",
        "inputs_sha256": {
            "datos/fuente_estados65_min.json.gz": sha256_file(ESTADOS),
            "datos/resultado_orto_3e.json": sha256_file(ORTO),
            "instrumento/fase_py.py": sha256_file(HERE / "instrumento" / "fase_py.py"),
        },
        "muestra_primaria": prim_ids,
        "resultado_primario": {
            "n": len(evaluables),
            "rr": xs, "delta_obs_jaccard": ys,
            "rho_spearman": rho,
            "p_perm_exacta_2colas": p_exact,
            "n_permutaciones": len(perms),
            "bootstrap_ic95": ci,
            "bootstrap_seed": SEED,
            "bootstrap_n": len(boots),
            "auc_rr_pos_vs_cero": auc,
            "n_pos": len(pos), "n_cero": len(neg),
            "falsador_dispara": falsador,
        },
        "checks": checks,
        "todo_verde": all(checks.values()),
        "estados": result,
        "tiempo_s": round(time.time() - t0, 1),
    }
    (HERE / "resultado_relevo_obs_oos.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    L = []
    L.append("H_RELEVO_OBS fuera de muestra — cohorte:* deferred (n=6)")
    L.append("id                  rr         delta_obs")
    for r in sorted(evaluables, key=lambda z: -(z["relay_rate"] or 0)):
        L.append(f"{r['id']:20s} {r['relay_rate']!s:>9.6s}  {r['delta_obs_jaccard']:.6f}")
    L.append(f"rho={rho}  p_exacta={p_exact}  IC95_bootstrap={ci}")
    L.append(f"AUC(rr>0 vs rr=0)={auc}  pos={len(pos)} cero={len(neg)}")
    L.append(f"falsador_dispara={falsador}")
    L.append("checks: " + json.dumps(checks, ensure_ascii=False))
    txt = "\n".join(L) + "\n"
    (HERE / "salida_relevo_obs_oos.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
