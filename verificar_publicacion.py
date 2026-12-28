#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""Verificacion integral offline del paquete `relevo-dupla` v1.1.0 (Salida 6).

Sin red. Comprueba:
  1. Manifiestos SHA-256 de los dos bundles de v1.0.0
     (`relevo_direccion`: 6/6 y 16/16; `relevo_obs_oos`: 5/5 y 15/15) y de los
     dos cortes del adendo (`corte-tasa-both`: 6/6 y 11/11; `corte-beta`:
     6/6 y 13/13), mas el manifiesto propio del adendo (4/4).
  2. Hashes de entradas y procedencia (`fase_py.py` v0.4.0, 52585d9f...).
  3. Valores sellados de H_RELEVO_DIRECCION (5,780/5,780; 38 relevos 29/7/2/0;
     premisas 38/38; 5 paquetes contraejemplo exactos; 0 mismatches).
  4. Valores sellados de H_RELEVO_OBS fuera de muestra (n=6; IC cubre 0;
     AUC<0.75; falsador dispara; checks esperados).
  5. Adendo v1.1.0: chequeo `M_global` vs `M_inducida` sobre `wheels_29`
     (0/5,780 divergentes; 7/7 checks) y valores de los cortes integrados
     (`H_RELEVO_TASA_BOTH` falsada: `4/6 -> 0/3`, `2/44` vs `17/543`, OR 1.473;
     `H_RELEVO_BETA` identidad: 2 TP / 0 FP / 0 FN / 48 TN).
"""
import hashlib
import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
DIR = HERE / "relevo_direccion"
OBS = HERE / "relevo_obs_oos"
ADD = HERE / "addendum"
BOTH = ADD / "corte-tasa-both"
BETA = ADD / "corte-beta"
FASE_PY_SHA = "52585d9f143509c9c901d2300a55e0b47aac32f5080e68a5c96d9a3017d90152"
GRAFOS_29_SHA = "9f8f687e5e9a39ececfa76fdde50f842f6097f25a2f6de01749445e4fd176033"
RELEVO_29_SHA = "d6a19dd3cce09b8a0fcc9256c5ebbbd545532724602b7a876f5bd82d487b3533"
PAQUETES_CONTRA = ["anthropic", "dagster", "huggingface_hub", "mlflow", "pinecone"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verificar_manifiesto(base, nombre, esperadas):
    p = subprocess.run(
        ["shasum", "-a", "256", "-c", nombre],
        cwd=base, capture_output=True, text=True,
    )
    ruta = base / nombre
    n = len([x for x in ruta.read_text().splitlines() if x.strip()]) if ruta.exists() else 0
    detalle = {"rc": p.returncode, "entradas": n, "esperadas": esperadas}
    if p.returncode != 0:
        detalle["stderr"] = p.stderr.strip()[-400:]
    return (p.returncode == 0 and n == esperadas), detalle


def main():
    out = {"checks": {}, "ok": True}

    def add(nombre, ok, detalle=None):
        out["checks"][nombre] = {"ok": bool(ok), "detalle": detalle}
        out["ok"] = out["ok"] and bool(ok)

    # 1. Manifiestos de los bundles copiados
    ok, det = verificar_manifiesto(DIR, "SHA256SUMS_RELEVO_DIRECCION.txt", 6)
    add("direccion_manifiesto_corte_6_6", ok, det)
    ok, det = verificar_manifiesto(DIR, "SHA256SUMS.txt", 16)
    add("direccion_manifiesto_bundle_16_16", ok, det)
    ok, det = verificar_manifiesto(OBS, "SHA256SUMS_RELEVO_OBS_OOS.txt", 5)
    add("obs_manifiesto_corte_5_5", ok, det)
    ok, det = verificar_manifiesto(OBS, "SHA256SUMS.txt", 15)
    add("obs_manifiesto_bundle_15_15", ok, det)
    ok, det = verificar_manifiesto(BOTH, "SHA256SUMS_RELEVO_TASA_BOTH.txt", 6)
    add("tasa_both_manifiesto_corte_6_6", ok, det)
    ok, det = verificar_manifiesto(BOTH, "SHA256SUMS.txt", 11)
    add("tasa_both_manifiesto_bundle_11_11", ok, det)
    ok, det = verificar_manifiesto(BETA, "SHA256SUMS_RELEVO_BETA.txt", 6)
    add("beta_manifiesto_corte_6_6", ok, det)
    ok, det = verificar_manifiesto(BETA, "SHA256SUMS.txt", 13)
    add("beta_manifiesto_bundle_13_13", ok, det)
    ok, det = verificar_manifiesto(ADD, "SHA256SUMS_ADDENDUM.txt", 4)
    add("addendum_manifiesto_4_4", ok, det)

    # 2. Procedencia y hashes de entradas
    res_dir = json.loads((DIR / "resultado_relevo_direccion.json").read_text())
    res_obs = json.loads((OBS / "resultado_relevo_obs_oos.json").read_text())
    h_dir = {}
    for rel, esperado in res_dir["inputs_sha256"].items():
        h_dir[rel] = sha256_file(DIR / rel) == esperado
    h_obs = {}
    for rel, esperado in res_obs["inputs_sha256"].items():
        h_obs[rel] = sha256_file(OBS / rel) == esperado
    fase_ok = (
        sha256_file(DIR / "instrumento" / "fase_py.py") == FASE_PY_SHA
        and sha256_file(OBS / "instrumento" / "fase_py.py") == FASE_PY_SHA
    )
    ok_proc = bool(
        all(h_dir.values()) and all(h_obs.values()) and fase_ok
        and res_dir["inputs_sha256"].get("instrumento/fase_py.py") == FASE_PY_SHA
        and res_obs["inputs_sha256"].get("instrumento/fase_py.py") == FASE_PY_SHA
    )
    add("procedencia_y_hashes_entradas", ok_proc, {
        "direccion": h_dir, "obs": h_obs,
        "fase_py_v040_sha_ok": fase_ok, "fase_py_sha": FASE_PY_SHA,
    })

    # 3. H_RELEVO_DIRECCION
    s = res_dir["resumen"]
    c = res_dir["checks"]
    pp = res_dir["por_paquete"]
    sumas = {
        "puentes": sum(v["puentes"] for v in pp.values()),
        "ley_ok": sum(v["ley_ok"] for v in pp.values()),
        "fr_ok": sum(v["fr_ok"] for v in pp.values()),
        "membresia_ok": sum(v["membresia_ok"] for v in pp.values()),
        "relays": sum(v["relays"] for v in pp.values()),
        "relays_ley_ok": sum(v["relays_ley_ok"] for v in pp.values()),
    }
    prem = res_dir["premisas_teorema_relays"]
    contra = sorted(res_dir["paquetes_donde_falla_forward_only"])
    ok_dir = (
        res_dir["todo_verde"] is True
        and all(c.values())
        and res_dir["mismatches"] == []
        and s["puentes"] == 5780 and s["ley_ok"] == 5780
        and s["fr_ok"] == 5780 and s["membresia_ok"] == 5780
        and s["relays"] == 38 and s["relays_ley_ok"] == 38
        and s["relay_forward_only"] == 29 and s["relay_return_only"] == 7
        and s["relay_both"] == 2 and s["relay_neither"] == 0
        and s["uM"] == 2737 and s["vM"] == 2993
        and s["ninguno"] == 50 and s["ambos_M"] == 0
        and s["lado_counts"] == {"forward_only": 2737, "both": 50, "return_only": 2993}
        and sumas == {"puentes": 5780, "ley_ok": 5780, "fr_ok": 5780,
                      "membresia_ok": 5780, "relays": 38, "relays_ley_ok": 38}
        and len(pp) == 29
        and prem["n"] == 38 and prem["ok"] == 38
        and all(x["ok"] for x in prem["detalle"])
        and contra == PAQUETES_CONTRA
    )
    add("claims_relevo_direccion", ok_dir, {
        "resumen": {k: s[k] for k in ("puentes", "ley_ok", "fr_ok", "membresia_ok",
                                      "relays", "relay_forward_only",
                                      "relay_return_only", "relay_both",
                                      "relay_neither", "uM", "vM", "ninguno",
                                      "ambos_M")},
        "sumas_por_paquete": sumas,
        "premisas": {"n": prem["n"], "ok": prem["ok"]},
        "paquetes_contraejemplo": contra,
        "checks_true": sum(1 for x in c.values() if x),
        "checks_total": len(c),
        "mismatches": len(res_dir["mismatches"]),
    })

    # 4. H_RELEVO_OBS fuera de muestra
    rp = res_obs["resultado_primario"]
    co = res_obs["checks"]
    ci = rp["bootstrap_ic95"]
    esperado_checks_obs = {
        "muestra_primaria_6": True,
        "primaria_todos_cohorte": True,
        "sin_overlap_nombres_wheels_29": True,
        "evaluables_6": True,
        "dc_ok_todos": True,
        "prediccion_signo_positivo": True,
        "prediccion_auc_ge_075": False,
        "falsador_no_dispara": False,
    }
    est = res_obs["estados"]
    dom_deferred = sum(1 for x in est.values() if x.get("dom") == "deferred")
    dom_type = sum(1 for x in est.values() if x.get("dom") == "type")
    ok_obs = (
        res_obs["todo_verde"] is False
        and co == esperado_checks_obs
        and len(res_obs["muestra_primaria"]) == 6
        and all(i.startswith("cohorte:") for i in res_obs["muestra_primaria"])
        and rp["n"] == 6
        and round(rp["rho_spearman"], 6) == 0.092582
        and rp["falsador_dispara"] is True
        and ci is not None and ci[0] <= 0 <= ci[1]
        and round(rp["p_perm_exacta_2colas"], 6) == 0.9
        and rp["n_permutaciones"] == 720
        and round(rp["auc_rr_pos_vs_cero"], 6) == 0.666667
        and len(est) == 11 and dom_deferred == 6 and dom_type == 5
        and all(x["validacion_dc_ok"] for x in est.values())
    )
    add("claims_relevo_obs_oos", ok_obs, {
        "n": rp["n"], "rho": rp["rho_spearman"],
        "ic95": ci, "cubre_cero": (ci is not None and ci[0] <= 0 <= ci[1]),
        "p_exacta": rp["p_perm_exacta_2colas"],
        "n_permutaciones": rp["n_permutaciones"],
        "auc": rp["auc_rr_pos_vs_cero"],
        "falsador_dispara": rp["falsador_dispara"],
        "estados": len(est), "dom_deferred": dom_deferred, "dom_type": dom_type,
        "checks": co,
    })

    # 5. Adendo v1.1.0: M_global vs M_inducida sobre wheels_29
    adm = json.loads((ADD / "resultado_wheels29_m_induced.json").read_text())
    sa = adm["resumen"]
    cadm = adm["checks"]
    inp = adm["inputs_sha256"]
    hashes_adm = (
        inp["relevo_direccion/datos/grafos_29.json"] == GRAFOS_29_SHA
        and inp["relevo_direccion/datos/relevo_wheels_29.json"] == RELEVO_29_SHA
        and inp["relevo_direccion/instrumento/fase_py.py"] == FASE_PY_SHA
    )
    ext = adm["paquetes_con_scc_externa"]
    ok_adm = (
        adm["todo_verde"] is True
        and all(cadm.values()) and len(cadm) == 7
        and sa["puentes"] == 5780
        and sa["mem_ok"] == 5780 and sa["c2_ok"] == 5780
        and sa["lado_G_ok"] == 5780
        and sa["relays_saved"] == 38 and sa["relays_ind"] == 38
        and adm["divergentes"] == []
        and adm["veredicto"] == "sin efecto"
        and len(ext) == 14 and len(adm["por_paquete"]) == 27
        and ext["fastapi"]["margen_min_M_L_menos_max_outside"] == 0
        and len(adm["relays_bajo_inducida"]) == 38
        and hashes_adm
    )
    add("adendo_m_global_vs_inducida_wheels_29", ok_adm, {
        "puentes": sa["puentes"], "M_global_ok": sa["mem_ok"],
        "C2_ok": sa["c2_ok"], "lado_ok": sa["lado_G_ok"],
        "divergentes": len(adm["divergentes"]),
        "relays_sellados": sa["relays_saved"],
        "relays_inducidos": sa["relays_ind"],
        "paquetes_con_scc_externa": len(ext),
        "margen_minimo_fastapi": ext.get("fastapi", {}).get(
            "margen_min_M_L_menos_max_outside"),
        "checks_true": sum(1 for x in cadm.values() if x),
        "checks_total": len(cadm), "veredicto": adm["veredicto"],
    })

    # 6. Adendo v1.1.0: cortes integrados (tasa-both y beta)
    tb = json.loads((BOTH / "resultado_relevo_tasa_both.json").read_text())
    bt = json.loads((BETA / "resultado_relevo_beta.json").read_text())
    ind = tb["resumen"]["inducida"]
    glo = tb["resumen"]["global"]
    corr = tb["correccion_definicion"]
    ok_tb = (
        tb["todo_verde"] is True and all(tb["checks"].values())
        and tb["falsador_disparado"] is True
        and tb["resumen"]["n_puentes"] == 587
        and ind["primaria_n15"]["both"]["relays"] == 0
        and ind["primaria_n15"]["both"]["puentes"] == 3
        and glo["primaria_n15"]["both"]["relays"] == 4
        and glo["primaria_n15"]["both"]["puentes"] == 6
        and ind["todos_90"]["both"]["relays"] == 2
        and ind["todos_90"]["both"]["puentes"] == 44
        and ind["todos_90"]["toca_M"]["relays"] == 17
        and ind["todos_90"]["toca_M"]["puentes"] == 543
        and round(ind["todos_90"]["both_vs_toca_M"]["OR"], 4) == 1.4734
        and round(ind["todos_90"]["both_vs_toca_M"]["fisher_2_colas"], 6) == 0.646297
        and round(tb["estratificado_por_paquete"]["inducida"]["p_una_cola_ge"], 6)
        == 0.173782
        and corr["n_divergentes"] == 7
        and corr["dominancia_externa_predice_divergencia_587"] is True
    )
    add("adendo_corte_tasa_both", ok_tb, {
        "n_puentes": tb["resumen"]["n_puentes"],
        "primaria_global_both": "4/6",
        "primaria_inducida_both": "0/3",
        "todos_90_inducida_both": "2/44",
        "todos_90_toca_M": "17/543",
        "OR": round(ind["todos_90"]["both_vs_toca_M"]["OR"], 4),
        "fisher_p": round(ind["todos_90"]["both_vs_toca_M"]["fisher_2_colas"], 6),
        "estratificado_p": round(
            tb["estratificado_por_paquete"]["inducida"]["p_una_cola_ge"], 6),
        "n_divergentes_587": corr["n_divergentes"],
        "falsador_disparado": tb["falsador_disparado"],
    })

    w50 = bt["wheels_29_both"]["resumen"]
    p90 = bt["pypi_90_both_inducidos"]["resumen"]
    ok_bt = (
        bt["todo_verde"] is True and all(bt["checks"].values())
        and w50["n"] == 50 and w50["relays"] == 2
        and w50["beta_max_sin_lazos_pos_vs_relay"] == {
            "TP": 2, "FP": 0, "FN": 0, "TN": 48, "n": 50}
        and w50["beta_lost_pos_vs_relay"]["FP"] == 5
        and w50["beta_cond_pos_vs_relay"]["FP"] == 19
        and p90["n"] == 44 and p90["relays"] == 2
        and p90["beta_max_sin_lazos_pos_vs_relay"] == {
            "TP": 2, "FP": 0, "FN": 0, "TN": 42, "n": 44}
        and p90["beta_max_pos_vs_relay"]["FP"] == 2
        and p90["beta_lost_pos_vs_relay"]["FP"] == 11
        and p90["beta_cond_pos_vs_relay"]["FP"] == 11
        and w50["identidad_w_beta_sin_lazos_todas"] is True
        and p90["identidad_w_beta_sin_lazos_todas"] is True
    )
    add("adendo_corte_beta", ok_bt, {
        "wheels_29_both": w50["n"], "wheels_relays": w50["relays"],
        "identidad_2_0_0_48": w50["beta_max_sin_lazos_pos_vs_relay"],
        "beta_lost_fp_wheels": w50["beta_lost_pos_vs_relay"]["FP"],
        "beta_cond_fp_wheels": w50["beta_cond_pos_vs_relay"]["FP"],
        "pypi_44_both": p90["n"],
        "identidad_2_0_0_42": p90["beta_max_sin_lazos_pos_vs_relay"],
        "beta_max_con_lazos_fp": p90["beta_max_pos_vs_relay"]["FP"],
        "beta_lost_fp_pypi": p90["beta_lost_pos_vs_relay"]["FP"],
        "beta_cond_fp_pypi": p90["beta_cond_pos_vs_relay"]["FP"],
    })

    out["veredicto"] = "VERDE" if out["ok"] else "ROJO"
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
