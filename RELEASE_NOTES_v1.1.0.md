# relevo-dupla v1.1.0 — Salida 6 (adendo de definición y alcance)

`v1.1.0` no reescribe `v1.0.0` (`publicacion/salida-5`, commit `05fa87f`): sus
dos cortes se conservan byte a byte, con sus manifiestos. Este adendo añade un
chequeo nuevo, corrige una cifra de la muestra PyPI e integra dos cortes
sellados que acotan el alcance de una hipótesis. Preparado en staging para el primer depósito.

## Nuevo en este release

- **Chequeo `M_global` vs `M_inducida` sobre `wheels_29`**
  (`addendum/verificar_wheels29_m_induced.py`, 7/7 checks, RC 0, ~30 s):
  `M_G = M_L` en **5,780/5,780** puentes. 14 de 29 paquetes tienen SCC externa
  no trivial y aun así ninguna domina al núcleo residual; `fastapi` es el único
  caso límite (empate a 5 nodos, desempata el nodo mínimo). **0 divergencias**,
  **0** cambios de lado, **0** cambios de relevo.
- **Corrección PyPI (`4/6 → 0/3`)**: con `M(e)` inducido en `L−e`, el pico
  `both` primario pasa de `4/6` a `0/3` y el agregado de los 90 paquetes de
  `6/47` a `2/44` (OR 1.473, Fisher `p = 0.646`, estratificado `p = 0.174`).
  `H_RELEVO_TASA_BOTH` **falsada**. `litestar` queda como único residuo
  (`2/5`, sin réplica en los otros 25 paquetes con puentes `both`).
- **Alcance de `β`**: `β_max_sin_lazos > 0` es identidad con el bit de relevo
  (2 TP / 0 FP / 0 FN / 48 TN en 50 `both`; 2/0/0/42 en los 44 inducidos).
  `β_lost` da 5 FP (11 en PyPI) y `β_cond` 19 FP (11 en PyPI): no predicen.
  Matiz de auto-lazos en `gunicorn`: `β` con lazos produce 2 FP sobre `L = 2`.
- **Textos de distribución**: `articulos/articulo-tecnico-relevo.md` (1,375
  palabras, caso de ingeniería para CTO/plataforma/SRE) y
  `articulos/correo-academico-msr.md` (resumen de 9 líneas de contenido para la
  comunidad MSR, con verificado y abierto separados).

## Qué se conserva intacto

- `H_RELEVO_DIRECCION`: 5,780/5,780, 38 relevos `29/7/2/0`, premisas 38/38,
  0 mismatches, 5 paquetes contraejemplo exactos.
- `H_RELEVO_OBS` fuera de muestra: `ρ = +0.0926`, IC 95 %
  `[−0.8944, +0.9487]`, `p_perm = 0.90`, AUC 0.667; falsador disparado.
- Los bundles `relevo_direccion/` y `relevo_obs_oos/` con sus manifiestos.
- F1 no se reabre. `publicacion/salida-4` (`73b7462`) y
  `publicacion/salida-5` (`05fa87f`) no se tocan.

## Trabajo abierto (sin cambios)

- `H_RELEVO_DOMINANCIA_EXTERNA` como ley de frontera de definición más allá de
  la identidad de orden ya verificada (587/587).
- Posible relación de `β_lost`/`β_cond` con `φ` u observabilidad.
- `H_RELEVO_TASA_LADO` en PyPI: OR 1.29, `p = 0.5637`, sin potencia.
- `H_RELEVO_ESPECTRO_SCC`: tasa de relevo desde el espectro `{(|C|, β(C))}`.

## Verificación

- `python3.14 -B empaquetar_release.py` → tarball determinista
  `relevo-dupla-v1.1.0.tar.gz` (mismo `sha256` en dos pasadas; inventario y
  metadatos verificados).
- `python3.14 -B verificar_publicacion.py` → **VERDE**, 15/15 checks, sin red.
- `python3.14 -B addendum/verificar_wheels29_m_induced.py` → **RC 0**, 7/7.
- Manifiestos de los cuatro bundles: `direccion` 6/6 y 16/16, `obs` 5/5 y
  15/15, `corte-tasa-both` 6/6 y 11/11, `corte-beta` 6/6 y 13/13.
- Licencias sin cambios: código GPL-3.0-or-later; `fase_py.py` upstream MIT;
  notas, datos, salidas y manifiestos CC BY 4.0.
