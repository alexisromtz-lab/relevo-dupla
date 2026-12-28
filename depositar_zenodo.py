#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""Deposita/verifica la release v1.1.0 de `relevo-dupla` (Salida 6) en Zenodo.

Estado: staging previo al primer depósito. Por defecto es ensayo (sin red):
valida manifiestos y muestra el plan. Solo envia con --ejecutar y
ZENODO_TOKEN en el entorno. Nunca imprime el token. Fail-closed si falta el
archivo, los manifiestos no cuadran o el metadata no tiene licencia/ORCID/
version esperados.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.request import Request, urlopen

AQUI = Path(__file__).resolve().parent
ARCHIVO = AQUI / "relevo-dupla-v1.1.0.tar.gz"
BUNDLES = {
    "relevo_direccion": ("SHA256SUMS_RELEVO_DIRECCION.txt", 6, "SHA256SUMS.txt", 16),
    "relevo_obs_oos": ("SHA256SUMS_RELEVO_OBS_OOS.txt", 5, "SHA256SUMS.txt", 15),
    "addendum/corte-tasa-both": (
        "SHA256SUMS_RELEVO_TASA_BOTH.txt", 6, "SHA256SUMS.txt", 11),
    "addendum/corte-beta": (
        "SHA256SUMS_RELEVO_BETA.txt", 6, "SHA256SUMS.txt", 13),
}
META = AQUI / ".zenodo.json"
ORCID = "0009-0001-9116-075X"
LICENCIA = "cc-by-4.0"
VERSION = "1.1.0"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def leer_meta() -> dict:
    try:
        doc = json.loads(META.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"FAIL-CLOSED: .zenodo.json inválido: {exc}")
    if doc.get("license") != LICENCIA:
        raise SystemExit("FAIL-CLOSED: licencia inesperada en .zenodo.json")
    if doc.get("version") != VERSION:
        raise SystemExit("FAIL-CLOSED: versión inesperada en .zenodo.json")
    if not any(c.get("orcid") == ORCID for c in doc.get("creators", [])):
        raise SystemExit("FAIL-CLOSED: falta ORCID en creators")
    return doc


def validar_bundles() -> dict:
    detalle = {}
    for nombre, (man_corte, n_corte, man_bundle, n_bundle) in BUNDLES.items():
        base = AQUI / nombre
        for manifiesto, esperadas in ((man_corte, n_corte), (man_bundle, n_bundle)):
            ruta = base / manifiesto
            if not ruta.exists():
                raise SystemExit(f"FAIL-CLOSED: falta {nombre}/{manifiesto}")
            lineas = [l for l in ruta.read_text().splitlines() if l.strip()]
            if len(lineas) != esperadas:
                raise SystemExit(
                    f"FAIL-CLOSED: {nombre}/{manifiesto} con {len(lineas)} != {esperadas}")
            p = subprocess.run(
                ["shasum", "-a", "256", "-c", manifiesto],
                cwd=base, capture_output=True, text=True,
            )
            if p.returncode != 0:
                raise SystemExit(f"FAIL-CLOSED: {nombre}/{manifiesto} no verifica")
            detalle[f"{nombre}/{manifiesto}"] = len(lineas)
    return detalle


def validar() -> dict:
    detalle = validar_bundles()
    if not ARCHIVO.exists():
        raise SystemExit(f"FAIL-CLOSED: falta {ARCHIVO.name}; corre primero el empaquetado")
    return {
        "archivo": ARCHIVO.name,
        "bytes": ARCHIVO.stat().st_size,
        "sha256": sha256(ARCHIVO),
        "manifiestos": detalle,
        "meta": leer_meta(),
    }


def publicar(meta: dict) -> dict:
    token = os.environ.get("ZENODO_TOKEN", "")
    if not token:
        raise SystemExit("NO_MEDIDO: --ejecutar exige ZENODO_TOKEN en el entorno")
    ctx = validar()
    cab = {"Authorization": f"Bearer {token}", "Content-Type": "application/json",
           "Accept": "application/json"}

    def peticion(url: str, datos: bytes | None = None, metodo: str = "POST",
                 tipo: str = "application/json") -> dict:
        headers = dict(cab)
        headers["Content-Type"] = tipo
        req = Request(url, data=datos, headers=headers, method=metodo)
        with urlopen(req, timeout=60) as r:
            cuerpo = r.read().decode("utf-8")
        return json.loads(cuerpo) if cuerpo.strip() else {}

    dep = peticion("https://zenodo.org/api/deposit/depositions",
                   json.dumps({"metadata": meta}).encode("utf-8"))
    links = dep.get("links") or {}
    bucket = links.get("bucket")
    if not bucket:
        raise SystemExit("FAIL-CLOSED: respuesta sin links.bucket")
    with ARCHIVO.open("rb") as f:
        peticion(f"{bucket.rstrip('/')}/{ARCHIVO.name}", f.read(),
                 metodo="PUT", tipo="application/octet-stream")
    pub = peticion(
        f"https://zenodo.org/api/deposit/depositions/{dep['id']}/actions/publish",
        b"{}")
    return {"id": dep.get("id"), "doi": pub.get("doi") or dep.get("doi"),
            "sha256": ctx["sha256"]}


def main() -> int:
    ejecutar = "--ejecutar" in sys.argv[1:]
    ctx = validar()
    if not ejecutar:
        print(json.dumps({
            "modo": "ensayo",
            "estado_externo": "staging previo al primer depósito",
            "archivo": ctx["archivo"],
            "bytes": ctx["bytes"],
            "sha256": ctx["sha256"],
            "manifiestos": ctx["manifiestos"],
            "title": ctx["meta"].get("title"),
            "orcid": ORCID,
            "licencia_registro": LICENCIA,
            "version": VERSION,
            "nota": "Sin red. Para depositar: ZENODO_TOKEN=... python3.14 depositar_zenodo.py --ejecutar",
        }, ensure_ascii=False, indent=2))
        return 0
    print(json.dumps(publicar(ctx["meta"]), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
