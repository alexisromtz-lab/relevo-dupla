# H_RELEVO — dupla cerrada: ley de dirección de puentes y falsación fuera de muestra de `H_RELEVO_OBS`

**Fecha:** 22-Dic-2026 · **Estado:** corte doble cerrado; `H_RELEVO_DIRECCION`
confirmada como teorema de orden exacto y `H_RELEVO_OBS` **falsada fuera de
muestra**. **Base:** `publicacion/salida-4/f1_emparejado/NOTA_F1_EMPAREJADO.md`
§7–§8. **Ámbito:** mismos 29 wheels y snapshot congelado para la dirección;
estados independientes `cohorte:*` de `fuente_estados65_min` para la prueba
fuera de muestra. No se reabre F1, no se toca `salida-4` (`73b7462`) ni los
sellos previos.
**Licencia:** código GPL-3.0-or-later; notas, JSON, salidas y manifiestos
CC BY 4.0; `instrumento/fase_py.py` upstream MIT (ver `LICENSES.md`).

## 1. Resultado en una línea

La dirección de un puente **no es un grado de libertad independiente**: queda
fijada por la posición del SCC mayor `M(e)` en la condensación de `L - e`
(`5,780/5,780`, 0 mismatches). La asociación post-hoc `relevo ↔ Δ_obs`
(`ρ = +0.785` en `deferred n=10`) **no sobrevive** a la única muestra
independiente sin red (`n=6`: `ρ = +0.0926`, IC 95 % cubre 0; el falsador
preregistrado se dispara).

## 2. Bloque A — `H_RELEVO_DIRECCION` (confirmada, exacta)

Sea `L` el SCC mayor de `G` y `e = (u, v)` un puente; `M(e)` el SCC mayor de
`G - e`; `lost = L - M(e)`. La ley verificada con tolerancia 0 es:

| membresía en `M(e)` | lado | n / 5,780 | en los 38 relevos |
|---|---|---:|---:|
| `u ∈ M(e)` | `forward_only` | 2,737 | 29 |
| `v ∈ M(e)` | `return_only` | 2,993 | 7 |
| `u ∉ M(e) ∧ v ∉ M(e)` | `both` | 50 | 2 |
| `u ∈ M(e) ∧ v ∈ M(e)` | imposible | 0 | 0 |
| `neither` | imposible | 0 | 0 |

- Ley de dirección y equivalencias `F/R`: **5,780 / 5,780**; membresía y
  `len(lost)=dc`, `len(M)=M` sellados: **5,780 / 5,780**.
- Relevos: **38 / 38** (reparto exacto `29 / 7 / 2 / 0`).
- Paquetes con algún relevo no `forward_only`: exactamente `anthropic`,
  `dagster`, `huggingface_hub`, `mlflow`, `pinecone` (5/29); los otros 24 no
  tienen relevos no forward-only. No son anomalías: tienen un relevo con
  `v ∈ M` o ambos extremos fuera de `M`.
- Premisas del teorema (fuente `c(v)`, sumidero `c(u)`, alcanzabilidad en la
  condensación) verificadas en **38 / 38** relevos.
- **Prueba:** la condensación de `L - e` es un DAG con fuente única `c(v)` y
  sumidero único `c(u)`; `M(e)` ocupa uno de los tres lugares (sumidero →
  `forward_only`, fuente → `return_only`, interior → `both`); `u,v ∈ M`
  simultáneo contradiría que `e` es puente (`D` tendría un solo vértice y
  `lost = ∅`). No usa métricas de fase ni de ciclos: sólo el **orden** del
  cociente. Detalle en `relevo_direccion/DISENO_H_RELEVO_DIRECCION.md` §3.

## 3. Bloque B — `H_RELEVO_OBS` (falsada fuera de muestra)

Muestra primaria preregistrada: los 6 estados independientes `cohorte:*` con
`dom=deferred` de `fuente_estados65_min.json.gz` (`click`, `flask`, `poetry`,
`pydantic`, `rich`, `werkzeug`; ninguno en `wheels_29`). `Δ_obs` sellado en
`resultado_orto_3e.json`; `relay_rate` medido con el mismo instrumento
congelado (`fase_py v0.4.0`).

| id | paquete | `relay_rate` | `Δ_obs` |
|---|---|---:|---:|
| `cohorte:flask` | flask | 0.500000 | 0.146341 |
| `cohorte:pydantic` | pydantic | 0.500000 | 0.009101 |
| `cohorte:poetry` | poetry | 0.088235 | 0.335420 |
| `cohorte:click` | click | 0.000000 | 0.048387 |
| `cohorte:rich` | rich | 0.000000 | 0.030928 |
| `cohorte:werkzeug` | werkzeug | 0.000000 | 0.070822 |

- `ρ(relay_rate, Δ_obs_jaccard) = +0.0926`; IC bootstrap 95 %
  `[−0.8944, +0.9487]` (cubre 0); `p` exacta de permutación (720) = `0.90`;
  AUC (`relay_rate>0` vs `=0`) = `0.667` (`< 0.75`).
- **El falsador preregistrado se dispara** (IC cubre 0) ⇒ `H_RELEVO_OBS`
  muere; la correlación `+0.785` de `wheels_29` (`deferred n=10`, 6 ceros)
  queda como artefacto de muestra pequeña. `pydantic` tiene
  `relay_rate=0.50` con `Δ_obs≈0.0091` y `poetry` el mayor `Δ_obs` con
  `relay_rate=0.088`.
- Controles: `dc` validado (`len(lost)=dc`) en todos los puentes de los 11
  estados `cohorte:*`; sin solape de paquetes con `wheels_29`; control
  `dom=type` (5 estados) con `Δ_obs=0` y `textual` con `relay_rate=0.0309`
  confirma que el relevo no es función de `Δ_obs`. Detalle en
  `relevo_obs_oos/NOTA_RELEVO_OBS_OOS.md`.

## 4. Verificación y reproducibilidad (ejecución fresca en esta sesión)

Ambos cortes se re-ejecutaron **frescos** en un directorio scratchpad de esta
sesión (copia aislada; los sellos originales quedaron byte-idénticos):

| bloque | corrida fresca | RC | salida sustantiva |
|---|---|---:|---|
| `relevo_direccion/verificar_direccion.py` | 148.9 s | 0 | idéntica al JSON sellado salvo `tiempo_s` |
| `relevo_obs_oos/medir_relevo_obs_oos.py` | 6.4 s | 0 | idéntica al JSON sellado salvo `tiempo_s` por estado |

Manifiestos de los bundles copiados: `6/6` y `16/16` (dirección), `5/5` y
`15/15` (obs), todos `OK`. El verificador offline del paquete
(`verificar_publicacion.py`, sin red) comprueba manifiestos, hashes de
entradas, procedencia y los valores aquí citados.

## 5. Qué queda cerrado y qué no

- **Cerrado:** `H_RELEVO_DIRECCION` (teorema de orden exacto, 5,780/5,780) y
  `H_RELEVO_OBS` (falsación fuera de muestra, `n=6`).
- **No cambia:** F1 (`ρ(φ, relay_rate) = −0.2671` deferred `n=10`; el
  falsador no se dispara), ni el snapshot, ni los sellos previos.
- **No afirma:** independencia de ejes; `n=6` no prueba ausencia de la
  asociación en todo dominio, sólo que no sobrevive al falsador preregistrado
  en la única muestra independiente disponible sin red.
- **Abierto (orden propuesto):**
  1. `H_RELEVO_ORDEN`: caracterizar `C2(e) > 0` (relevo) en la condensación
     `Cond(L - e)` sobre los mismos 5,780 puentes, con falsador de perfil de
     intervalo y proyección del núcleo `M(e)`. Un primer cálculo exploratorio
     de esta sesión (sólo referencia; se re-ejecutará y sellará en su propio
     corte) muestra que en los 38 relevos existe **otro** SCC no trivial
     además de `M(e)`; la pregunta abierta es si el bit de relevo es un
     invariante geométrico del poset o de la **fibra** interna de los SCC.
  2. Ampliación de la muestra independiente en PyPI (`n ≥ 15` `deferred`) sólo
     después de (1), para replicar F1 con potencia y probar fuera de muestra
     lo que salga de `H_RELEVO_ORDEN`.

## 6. Conexiones geométricas y ramas de investigación

**Lectura proyectiva de la ley de dirección.** En el cociente
`D = Cond(L - e)` (DAG con fuente `c(v)` y sumidero `c(u)`), `M(e)` funciona
como **punto al infinito** distinguido: `forward_only`/`return_only`/`both`
son el signo del puente respecto a esa posición (sumidero, fuente o interior).
Los 50 puentes `both` (ninguno de `u,v` en `M`) son la **zona de frontera**
fuera del núcleo dominante, el análogo combinatorio de la frontera que separa
estratos en las geometrías R22–R25 y del borde donde una proyección colapsa
estratos distintos (`H_DIM_ORBITAL`, `projection/1`).

**Proyección que separa `C2>0` (hipótesis a probar en el corte siguiente).**
Colapsar `M(e)` a un punto y mirar la gráfica reducida sobre la frontera
`lost`. La pregunta falsable es si los 38 relevos caen siempre en aristas que
conectan estratos distintos tras ese colapso y los 5,742 no-relevos no. La
advertencia geométrica ya visible: el colapso a un punto **olvida la fibra**
(el tamaño/contenido cíclico de cada SCC); dos puentes pueden compartir el
mismo poset sin pesos y diferir en `C2>0` porque un nodo de la frontera es un
SCC no trivial en un caso y un singleton en el otro. Una proyección fiel debe
declarar ese kernel y conservar el peso de fibra (o al menos el indicador
«SCC no trivial»), igual que en `H_DIM_ORBITAL` la imagen orbital exige
conservar el tamaño de fibra/órbita para no falsear proporciones.

**Ramas posibles (programáticas, no afirmadas como leyes medidas):**

- `H_RELEVO_FIBRA`: el objeto canónico del puente es la **condensación
  ponderada** `(D, c(v), c(u), M(e), w)` con `w(C)=|C|` (y opcionalmente el
  número ciclomático interno `β(C)`); `C2(e)>0` es la existencia de un nodo
  no-`M` con fibra cíclica. Predicción: en muestra nueva, toda proyección que
  olvide `w` tendrá pares con el mismo perfil unweighted y distinto `C2`.
- `H_RELEVO_PUNTO_INFINITO`: estudiar la tasa de relevo por estrato
  (frontera `both` vs `forward_only` vs `return_only`) y su asimetría de
  orientación; en el snapshot sellado los conteos son `2/50 = 4.0 %`
  (`both`), `29/2,737 = 1.06 %` (`forward_only`), `7/2,993 = 0.23 %`
  (`return_only`) — observable exploratorio, a replicar fuera de muestra, no
  ley.
- `H_RELEVO_DUALIDAD`: invertir el grafo intercambia `forward_only` y
  `return_only` y conserva `C2`; la asimetría `2,737/2,993` y `29/7` mide
  cuánto rompe la orientación de importaciones la simetría dual.
- `H_RELEVO_BETA`: refinar el peso de fibra a `β = E - V + 1` dentro de cada
  SCC de `lost` y cruzar con `φ`/`Δ_obs` de ORTO 3E, sólo con muestra nueva.
- Analogías de encuadre (no mediciones): dualidad proyectiva, límite continuo
  `n→∞`, torsión/cociente por el núcleo y compresión holográfica de la
  frontera; se registran como guía conceptual, nunca como teorema.

## 7. Contenido del paquete

- `relevo_direccion/` — cortes sellados: `DISENO_H_RELEVO_DIRECCION.md`,
  `NOTA_RELEVO_DIRECCION.md`, `ORDEN_OPERATIVO_RELEVO_DIRECCION.md`,
  `verificar_direccion.py`, `resultado_relevo_direccion.json`,
  `salida_relevo_direccion.txt`, `datos/`, `instrumento/`, `SHA256SUMS*.txt`.
- `relevo_obs_oos/` — cortes sellados: `DISENO_H_RELEVO_OBS_OOS.md`,
  `NOTA_RELEVO_OBS_OOS.md`, `medir_relevo_obs_oos.py`,
  `resultado_relevo_obs_oos.json`, `salida_relevo_obs_oos.txt`, `datos/`,
  `instrumento/`, `SHA256SUMS*.txt`.
- `NOTA_DUPLA_RELEVO.md` — esta nota.
- `verificar_publicacion.py` — verificador offline de sellos, hashes y
  resultados.
- `LICENSE`, `LICENSE-CC-BY-4.0.txt`, `LICENSE-MIT-fase_py.txt`,
  `LICENSES.md`, `README.md`, `RELEASE_NOTES_v1.0.0.md`, `CITATION.cff`,
  `.zenodo.json`, `zenodo.md`, `depositar_zenodo.py`,
  `SHA256SUMS_PUBLICACION.txt`, `relevo-dupla-v1.0.0.tar.gz`.

## 8. Reproducir

```bash
cd /Users/marlene/lanzamiento-corpus/publicacion/salida-5
python3.14 -B verificar_publicacion.py                  # VERDE, sin red
shasum -a 256 -c SHA256SUMS_PUBLICACION.txt

cd relevo_direccion
python3.14 -B verificar_direccion.py                    # ~149 s; 11/11 checks
shasum -a 256 -c SHA256SUMS_RELEVO_DIRECCION.txt
shasum -a 256 -c SHA256SUMS.txt

cd ../relevo_obs_oos
python3.14 -B medir_relevo_obs_oos.py                   # ~6 s; falsador dispara
shasum -a 256 -c SHA256SUMS_RELEVO_OBS_OOS.txt
shasum -a 256 -c SHA256SUMS.txt
```

No se toca `publicacion/salida-4` (commit `73b7462`, tag `v1.0.0`): queda
byte-idéntica.
