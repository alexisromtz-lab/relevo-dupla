#!/usr/bin/env python3.14
# SPDX-License-Identifier: GPL-3.0-or-later
"""Empaqueta `relevo-dupla` v1.1.0 de forma determinista (Salida 6).

Sin red. El archivo depende solo del contenido y de la estructura del árbol:
  - entradas ordenadas por ruta;
  - `mtime = 0`, `uid = gid = 0`, sin nombres de usuario/grupo;
  - formato PAX, gzip con `mtime = 0` y nivel 9 (misma forma que v1.0.0);
  - raíz `relevo-dupla-v1.1.0/`.

Excluye `.git/`, `__pycache__/`, `*.pyc`, los propios tarballs y
`SHA256SUMS_PUBLICACION.txt` (se regenera después de empaquetar).

Uso:
    python3.14 -B empaquetar_release.py [--verificar]
"""

from __future__ import annotations

import gzip
import hashlib
import io
import pathlib
import sys
import tarfile

RAIZ = pathlib.Path(__file__).resolve().parent
PREFIJO = "relevo-dupla-v1.1.0"
ARCHIVO = RAIZ / f"{PREFIJO}.tar.gz"
EXCLUIR_DIR = {".git", "__pycache__"}
EXCLUIR_NOMBRE = {"SHA256SUMS_PUBLICACION.txt"}


def incluir(rel: pathlib.PurePosixPath) -> bool:
    if any(p in EXCLUIR_DIR for p in rel.parts):
        return False
    nombre = rel.name
    if nombre in EXCLUIR_NOMBRE or nombre.endswith(".pyc"):
        return False
    if nombre.startswith("relevo-dupla-") and nombre.endswith(".tar.gz"):
        return False
    return True


def inventario() -> list[tuple[str, pathlib.Path, bool]]:
    """(ruta relativa posix, ruta absoluta, es_dir) ordenado por ruta."""
    items: list[tuple[str, pathlib.Path, bool]] = [(PREFIJO, RAIZ, True)]
    for p in sorted(RAIZ.rglob("*")):
        rel = pathlib.PurePosixPath(p.relative_to(RAIZ).as_posix())
        if not incluir(rel):
            continue
        items.append((f"{PREFIJO}/{rel}", p, p.is_dir()))
    items.sort(key=lambda x: x[0])
    return items


def empaquetar() -> dict:
    items = inventario()
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tf:
            for nombre, p, es_dir in items:
                info = tarfile.TarInfo(nombre)
                st = p.stat()
                info.mtime = 0
                info.mode = 0o755 if es_dir else (st.st_mode & 0o777)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                if es_dir:
                    info.type = tarfile.DIRTYPE
                    info.size = 0
                    tf.addfile(info)
                else:
                    info.type = tarfile.REGTYPE
                    info.size = st.st_size
                    with p.open("rb") as f:
                        tf.addfile(info, f)
    datos = buf.getvalue()
    ARCHIVO.write_bytes(datos)
    return {
        "archivo": ARCHIVO.name,
        "bytes": len(datos),
        "sha256": hashlib.sha256(datos).hexdigest(),
        "entradas": len(items),
        "ficheros": sum(1 for _, _, d in items if not d),
    }


def verificar() -> dict:
    with tarfile.open(ARCHIVO, "r:gz") as tf:
        miembros = tf.getmembers()
    esperado = [
        (n, d) for n, _, d in inventario()
    ]
    obtenido = [(m.name, m.isdir()) for m in miembros]
    if [(n, d) for n, d in esperado] != obtenido:
        faltan = set(esperado) - set(obtenido)
        sobran = set(obtenido) - set(esperado)
        raise SystemExit(
            f"FAIL-CLOSED: inventario distinto; faltan={sorted(faltan)[:5]} "
            f"sobran={sorted(sobran)[:5]}")
    malos = [
        m.name for m in miembros
        if m.mtime != 0 or m.uid != 0 or m.gid != 0 or m.uname or m.gname
    ]
    if malos:
        raise SystemExit(f"FAIL-CLOSED: metadatos no deterministas: {malos[:5]}")
    return {"miembros": len(miembros), "determinista": True}


def main() -> int:
    if "--verificar" in sys.argv[1:]:
        if not ARCHIVO.exists():
            raise SystemExit(f"FAIL-CLOSED: falta {ARCHIVO.name}")
        print(verificar())
        return 0
    res = empaquetar()
    print(res)
    print(verificar())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
