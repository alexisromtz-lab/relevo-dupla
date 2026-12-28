# H_RELEVO_OBS — prueba fuera de muestra (preregistro)

**Fecha:** 22-Dic-2026 · **Estado:** preregistrado antes de medir `relay_rate`
en la muestra nueva.
**Base:** `publicacion/salida-4/f1_emparejado/NOTA_F1_EMPAREJADO.md` §8
(`H_RELEVO_OBS`: en `wheels_29` deferred `n=10`,
`ρ(relay_rate, Δ_obs_jaccard) = +0.785`; señal binaria `relay_rate>0` vs
`Δ_obs` con AUC 23/24; única excepción `gradio`).
**Pregunta:** ¿la asociación `relevo ↔ Δ_obs` sobrevive **fuera de los 29**?

## 1. Muestra fuera de muestra (sin red)

Estados independientes `cohorte:*` de
`datos/fuente_estados65_min.json.gz` con `dom=deferred` según
`datos/resultado_orto_3e.json` (`corpus=estados65`):

| id | paquete | N | Δ_obs (sellado) |
|---|---|---:|---:|
| `cohorte:click` | click | 89 | 0.048387 |
| `cohorte:flask` | flask | 80 | 0.146341 |
| `cohorte:werkzeug` | werkzeug | 139 | 0.070822 |
| `cohorte:poetry` | poetry | 451 | 0.335420 |
| `cohorte:pydantic` | pydantic | 3160 | 0.009101 |
| `cohorte:rich` | rich | 209 | 0.030928 |

**n = 6** estados, 6 paquetes distintos, ninguno presente en `wheels_29`
(los paquetes `click`, `flask`, `werkzeug`, `poetry`, `pydantic`, `rich` no
están en los 29). `Δ_obs` ya estaba sellado en `resultado_orto_3e.json`; no se
recalcula.

**Exclusiones declaradas:** `peel:*`, `topk:*`, `wandb_*`, `sentry_*` y los 5
`cohorte:*` restantes con `dom=type` (en `dom=type`, `Δ_obs=0` por identidad
algebraica del corpus ORTO 3E: no hay variación para correlacionar). Los
estados derivados son pasos correlacionados de la misma base y no son muestra
independiente (`NOTA_ORTO_3E_V02.md` §188).

## 2. Medición de `relay_rate` (mismo instrumento congelado)

Sobre el grafo de cada estado (`nodos` + `clases import/deferred/type`):

1. `prev.mn.fast_puentes(all_e, nodos)` → lista de puentes.
2. Para cada puente `e=(u,v)`: `_scc` de `fase_py v0.4.0` sobre `L - e`;
   `M(e)` = SCC mayor con el desempate del instrumento; `lost = L - M(e)`;
   `terminal ⇔ no hay SCC de tamaño > 1 en lost` (`C2_size=0`).
3. Enlaces: pares `(a,b)` de puentes con `v(a)=u(b)`, `a≠b`.
4. `relay_links` = enlaces con al menos un extremo no terminal.
5. `relay_rate = relay_links / links` (definición oficial de F1).
   Si `links=0`, `relay_rate=None` (no evaluable).
6. Validación interna: `len(lost)=dc` de `fast_puentes` para cada puente.

No se modifica ningún árbol sellado; los estados y el instrumento se copian a
`datos/` e `instrumento/`.

## 3. Predicciones preregistradas

| # | predicción |
|---|---|
| P1 | `n` evaluables (con `links>0`) = 6 (si alguno queda sin enlaces se reporta y no se imputa) |
| P2 | `ρ(relay_rate, Δ_obs_jaccard) > 0` en la muestra primaria (`n=6`) |
| P3 | `relay_rate>0` se asocia a mayor `Δ_obs`: AUC ≥ 0.75 (si hay ceros y no ceros) |
| P4 | validación `len(lost)=dc` en todos los puentes de los 6 estados |

## 4. Falsador (congelado)

Como quedó escrito en `NOTA_RELEVO_DIRECCION.md` §8:

- `ρ ≤ 0`, **o** IC bootstrap 95% (10,000 remuestreos por pares, semilla
  `20261222`) que cubra `0` ⇒ **`H_RELEVO_OBS` muere** y la correlación de
  `wheels_29` queda como artefacto de `n=10` con 6 ceros.
- Se reporta además `p` exacto de permutación (6! = 720 permutaciones) como
  evidencia secundaria, no como sustituto del falsador.

## 5. Lo que este corte no afirma

- No reabre `H_ORTO_3E` ni F1; no modifica `wheels_29`.
- No usa los estados derivados como muestra independiente.
- Si `n=6` es insuficiente para el IC, el veredicto se reporta tal cual: no se
  cambia el umbral después de ver los datos.
