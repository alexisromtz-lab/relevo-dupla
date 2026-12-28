# relevo-dupla v1.1.0 — ley de dirección de puentes, falsación fuera de muestra y corrección de definición

Paquete reproducible (sin red) sobre **puentes estructurales** —aristas cuya
retirada altera la partición en SCC— en dos muestras congeladas: `wheels_29`
(29 wheels de Python, **5,780 puentes**) y 90 paquetes PyPI (**587 puentes**).
Todo se verifica offline sobre entradas congeladas y manifiestos SHA-256.

## 1. `H_RELEVO_DIRECCION` — ley de dirección (5,780/5,780)

La dirección de un puente `u → v` queda fijada por la posición del SCC mayor
`M(e)` en `Cond(L − e)`, con `L = SCC mayor de G`:

- `u ∈ M` ⇔ `forward_only` (2,737)
- `v ∈ M` ⇔ `return_only` (2,993)
- `u,v ∉ M` ⇔ `both` (50)
- `u,v ∈ M` imposible (0)

38 relevos con reparto **29/7/2/0**, premisas del teorema 38/38, **0
mismatches**. Los 5 paquetes contraejemplo (`anthropic`, `dagster`,
`huggingface_hub`, `mlflow`, `pinecone`) quedan explicados por membresía en
`M(e)`.

## 2. `H_RELEVO_OBS` — falsada fuera de muestra

En los 6 estados independientes `cohorte:*` `deferred`: `ρ(relay_rate, Δ_obs) =
+0.0926`, IC bootstrap 95 % `[−0.8944, +0.9487]` (cubre 0), `p_perm = 0.90`,
AUC `0.667 < 0.75`. El falsador preregistrado se dispara; la correlación
`+0.785` de `wheels_29` (6 ceros en `n=10`) queda como artefacto de muestra
pequeña.

## 3. Adendo v1.1.0 — la definición de `M(e)` importa, pero no aquí

- **`M_global` vs `M_inducida` en `wheels_29`: 0/5,780 divergencias.** 14 de 29
  paquetes tienen SCC externa no trivial; ninguna domina al núcleo residual.
  `fastapi` es el caso límite (empate a 5 nodos, resuelto por nodo mínimo).
  Chequeo propio con 7/7 comprobaciones.
- **Corrección PyPI `4/6 → 0/3`:** con `M(e)` inducido en `L − e`, el pico
  `both` primario desaparece; en los 90 paquetes queda `2/44` frente a
  `17/543` (OR 1.473, Fisher `p = 0.646`; estratificado `p = 0.174`).
  `H_RELEVO_TASA_BOTH` **falsada**; `litestar` es el único residuo (`2/5`,
  sin réplica).
- **`β` no predice el relevo: es identidad.** `β_max_sin_lazos > 0` ⇔ relevo
  (2 TP / 0 FP / 0 FN / 48 TN en 50 `both`; 2/0/0/42 en los 44 inducidos).
  `β_lost` da 5 FP y `β_cond` 19 FP (11 y 11 en PyPI). Matiz `gunicorn`: sin
  excluir auto-lazos, `β` produce 2 FP sobre un paquete de `L = 2`.

## 4. Textos de distribución

- `articulos/articulo-tecnico-relevo.md` — artículo de ingeniería (1,375
  palabras) para CTO, equipos de plataforma y SRE: por qué un DAG sin pesos
  oculta relevos y cómo dos trampas de medición revierten resultados.
- `articulos/correo-academico-msr.md` — resumen de 9 líneas de contenido para un correo
  a la comunidad MSR, con verificado y abierto separados.

## Contenido

- `NOTA_DUPLA_RELEVO.md` — nota conjunta de `v1.0.0`.
- `relevo_direccion/`, `relevo_obs_oos/` — bundles sellados de `v1.0.0`,
  byte-idénticos.
- `addendum/` — nota del adendo, chequeo `M_global` vs `M_inducida` (script,
  resultado, salida) y los dos cortes integrados (`corte-tasa-both/`,
  `corte-beta/`), cada uno con sus `SHA256SUMS*.txt` originales.
- `articulos/` — artículo técnico y correo académico.
- `verificar_publicacion.py` — verificador integral offline (15/15 checks).
- `empaquetar_release.py` — empaquetado determinista del release
  (`--verificar` comprueba inventario y metadatos).
- `LICENSE` (GPL-3.0-or-later), `LICENSE-CC-BY-4.0.txt`,
  `LICENSE-MIT-fase_py.txt`, `LICENSES.md`.
- `CITATION.cff`, `.zenodo.json`, `zenodo.md`, `depositar_zenodo.py`,
  `RELEASE_NOTES_v1.0.0.md`, `RELEASE_NOTES_v1.1.0.md`,
  `SHA256SUMS_PUBLICACION.txt`, `relevo-dupla-v1.1.0.tar.gz`.

## Reproducir

```bash
cd publicacion/salida-6
python3.14 -B empaquetar_release.py                   # determinista; mismo sha256
python3.14 -B verificar_publicacion.py                # VERDE, 15/15, sin red
shasum -a 256 -c SHA256SUMS_PUBLICACION.txt

cd addendum
python3.14 -B verificar_wheels29_m_induced.py         # RC 0, 7/7, ~30 s
shasum -a 256 -c SHA256SUMS_ADDENDUM.txt

cd relevo_direccion 2>/dev/null || cd ../relevo_direccion
python3.14 -B verificar_direccion.py                  # ~149 s; 11/11
shasum -a 256 -c SHA256SUMS_RELEVO_DIRECCION.txt
```

## Cita

Cita la release `v1.1.0` (incluye `v1.0.0` íntegro). El repositorio previsto
es `alexisromtz-lab/relevo-dupla` y el DOI de versión se emitirá en el primer
depósito. Código GPL-3.0-or-later; notas, datos, salidas y manifiestos CC BY 4.0;
`instrumento/fase_py.py` upstream MIT.

## Estado epistémico

**Verificado:** ley de dirección 5,780/5,780; identidad de fibra
`w ≥ 2 ⇔ β_sin_lazos ≥ 1`; falsación OOS de `H_RELEVO_OBS`; falsación de
`H_RELEVO_ORDEN` (testigo `mlflow` vs `aiohttp`); falsación de
`H_RELEVO_TASA_BOTH`; discrepancia `M_G ≠ M_L` en 7/587 de PyPI y 0/5,780 de
`wheels_29`; `β_lost`/`β_cond` no predicen relevo.

**Abierto:** `H_RELEVO_DOMINANCIA_EXTERNA` como ley general, relación de
`β_cond` con `φ`/observabilidad, `H_RELEVO_TASA_LADO` (OR 1.29, `p = 0.5637`,
sin potencia) y `H_RELEVO_ESPECTRO_SCC`.
