# Zenodo — Salida 6 (`relevo-dupla` v1.1.0)

**Estado:** staging previo al primer depósito. El repositorio previsto es
`alexisromtz-lab/relevo-dupla` y el DOI de versión se emitirá al depositar;
`v1.1.0` incluye `v1.0.0` íntegro más un adendo.

## Registro

- **Título:** H_RELEVO — dupla cerrada y adendo de definición: ley de dirección de puentes en Cond(L−e), falsación fuera de muestra de H_RELEVO_OBS y corrección M_global → M_inducida
- **Autor:** José Alexis Román Martínez (`Román Martínez, José Alexis`)
- **ORCID:** `0009-0001-9116-075X`
- **Correo:** `alexis_romtz@hotmail.com`
- **Afiliación:** Platino Labs
- **Tipo:** Preprint (nota de falsación) + Software/Dataset (código, datos y manifiesto)
- **Versión:** v1.1.0
- **Idioma:** Español (`spa`)
- **Fecha:** 2026-12-28
- **Licencia del registro:** CC BY 4.0 (nota, JSON, salida, datos y manifiesto); código **GPL-3.0-or-later**; `fase_py.py` upstream **MIT**. Ver `LICENSES.md`.
- **DOI de versión:** se emitirá al depositar (sin DOI circular dentro del paquete)
- **Repositorio:** `alexisromtz-lab/relevo-dupla` (nombre previsto; crear en el primer push)

## Abstract

Release v1.1.0 de `relevo-dupla`. Corte sobre puentes y relevos en `wheels_29`
(29 wheels, mismo snapshot congelado, 5,780 puentes) y en 90 paquetes PyPI (587
puentes). `H_RELEVO_DIRECCION` se confirma como teorema de orden exacto:
`forward_only ⇔ u∈M(e)`, `return_only ⇔ v∈M(e)`, `both ⇔ u,v∉M(e)`,
`u,v∈M(e)` imposible; 5,780/5,780 puentes con 0 mismatches, 38/38 relevos con
reparto `29/7/2/0` y premisas del teorema 38/38; los 5 paquetes contraejemplo
(`anthropic`, `dagster`, `huggingface_hub`, `mlflow`, `pinecone`) quedan
explicados. `H_RELEVO_OBS` se falsa fuera de muestra: en `cohorte:*` `deferred`
(`n=6`), `ρ(relay_rate, Δ_obs) = +0.0926`, IC bootstrap 95 % `[−0.8944,
+0.9487]` (cubre 0), `p_perm = 0.90` (720), AUC `0.667 < 0.75`; el falsador
preregistrado se dispara y la correlación `+0.785` de `wheels_29` (`deferred
n=10`, 6 ceros) queda como artefacto de muestra pequeña.

Adendo v1.1.0: (a) chequeo nuevo `M_global` vs `M_inducida` sobre `wheels_29` →
**0/5,780 divergencias** pese a que 14/29 paquetes tienen SCC externa no
trivial; `fastapi` es el caso límite (empate a 5 nodos resuelto por nodo
mínimo); 7/7 comprobaciones, RC 0. (b) Corrección PyPI: el pico `both` primario
`4/6` pasa a `0/3` con `M(e)` inducido en `L−e` y el agregado de los 90
paquetes de `6/47` a `2/44` (OR 1.473, Fisher `p = 0.646`, estratificado
`p = 0.174`), falsando `H_RELEVO_TASA_BOTH`; `litestar` queda como único
residuo (`2/5`, sin réplica). La regla de dominancia externa predice la
divergencia 587/587. (c) `β` no predice el relevo: `β_max_sin_lazos > 0` es
identidad con el bit (2 TP / 0 FP / 0 FN / 48 TN en 50 `both`; 2/0/0/42 en los
44 inducidos); `β_lost` da 5 FP y `β_cond` 19 FP (11 y 11 en PyPI); matiz de
auto-lazos en `gunicorn` (`L = 2`, 2 FP sin excluirlos).

No se reabre F1 ni se tocan `salida-4` (`73b7462`) ni `salida-5` (`05fa87f`),
que se conservan byte a byte. Trabajo abierto: `H_RELEVO_DOMINANCIA_EXTERNA`
como ley general, relación de `β_cond` con `φ`/observabilidad,
`H_RELEVO_TASA_LADO` en PyPI (OR 1.29, `p = 0.5637`, sin potencia) y
`H_RELEVO_ESPECTRO_SCC`.

## Métodos (resumen)

`relevo_direccion/` lee entradas congeladas (`grafos_29.json`,
`relevo_wheels_29.json`) y el instrumento vendorizado (`fase_py v0.4.0`,
sha256 `52585d9f…`); reconstruye `G`, calcula `M(e)` con `_scc` sobre `L−e`,
valida `len(lost)=dc` y `len(M)=M`, y evalúa la ley de membresía con tolerancia
0. `relevo_obs_oos/` mide `relay_rate = relay_links / links` sobre los estados
`cohorte:*` de `fuente_estados65_min.json.gz`, toma `Δ_obs` sellado en
`resultado_orto_3e.json` y aplica el falsador preregistrado (`ρ ≤ 0` o IC
bootstrap 95 % que cubra 0).

`addendum/` añade tres piezas: (1) `verificar_wheels29_m_induced.py`, que
recomputa `M_G(e)` y `M_L(e)` para los 5,780 puentes usando
`SCC(G−e) = SCC(L−e) ∪ {C : C SCC de G, C ∩ L = ∅}` y el desempate
`(−|C|, min nodo)`, validando primero la reproducción exacta de `M`, `dc`,
`C2_size` y `lado` sellados; (2) `corte-tasa-both/`, copia byte-idéntica del
corte sellado de `H_RELEVO_TASA_BOTH` (definición global frente a inducida en
PyPI); (3) `corte-beta/`, copia byte-idéntica del corte sellado de
`H_RELEVO_BETA` (identidad `w ≥ 2 ⇔ β_sin_lazos ≥ 1`). Cada copia conserva sus
`SHA256SUMS*.txt` originales y se verifica en el lugar.

Verificación offline: `python3.14 -B verificar_publicacion.py` (15/15 checks,
sin red) y `python3.14 -B addendum/verificar_wheels29_m_induced.py` (RC 0, 7/7,
~30 s).

## Límites

- `n=6` en la prueba fuera de muestra es potencia baja; no prueba ausencia de
  la asociación en todo dominio, sólo que no sobrevive al falsador
  preregistrado en la única muestra independiente disponible sin red.
- `H_RELEVO_DIRECCION` se verifica en `wheels_29` (5,780 puentes); el teorema
  es general para un puente fuerte de un SCC mayor.
- El resultado «sin efecto» de `wheels_29` **no** está protegido por
  construcción: está protegido por margen y, en `fastapi`, por un desempate.
  Cambiar la muestra puede activar la trampa de definición.
- `litestar` (`2/5` en `both`) es un paquete, no una ley: no replica en los
  otros 25 paquetes con puentes `both`.
- No se afirma independencia entre `φ` y `relevo`; F1 no se reabre.
- `H_RELEVO_DOMINANCIA_EXTERNA` como ley general, `β_cond → φ` y
  `H_RELEVO_ESPECTRO_SCC` quedan abiertos y no se afirman.
- No se tocaron `salida-4` (`73b7462`), `salida-5` (`05fa87f`),
  `investigacion-relevo-direccion/` ni `investigacion-relevo-obs-fuera-muestra/`:
  las copias del paquete son byte-idénticas.

## Keywords

dependency graphs; strong bridges; bridge direction; condensation poset;
relay rate; out-of-sample falsification; measurement definition; SCC spectrum;
reproducibility.

## Ficheros para subir

- `relevo-dupla-v1.1.0.tar.gz` (archivo determinista del paquete)
- `SHA256SUMS_PUBLICACION.txt`
- `addendum/SHA256SUMS_ADDENDUM.txt`
- `README.md`, `LICENSES.md`, `LICENSE`, `LICENSE-CC-BY-4.0.txt`,
  `LICENSE-MIT-fase_py.txt`
- `empaquetar_release.py`, `verificar_publicacion.py`
- `zenodo.md`, `CITATION.cff`, `.zenodo.json`
- `NOTA_DUPLA_RELEVO.md`, `RELEASE_NOTES_v1.0.0.md`,
  `RELEASE_NOTES_v1.1.0.md`, `addendum/NOTA_ADENDUM_v1.1.0.md`
- `articulos/articulo-tecnico-relevo.md`, `articulos/correo-academico-msr.md`

## Metadatos JSON

Bloque listo para pegar/llamar a la API en `.zenodo.json` (mismo contenido).
