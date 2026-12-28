# H_RELEVO_OBS — prueba fuera de muestra (resultado)

**Fecha:** 22-Dic-2026 · **Estado:** **falsada fuera de muestra**; el falsador
preregistrado se dispara. Preregistro en `DISENO_H_RELEVO_OBS_OOS.md`.
**Base:** `publicacion/salida-4/f1_emparejado/NOTA_F1_EMPAREJADO.md` §8
(`ρ(relay_rate, Δ_obs_jaccard) = +0.785`, `wheels_29` deferred `n=10`).
**Licencia:** código GPL-3.0-or-later; nota, JSON y salida CC BY 4.0.

## 1. Resultado en una línea

En la muestra fuera de muestra independiente (`cohorte:*` con `dom=deferred`
de `fuente_estados65_min.json.gz`, **n=6**):

- `ρ(relay_rate, Δ_obs_jaccard) = +0.0926` (IC bootstrap 95%
  `[−0.894, 0.949]`; cubre 0).
- `p` exacta de permutación (720 permutaciones) = `0.90`.
- AUC (`relay_rate>0` vs `=0` separado por `Δ_obs`) = `0.667` (`< 0.75`).
- **Falsador dispara** (IC cubre 0) ⇒ **`H_RELEVO_OBS` muere**; la correlación
  `+0.785` de `wheels_29` queda como artefacto de `n=10` con 6 ceros.

## 2. Tabla de la muestra primaria (`cohorte:*`, `dom=deferred`, n=6)

| id | paquete | relay_rate (medido) | Δ_obs (sellado) |
|---|---|---:|---:|
| `cohorte:flask` | flask | 0.500000 | 0.146341 |
| `cohorte:pydantic` | pydantic | 0.500000 | 0.009101 |
| `cohorte:poetry` | poetry | 0.088235 | 0.335420 |
| `cohorte:click` | click | 0.000000 | 0.048387 |
| `cohorte:rich` | rich | 0.000000 | 0.030928 |
| `cohorte:werkzeug` | werkzeug | 0.000000 | 0.070822 |

La asociación no sobrevive: `pydantic` tiene `relay_rate=0.50` con `Δ_obs`
casi nulo (`0.0091`), y `poetry` tiene el mayor `Δ_obs` (`0.335`) con
`relay_rate=0.088`. El signo es positivo pero indistinguible de cero con
`n=6`.

## 3. Verificación y controles

- `dc` validado (`len(lost)=dc`) en **todos** los puentes de los 11 estados
  `cohorte:*` (incluidos los 5 `type` medidos como control).
- `relay_rate` medido con el instrumento congelado (`fase_py v0.4.0`,
  `fast_puentes`, `_scc` sobre `L-e`), misma definición oficial de F1
  (`relay_links / links`).
- Sin solape de paquetes con `wheels_29` en la muestra primaria.
- `Δ_obs` tomado sellado de `resultado_orto_3e.json`; no se recalcula.
- Control `dom=type` (5 estados `cohorte:*`): `Δ_obs=0` por identidad T1;
  `textual` presenta `relay_rate=0.0309` (`3` relay_links) con `Δ_obs=0`, lo
  que confirma que el relevo no es una función de `Δ_obs`.

Checks del corte: `muestra_primaria_6`, `primaria_todos_cohorte`,
`sin_overlap_nombres_wheels_29`, `evaluables_6`, `dc_ok_todos` = true;
`prediccion_auc_ge_075` y `falsador_no_dispara` = false (como se espera de
una falsación).

## 4. Lectura

- `H_RELEVO_OBS` era la única hipótesis que habría unido `relevo` con el eje
  de observabilidad `Δ_obs`. Queda **cerrada por falsación** (el ciclo fallido
  es dato, `_REGISTRO.md`).
- Con `H_RELEVO_DIRECCION` ya cerrada por teorema
  (`../investigacion-relevo-direccion/`), el eje `relevo` no colapsa con `φ`
  (F1 no dispara) ni con `Δ_obs` (este corte). Sigue siendo su propio eje.

## 5. Contenido y reproducir

- `DISENO_H_RELEVO_OBS_OOS.md` — preregistro.
- `medir_relevo_obs_oos.py` — medición y contraste.
- `resultado_relevo_obs_oos.json` — resultado completo (incluye los 11
  estados `cohorte:*` y checks).
- `salida_relevo_obs_oos.txt` — resumen legible.
- `datos/` — `fuente_estados65_min.json.gz`, `resultado_orto_3e.json`.
- `instrumento/` — instrumento congelado vendorizado.
- `SHA256SUMS_RELEVO_OBS_OOS.txt`, `SHA256SUMS.txt`.

```bash
cd /Users/marlene/lanzamiento-corpus/investigacion-relevo-obs-fuera-muestra
python3.14 -B medir_relevo_obs_oos.py
shasum -a 256 -c SHA256SUMS_RELEVO_OBS_OOS.txt
shasum -a 256 -c SHA256SUMS.txt
```

## 6. Caveat y siguiente movimiento

- `n=6` es pequeño: no se afirma que la asociación no exista en ningún
  dominio, sólo que **no sobrevive al falsador preregistrado** en la única
  muestra independiente disponible sin red. No se cambió el umbral tras ver
  los datos.
- Próximo movimiento con mayor probabilidad de avance: **no otra correlación
  sobre los 29** (riesgo post-hoc) sino (a) ampliar la muestra independiente
  con wheels nuevos de PyPI (`n≥15` deferred) si se quiere reevaluar cualquier
  asociación de `relay_rate`, o (b) atacar el hueco teórico: caracterizar
  **cuándo un puente es relevo** (`C2>0`) en el orden de la condensación —
  el análogo de la ley de dirección ya cerrada.
