# Adendo v1.1.0 — la trampa `M_global` vs `M_inducida` no toca `wheels_29`, pero reescribe el pico `both` de PyPI

**Fecha:** 28-Dic-2026 · **Estado:** adendo de cierre; no reabre ninguna
hipótesis y no modifica ningún árbol sellado de `v1.0.0`.
**Base:** `investigacion-relevo-tasa-both/` y `investigacion-relevo-beta/`
(copias byte-idénticas en `addendum/corte-tasa-both/` y `addendum/corte-beta/`;
sus `SHA256SUMS*.txt` se verifican aquí sin cambios).
**Licencia:** código GPL-3.0-or-later; notas, datos, salidas y manifiestos
CC BY 4.0; `instrumento/fase_py.py` upstream MIT.

## 1. Qué añade este adendo

`v1.0.0` (salida-5, commit `05fa87f`) publica dos cortes: la ley de dirección
`H_RELEVO_DIRECCION` (5,780/5,780) y la falsación fuera de muestra de
`H_RELEVO_OBS` (`ρ = +0.0926`, IC 95 % `[−0.8944, +0.9487]`).

Después de ese cierre aparecieron dos cortes que **no crean resultados
nuevos**, pero sí **corrigen una definición** y **acotan el alcance** de una
hipótesis ya publicada. Este adendo los integra de forma explícita, más un
chequeo barato que faltaba y que era la condición para poder afirmar sin
letra pequeña que `v1.0.0` sigue siendo válido tal como está escrito:

1. **Chequeo nuevo (este adendo):** ¿la discrepancia de definición
   `M_global ≠ M_inducida`, que en PyPI mueve 7 de 587 puentes, altera algún
   registro de `wheels_29`? → **No: 0 de 5,780.**
2. **Corrección de cifra (PyPI):** el pico `both` primario `4/6` pasa a
   `0/3` bajo la definición inducida; el agregado de los 90 paquetes pasa de
   `6/47` a `2/44` (OR 1.473, Fisher `p = 0.646`). `H_RELEVO_TASA_BOTH` queda
   **falsada**.
3. **Alcance de `β`:** `β` ciclomático de la fibra **no es un predictor
   independiente** del relevo; es identidad con `w ≥ 2`. `H_RELEVO_BETA` queda
   reducida a identidad; `β_lost` y `β_cond` fallan como predictores.

Nada de `v1.0.0` se reescribe: los dos bundles sellados de `relevo_direccion/`
y `relevo_obs_oos/` conservan sus bytes y sus manifiestos.

## 2. Chequeo `M_global` vs `M_inducida` sobre `wheels_29`

**Pregunta.** En los 90 paquetes PyPI, el instrumento guardado calculaba
`M(e)` como el SCC mayor de `G − e` (**global**). La definición canónica del
corte de orden es el SCC mayor de `L − e` con `L = SCC mayor de G`
(**inducida**). Las dos difieren en `7/587` puentes y eso convierte el pico
`both` primario de `4/6 = 66.7 %` a `0/3 = 0 %`. ¿Ocurre lo mismo en
`wheels_29`, la muestra sobre la que está escrita la ley de dirección?

**Método.** No hace falta recalcular el grafo completo por puente. Retirar una
arista intra-`L` no cambia las SCC ajenas a `L` (lema ya demostrado en
`relevo_direccion/DISENO_H_RELEVO_DIRECCION.md`), así que

    SCC(G − e) = SCC(L − e) ∪ {C : C SCC de G, C ∩ L = ∅}

y `M_G(e)` se obtiene comparando `M_L(e)` contra el mayor SCC externo
`max_outside` bajo la clave `(−|C|, min nodo)`. El chequeo recomputa las dos
definiciones para los 5,780 puentes y valida antes que la definición global
reproduce exactamente lo sellado.

**Resultado (`addendum/resultado_wheels29_m_induced.json`, 7/7 checks).**

| comprobación | valor |
|---|---:|
| puentes | 5,780 |
| `M_G` reproduce `M` y `dc` sellados | 5,780/5,780 |
| `C2_size` global reproduce el sellado | 5,780/5,780 |
| `lado` global reproduce el sellado | 5,780/5,780 |
| relevos sellados | 38 (29/7/2/0) |
| **puentes donde `M_G ≠ M_L`** | **0** |
| de ellos cambian `lado` / `C2` / bit de relevo | 0 / 0 / 0 |

**Por qué sale limpio, y por qué eso no era obvio.** En `wheels_29` sí hay
SCC externas no triviales: **14 de 29 paquetes** tienen al menos una fuera de
`L`. La divergencia exige que el mayor SCC externo **domine** a `M_L(e)`, y
aquí nunca ocurre. El margen `|M_L| − |max_outside|` mínimo observado por
paquete:

| paquete | `L` | `max_outside` | puentes | margen mínimo |
|---|---:|---:|---:|---:|
| `fastapi` | 9 | 5 | 8 | **0** (empate, desempata el nodo mínimo) |
| `databricks-sdk` | 8 | 3 | 6 | 1 |
| `httpx` | 11 | 6 | 8 | 2 |
| `tornado` | 7 | 2 | 5 | 2 |
| `uvicorn` | 9 | 2 | 13 | 6 |
| `jupyter_server` | 17 | 2 | 12 | 12 |
| `sentry-sdk` | 35 | 9 | 23 | 20 |
| `huggingface_hub` | 70 | 3 | 67 | 30 |
| `sqlalchemy` | 119 | 18 | 28 | 96 |
| `wandb` | 219 | 6 | 142 | 185 |
| `prefect` | 308 | 6 | 211 | 266 |
| `dagster` | 510 | 7 | 166 | 493 |
| `mlflow` | 619 | 4 | 376 | 595 |
| `openai` | 1,432 | 5 | 1,154 | 1,372 |

`fastapi` es el caso límite: algún puente deja `|M_L| = |max_outside| = 5` y
el desempate por nodo mínimo resuelve a favor de `M_L`. Es decir, `wheels_29`
**no** está protegido por construcción: está protegido por margen, y en un
paquete por un desempate. Con esa frase se puede afirmar `v1.0.0` sin
ambigüedad.

**Consecuencia para el texto público.** `H_RELEVO_DIRECCION` (5,780/5,780),
el reparto `29/7/2/0`, los 5 paquetes contraejemplo y la identidad de fibra
`w ≥ 2 ⇔ β_sin_lazos ≥ 1` (2 TP / 0 FP / 0 FN / 48 TN en los 50 `both`) **no
se tocan**. La corrección PyPI es una corrección de la muestra PyPI, no de
`wheels_29`.

## 3. La corrección PyPI: `4/6 → 0/3`

Bajo la definición inducida `M(e) = SCC mayor de L − e`, en la muestra
primaria PyPI (`n = 15`, 244 puentes) el estrato `both` queda:

| estrato | guardado (global) | inducido (canónico) |
|---|---:|---:|
| primaria `n=15`, `both` | `4/6` (66.7 %) | **`0/3` (0 %)** |
| todos los 90, `both` | `6/47` (12.8 %) | **`2/44` (4.55 %)** |
| todos los 90, `toca-M` | `17/540` (3.15 %) | `17/543` (3.13 %) |
| OR `both` vs `toca-M` | 4.502 (`p = 0.0068`) | **1.473 (`p = 0.646`)** |

Regla exacta verificada **587/587**: `M_G(e) ≠ M_L(e)` si y solo si el mayor
SCC no trivial externo a `L` domina a `M_L(e)` bajo `(−|C|, min nodo)`. Los 15
paquetes con SCC externa son `coverage`, `dnspython`, `dynaconf`, `gunicorn`,
`invoke`, `joblib`, `jsonschema`, `litestar`, `mistune`, `omegaconf`, `rq`,
`taskiq`, `toolz`, `tortoise-orm`, `typer`; dentro de ellos cambian 7 puentes
(`dynaconf` 1, `joblib` 3, y 3 casos con `M` ausente: `gunicorn` 2, `toolz` 1).
Cuatro de los seis relevos `both` guardados eran exactamente esos espurios.

El residuo: `litestar` es el único paquete con relevos `both` inducidos
(`2/5` vs `2/78`, Fisher `p = 0.0168`), y no replica en ninguno de los otros 25
paquetes con puentes `both`. El test exacto estratificado por paquete no es
significativo (`p_1cola = 0.174`, observado 2 vs esperado 0.803).

**Veredicto:** `H_RELEVO_TASA_BOTH` **falsada** como propiedad geométrica
general de la frontera `both`; el falsador de selección del grafo padre se
dispara.

## 4. `β`: identidad, no predictor

En los 50 puentes `both` de `wheels_29`:

| métrica | TP | FP | FN | TN | lectura |
|---|---:|---:|---:|---:|---|
| `β_max > 0` vs `relay` | 2 | 0 | 0 | 48 | identidad |
| `β_max_sin_lazos > 0` vs `relay` | 2 | 0 | 0 | 48 | identidad |
| `β_lost > 0` vs `relay` | 2 | **5** | 0 | 43 | no predice |
| `β_cond > 0` vs `relay` | 2 | **19** | 0 | 29 | no predice |

La implicación `w(C) ≥ 2 ⇒ β_sin_lazos(C) ≥ 1` vale para toda SCC (si `n ≥ 2`
cada vértice tiene al menos una arista saliente, luego `E ≥ n`); el recíproco
vale al excluir auto-lazos en singletons. `β` certifica la fibra gruesa ya
conocida, no añade una coordenada predictiva.

El matiz de auto-lazos es real y está localizado: en los 44 `both` inducidos
de PyPI, `β_max` **con** auto-lazos da 2 FP (`gunicorn`, `L = 2`, un singleton
de `lost` con auto-lazo: `w = 1`, `E_int = 1`, `β = 1`); `β_max_sin_lazos`
vuelve a la identidad `2/0/0/42`. `β_lost` y `β_cond` dan 11 FP cada uno.

Testigo isomorfo: `mlflow` (`mlflow.tracing.config → mlflow.entities.span`,
`L = 619`, fibra `(w, E_int, β) = (2, 2, 1)`, `C2 = 2`, relevo) frente a
`aiohttp` (`aiohttp.client_middlewares → aiohttp.client_reqrep`, `L = 43`,
fibra `(1, 0, 0)`, `C2 = 0`, terminal). Mismo DAG marcado no ponderado; la
única diferencia es el grosor de la fibra.

## 5. Estado epistémico tras el adendo

**Verificado (afirmable en público):**

- `H_RELEVO_DIRECCION`: `forward_only ⇔ u ∈ M`, `return_only ⇔ v ∈ M`,
  `both ⇔ u,v ∉ M`, `u,v ∈ M` imposible — **5,780/5,780**, 0 mismatches;
  38 relevos con reparto **29/7/2/0**; premisas 38/38.
- Identidad de fibra: `w ≥ 2 ⇔ β_sin_lazos ≥ 1` — 2 TP / 0 FP / 0 FN / 48 TN
  en `wheels_29`; 2/0/0/42 en los 44 `both` inducidos de PyPI.
- `H_RELEVO_OBS` falsada fuera de muestra: `ρ = +0.0926`, IC 95 %
  `[−0.8944, +0.9487]`, `p_perm = 0.90`, AUC 0.667.
- `H_RELEVO_ORDEN` falsada con el testigo `mlflow` vs `aiohttp`.
- `H_RELEVO_TASA_BOTH` falsada: `2/44` vs `17/543`, OR 1.473, Fisher
  `p = 0.646`, estratificado `p = 0.174`; `litestar` único residuo.
- Discrepancia `M_G ≠ M_L`: **7/587** en PyPI (`4/6 → 0/3`), **0/5,780** en
  `wheels_29`.
- `β_lost` y `β_cond` no predicen relevo: 5 FP en 50 y 19 FP en 50;
  11 FP y 11 FP en 44.

**Abierto (no afirmable):**

- `H_RELEVO_DOMINANCIA_EXTERNA` como ley de frontera de definición más allá de
  la identidad de orden ya verificada.
- Posible relación de `β_lost`/`β_cond` con `φ` u observabilidad
  (`H_RELEVO_DIAMANTE`): sin preregistro ni muestra nueva.
- `H_RELEVO_TASA_LADO` en PyPI: OR 1.29, `p = 0.5637`, sin potencia.
- `H_RELEVO_ESPECTRO_SCC`: predecir tasa de relevo desde el espectro
  `{(|C|, β(C))}` del grafo padre.

## 6. Reproducir

```bash
cd addendum
python3.14 -B verificar_wheels29_m_induced.py   # RC 0; 7/7 checks; ~30 s
shasum -a 256 -c SHA256SUMS_ADDENDUM.txt

cd corte-tasa-both && shasum -a 256 -c SHA256SUMS_RELEVO_TASA_BOTH.txt
cd ../corte-beta   && shasum -a 256 -c SHA256SUMS_RELEVO_BETA.txt
```

## 7. Lo que este adendo no afirma

- No afirma que `v1.0.0` fuera incorrecto: sus dos cortes se sostienen
  íntegros. Afirma que el pico `both` de **PyPI** era un artefacto de
  definición y que en `wheels_29` esa trampa tiene efecto nulo.
- No afirma que `litestar` sea una ley: es un paquete, `2/5`, sin réplica.
- No abre `H_RELEVO_DOMINANCIA_EXTERNA` ni la rama `β_cond → φ`.
- No descarga paquetes nuevos ni usa red: todo se lee de entradas congeladas.
