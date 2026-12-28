# H_RELEVO_DIRECCION — Ley de dirección de puentes (preregistro)

**Fecha:** 22-Dic-2026 · **Estado:** hipótesis preregistrada antes de la corrida
exhaustiva; se evalúa en `NOTA_RELEVO_DIRECCION.md`.
**Base:** `publicacion/salida-4/f1_emparejado/NOTA_F1_EMPAREJADO.md` §7–§8
(trabajo abierto: falta la condición estructural que separa `forward_only` de
`return_only`/`both`; reparto `29/7/2` en los 38 puentes-relevo; 5 paquetes con
`c2_implies_forward_only` fallido).
**Ámbito:** mismos 29 wheels, mismo snapshot congelado, mismos datos sellados.
No se reabre F1, no se tocan árboles sellados, no hay corpus nuevo.

## 1. La pregunta abierta

En los 38 puentes-relevo (`C2_size > 0`) del corte `wheels_29`:

- 29 `forward_only`, 7 `return_only`, 2 `both`, 0 `neither`.
- `c2_implies_forward_only` y `r_implies_terminal` fallan en 5/29 paquetes
  (`anthropic`, `dagster`, `huggingface_hub`, `mlflow`, `pinecone`).

La regularidad empírica «todo relevo es forward-only» quedó falsificada como ley
universal. Queda abierta la condición estructural que sí separa las direcciones.

## 2. Hipótesis preregistrada (ley de dirección)

Sea `G` el grafo de un paquete, `L` su SCC mayor, `e=(u,v)` un **puente**
(`u,v ∈ L` y `|SCC_mayor(G-e)| < |L|`). Sea `M(e)` el SCC mayor de `G-e`
(criterio del instrumento: `sorted(cs, key=(-len(c), c[0]))[0]` sobre los SCC
de tamaño > 1) y `lost(e) = L - M(e)`. Definición del instrumento:

- `F(e) = lost(e) - Reach(M, G-e)` (vértices que `M` no alcanza tras el corte)
- `R(e) = lost(e) - Reach(M, (G-e)^R)` (vértices que no alcanzan `M`)
- `lado`: `forward_only` si `F>0, R=0`; `return_only` si `F=0, R>0`;
  `both` si `F>0, R>0`; `neither` si `F=R=0`.

**Ley.** Para todo puente `e=(u,v)`:

1. Exactamente uno de estos tres casos se cumple: `u ∈ M(e)`, `v ∈ M(e)`,
   `u ∉ M(e) y v ∉ M(e)`. Nunca `u,v ∈ M(e)`.
2. `forward_only ⇔ u ∈ M(e)`.
3. `return_only ⇔ v ∈ M(e)`.
4. `both ⇔ u ∉ M(e) y v ∉ M(e)`.
5. Equivalencias en magnitudes: `u∈M ⇒ F=dc, R=0`; `v∈M ⇒ F=0, R=dc`;
   ninguno ⇒ `F>0` y `R>0`.

### Predicciones preregistradas (tolerancia 0)

| # | predicción | valor esperado |
|---|---|---|
| P1 | puentes totales verificados | 5,780 |
| P2 | ley (predicción de `lado` = `lado` sellado) | 5,780 / 5,780 |
| P3 | equivalencias `F/R` de (5) | 5,780 / 5,780 |
| P4 | `len(lost)=dc` y `len(M)=M` sellados | 5,780 / 5,780 |
| P5 | `u∈M y v∈M` simultáneo | 0 / 5,780 |
| P6 | reparto de los 38 relevos | 29 fwd / 7 ret / 2 both / 0 neither |
| P7 | paquetes donde algún relevo no es `forward_only` | exactamente los 5 sellados |
| P8 | premisas del teorema en los 38 relevos (§3) | 38 / 38 |

### Falsador

Si **un solo** puente de los 5,780 tiene `lado` sellado distinto de la
predicción por membresía en `M(e)`, o si alguna de las equivalencias `F/R` falla,
o si `u,v ∈ M(e)` ocurre, o si `len(lost)/len(M)` discrepa del instrumento
sellado, la ley se reporta falsada y no se publica como hallazgo. No hay
tolerancia ni exclusiones.

## 3. Teorema que respalda la hipótesis (por qué P(avance) alta)

**Lema.** Al retirar una arista `e=(u,v)` con `u,v∈L`, ninguna SCC de `G-e`
puede mezclar vértices de `L` con vértices fuera de `L`, y las SCC ajenas a `L`
no cambian. (Si una SCC de `G-e` contuviera `x∉L` y `a∈L`, en `G` se tendría
`x↔a` y `a↔y` para todo `y∈L`, luego `x∈L`, contradicción.)

**Teorema.** Sea `D` la condensación (DAG) de `L-e`.

1. El SCC `c(v)` que contiene `v` es la **única fuente** de `D`, y `c(u)` el
   **único sumidero** de `D`. Todo vértice de `D` es alcanzable desde `c(v)` y
   alcanza `c(u)`.
2. `M` nunca contiene a la vez `u` y `v`.
3. Se cumple la ley de §2.

**Demostración.**

- *Fuente/sumidero.* Para cualquier vértice `x∈L`, en `G` hay un camino de `x`
  a `u`. Un camino simple de `x` a `u` no puede usar la arista `e=(u,v)` (tras
  usarla llegaría a `v` y tendría que volver a `u`, repitiendo `u`), así que
  existe en `L-e`: toda SCC alcanza `c(u)`. Como `c(u)` no puede tener arista
  saliente hacia otra SCC (esa SCC alcanzaría `c(u)` y `c(u)` la alcanzaría, y
  serían la misma), `c(u)` es sumidero único. Dualmente, un camino simple de
  `v` a `x` no puede usar `e` (repetiría `v`), así que `c(v)` alcanza todas las
  SCC y no tiene aristas entrantes de otra SCC: fuente única.
- *Trichotomía.* `lost = L - M ≠ ∅` (e es puente). Todo `x∈lost` o no es
  alcanzable desde `M` (`x∈F`) o no alcanza `M` (`x∈R`); si ambas cosas
  ocurrieran, `x` estaría en la SCC de `M`. Luego `lost = F ∪ R`.
- *`u∈M`.* Entonces `M=c(u)` es el sumidero único: no alcanza ninguna otra SCC,
  luego `F=lost`; y toda SCC alcanza `M`, luego `R=∅`. Dirección `forward_only`.
- *`v∈M`.* `M=c(v)` es la fuente única: ninguna otra SCC la alcanza, luego
  `R=lost`; y `M` alcanza todo, luego `F=∅`. Dirección `return_only`.
- *`u∉M, v∉M`.* `M≠c(v)` y `M≠c(u)`. `c(v)` (fuente) no es alcanzable desde
  `M`, luego `c(v)⊆F`; `c(u)` (sumidero) no alcanza `M`, luego `c(u)⊆R`. Ambas
  no vacías: `both`.
- *`u,v∈M` imposible.* Si `u,v∈M` entonces `c(u)=c(v)=M` sería a la vez fuente
  y sumidero de `D`, luego `D` solo tiene un vértice y `lost=∅`, contradiciendo
  que `e` es puente.

El teorema no usa ninguna métrica de fase ni de ciclos: sólo el **orden** del
cociente `D` y la posición del SCC mayor `M` entre la fuente `c(v)` y el
sumidero `c(u)`. En ese sentido la dirección de un relevo **no es un grado de
libertad independiente** del corte: es una función de la geometría de `G-e`.
La regularidad sellada «15/15 forward-only» (4 paquetes) era un caso particular
(`u∈M` en todos esos 15 puentes), no una ley.

## 4. Método de verificación (exacto, autocontenido)

- Entradas congeladas en `datos/`: `grafos_29.json` (nodos y clases
  `import/deferred/type`; reconstruye `G` sin wheels) y `relevo_wheels_29.json`
  (puentes con `dc, M, F, R, C2_size, lado` sellados).
- Instrumento vendorizado en `instrumento/` (`fase_py.py` v0.4.0 y módulos
  congelados).
- Para cada paquete: se reconstruye `G`, se halla `L` y se recorre la lista
  sellada de puentes. Para cada puente se calcula el SCC mayor de `G-e` con
  `fase_py._scc` sobre el subgrafo inducido por `L` (exacto por el Lema), se
  elige `M(e)` con el mismo desempate del instrumento y se comparan
  `len(lost)=dc` y `len(M)=M` sellados antes de juzgar la ley.
- Las premisas del teorema (fuente/sumidero/alcanzabilidad en `D`) se comprueban
  explícitamente en los 38 relevos.

Hashes de entradas:

| entrada | sha256 |
|---|---|
| `datos/grafos_29.json` | `9f8f687e5e9a39ececfa76fdde50f842f6097f25a2f6de01749445e4fd176033` |
| `datos/relevo_wheels_29.json` | `d6a19dd3cce09b8a0fcc9256c5ebbbd545532724602b7a876f5bd82d487b3533` |
| `instrumento/fase_py.py` (v0.4.0) | `52585d9f143509c9c901d2300a55e0b47aac32f5080e68a5c96d9a3017d90152` |

## 5. Lo que este corte no afirma

- No reabre F1 ni modifica `NOTA_F1_EMPAREJADO.md`.
- No añade paquetes ni cambia snapshot.
- No afirma independencia de otros ejes; sólo cierra la condición de dirección.

## 6. Siguiente pestaña candidata (donde hay probabilidad de avanzar)

Cerrada la dirección, el único eje abierto de §8 queda **`H_RELEVO_OBS`**
(`ρ(relay_rate, Δ_obs_jaccard) = +0.785`, `n=10` deferred; señal binaria
`relay_rate>0` vs `Δ_obs` con AUC 23/24, única excepción `gradio`). Su valor
estratégico es que conectaría `relevo` con el eje de observabilidad `Δ_obs`
del corpus ORTO 3E. Requiere prueba **fuera de muestra** (paquetes nuevos,
mismo instrumento, `dom=deferred`), con falsador preregistrado: `ρ ≤ 0` o IC
bootstrap 95% que cubra 0 ⇒ `H_RELEVO_OBS` muere y la correlación queda como
artefacto de `n=10` con 6 ceros.
