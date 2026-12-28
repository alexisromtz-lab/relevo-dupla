# H_RELEVO_DIRECCION — Ley de dirección de puentes (resultado)

**Fecha:** 22-Dic-2026 · **Estado:** corte cerrado, hipótesis **confirmada en los
5,780 puentes** (0 mismatches, tolerancia 0); prescribe el diseño en
`DISENO_H_RELEVO_DIRECCION.md`.
**Licencia:** código GPL-3.0-or-later; nota, JSON y salida CC BY 4.0.
**Base:** `publicacion/salida-4/f1_emparejado/NOTA_F1_EMPAREJADO.md` §7–§8.
**Ámbito:** mismos 29 wheels y snapshot congelado; no se reabre F1, no se tocan
árboles sellados.

## 1. Resultado en una línea

La dirección de un puente **no es un grado de libertad independiente**: queda
fijada por la posición del SCC mayor `M(e)` en la condensación de `L - e`.

- `u ∈ M(e) ⇔ forward_only` → **2,737 / 5,780** puentes.
- `v ∈ M(e) ⇔ return_only` → **2,993 / 5,780** puentes.
- `u ∉ M(e) y v ∉ M(e) ⇔ both` → **50 / 5,780** puentes.
- `u ∈ M(e) y v ∈ M(e)` → **0 / 5,780** (imposible).
- `neither` → **0 / 5,780** (imposible).

En los **38 puentes-relevo**:

| dirección | n | membresía |
|---|---:|---|
| `forward_only` | 29 | `u ∈ M(e)` |
| `return_only` | 7 | `v ∈ M(e)` |
| `both` | 2 | ninguno de `u,v` en `M(e)` |
| `neither` | 0 | imposible |

El reparto `29/7/2` sellado se reproduce exactamente y la ley acierta **38/38**
en relevos y **5,780/5,780** en todos los puentes.

## 2. Verificación (tolerancia 0)

Ejecución: `python3.14 -B verificar_direccion.py` (216 s; 11/11 checks verde).

| check | resultado |
|---|---|
| puentes totales | 5,780 |
| ley de dirección (`lado` sellado = predicción) | **5,780 / 5,780** |
| equivalencias `F/R` (`u∈M⇒F=dc,R=0`; `v∈M⇒F=0,R=dc`; ninguno⇒`F,R>0`) | **5,780 / 5,780** |
| `len(lost)=dc` y `len(M)=M` sellados (valida cálculo acelerado) | **5,780 / 5,780** |
| `u∈M y v∈M` simultáneo | 0 / 5,780 |
| relevos verificados | **38 / 38** |
| reparto de relevos | 29 / 7 / 2 / 0 |
| paquetes con algún relevo no `forward_only` | exactamente `anthropic`, `dagster`, `huggingface_hub`, `mlflow`, `pinecone` |
| premisas del teorema en los 38 relevos (fuente `c(v)`, sumidero `c(u)`, alcanzabilidad) | **38 / 38** |
| mismatches | **0** |

### Explicación exacta de los 5 paquetes contraejemplo

Los relevos no `forward_only` son:

- `anthropic`: `anthropic._types -> anthropic._response` (`return_only`, `v∈M`).
- `dagster`: 3 relevos `return_only` (`_serdes` y `schedule_type`, `v∈M`).
- `huggingface_hub`: `huggingface_hub.utils._runtime -> huggingface_hub`
  (`both`, ni `u` ni `v` en `M`).
- `mlflow`: 2 relevos `return_only` (`mlflow.tracing.config -> entities.span`
  y `mlflow.transformers.model_io -> utils.model_utils`).
- `pinecone`: 1 `return_only` (`_internal.http_client -> pinecone`, `v∈M`) y 1
  `both` (`pinecone.admin -> pinecone.admin.admin`, ninguno en `M`).

Los otros 5 paquetes con relevos (`fastapi`, `openai`, `prefect`, `sentry-sdk`,
`wandb`) tienen todos sus relevos con `u∈M` (`forward_only`). Los 19 paquetes
restantes no tienen relevos. Por eso `c2_implies_forward_only` y
`r_implies_terminal` pasaban en 24/29: no era una ley, era la ausencia de
relevos en 19 paquetes más la coincidencia `u∈M` en los 15 relevos de 5
paquetes. La regularidad «todo relevo es forward-only» queda **sustituida** por
la ley de membresía.

## 3. Teorema (por qué es exacto y no una coincidencia)

Sea `D` la condensación (DAG) de `L - e`. Entonces:

1. `c(v)` es la **única fuente** de `D` y `c(u)` el **único sumidero**; todo
   vértice de `D` es alcanzable desde `c(v)` y alcanza `c(u)`.
2. `M(e)` es el SCC mayor; `lost = L - M = F ∪ R` y `F = lost` si `M=c(u)`,
   `R = lost` si `M=c(v)`, y `F,R` no vacíos si `M` es interior.
3. Es imposible `u,v ∈ M(e)` (si lo fueran, `D` tendría un solo vértice y
   `lost=∅`, contradiciendo que `e` es puente).

Demostración completa en `DISENO_H_RELEVO_DIRECCION.md` §3. La prueba es
elemental (caminos simples que no pueden usar `e`) y determina el resultado sin
métricas de fase ni de ciclos: sólo el **orden** del cociente.

**Lectura en geometría/grados de libertad:** el corte de un puente produce un
DAG con fuente `c(v)` y sumidero `c(u)`; la dirección es simplemente dónde cae
el SCC mayor `M` en ese orden parcial (sumidero → forward, fuente → return,
interior → both). La dirección se elimina del espacio de parámetros del relevo:
es una función del corte, no un eje nuevo.

## 4. Método

- `datos/grafos_29.json` (sha256 `9f8f687e…`) reconstruye `G` desde nodos y
  clases sin wheels; `datos/relevo_wheels_29.json` (sha256 `d6a19dd3…`) aporta
  los 5,780 puentes sellados con `dc, M, F, R, C2_size, lado`.
- `M(e)` se calcula con `fase_py._scc` (v0.4.0, sha256 `52585d9f…`) sobre el
  subgrafo inducido por `L`; es exacto por el lema de que las SCC ajenas a `L`
  no cambian al retirar una arista intra-`L`. La exactitud se valida contra
  `dc` y `M` sellados en los 5,780 puentes (check `membresia_5780_de_5780`).
- Las premisas del teorema se comprueban explícitamente en los 38 relevos
  (`condensacion` en `verificar_direccion.py`).

## 5. Contenido de este corte

- `DISENO_H_RELEVO_DIRECCION.md` — preregistro, teorema, predicciones, falsador.
- `verificar_direccion.py` — verificador exacto autocontenido.
- `resultado_relevo_direccion.json` — resultado completo (por paquete, premisas,
  mismatches, hashes).
- `salida_relevo_direccion.txt` — resumen legible.
- `datos/` — `grafos_29.json`, `relevo_wheels_29.json` (copias congeladas).
- `instrumento/` — instrumento congelado vendorizado (procedencia en
  `PROVENANCE.md`).
- `SHA256SUMS_RELEVO_DIRECCION.txt` — manifiesto de entregables del corte.
- `SHA256SUMS.txt` — manifiesto de todo el bundle.

## 6. Reproducir

```bash
cd /Users/marlene/lanzamiento-corpus/investigacion-relevo-direccion
python3.14 -B verificar_direccion.py
shasum -a 256 -c SHA256SUMS_RELEVO_DIRECCION.txt
shasum -a 256 -c SHA256SUMS.txt
```

## 7. Lo que este corte no afirma

- No cambia F1 (`ρ(φ, relay_rate)` sigue sin disparar el falsador).
- No añade paquetes ni snapshot; es una relectura estructural de los mismos 29.
- No prueba independencia con otros ejes; cierra únicamente la condición de
  dirección.

## 8. Siguiente hipótesis donde hay probabilidad de avanzar

Cerrada la dirección, el único eje abierto de §8 es **`H_RELEVO_OBS`**
(`ρ(relay_rate, Δ_obs_jaccard) = +0.785` en `deferred n=10`; señal binaria
`relay_rate>0` vs `Δ_obs` con AUC 23/24). Es la única hipótesis que conectaría
`relevo` con el eje de observabilidad de ORTO 3E.

Diseño preregistrable ya disponible **sin red**: usar como fuera de muestra los
estados independientes `cohorte:*` de `fuente_estados65_min.json.gz` (6 paquetes
`dom=deferred` nuevos: `click`, `flask`, `werkzeug`, `poetry`, `pydantic`,
`rich`; `Δ_obs` ya medido en `resultado_orto_3e.json`), midiendo `relay_rate`
con el mismo instrumento congelado. Falsador: `ρ ≤ 0` o IC bootstrap 95% que
cubra 0 ⇒ `H_RELEVO_OBS` muere y la correlación queda como artefacto de `n=10`
con 6 ceros. Los estados `peel:*`/`topk:*`/`wandb_*` **no** son muestra
independiente (pasos correlacionados de la misma base, ya advertido en
`NOTA_ORTO_3E_V02.md` §188).
