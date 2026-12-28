# H_RELEVO_BETA — el número ciclomático de la fibra es identidad, no predictor independiente; los rangos del DAG fallan (resultado)

**Fecha:** 22-Dic-2026 · **Estado:** corte cerrado; `H_RELEVO_BETA` **no es un
predictor independiente**: `β_max>0` (sin auto-lazos) equivale exactamente a
`C2>0` (`w(C)≥2` en una SCC de `lost`), con 0 FP y 0 FN en 50 `both` de
`wheels_29`, 6 `both` primarios PyPI (definición global) y 44 `both`
inducidos de los 90. Los rangos ciclomáticos de `lost`/`D` no predicen el
relevo (5 y 19 FP en los 50). El testigo `mlflow` vs `aiohttp` confirma la
fibra pero no un grado de libertad nuevo. **Base:**
`investigacion-relevo-orden/NOTA_RELEVO_ORDEN.md` §2.2 y §4;
`investigacion-relevo-pypi/NOTA_REPLICA_PYPI.md` §5;
`investigacion-relevo-tasa-both/NOTA_RELEVO_TASA_BOTH.md` §2. **Ámbito:**
`wheels_29` + 90 paquetes PyPI ya medidos; sin red, sin descargas nuevas.
**Licencia:** código GPL-3.0-or-later; nota, JSON, salida y manifiestos
CC BY 4.0.

## 1. Resultado en una línea

La fibra perdida de un puente es una familia de pares `(w(C), β(C))`; para
decidir `C2(e)>0` (relevo) el único bit que importa es `w(C)≥2`, que sin
auto-lazos es idéntico a `β(C)≥1`. Por tanto `β` **no predice** el relevo de
forma independiente: lo **reformula**. Los rangos ciclomáticos que sí podrían
ser independientes —`β_lost` sobre el subgrafo perdido y `β_cond` sobre la
condensación DAG— no separan relevo de terminal (falsos positivos por
"diamantes" DAG). En PyPI, los 6 `both` primarios guardados (`4/6` relevos)
se convierten en `0/6` (y `0/3` `both`) con la definición inducida: sus `β`
previos eran artefactos de `M` global fuera de `L`.

## 2. Testigo isomorfo `mlflow` vs `aiohttp`

| puente | `L` | `M` | `lost` | fibra `C(u)` `(w, E_int, β)` | `C2` | lado | veredicto |
|---|---:|---:|---:|---|---:|---|---|
| `mlflow`: `mlflow.tracing.config → mlflow.entities.span` | 619 | 617 | 2 | `(2, 2, 1)` | 2 | `return_only` | relevo |
| `aiohttp`: `aiohttp.client_middlewares → aiohttp.client_reqrep` | 43 | 42 | 1 | `(1, 0, 0)` | 0 | `return_only` | terminal |

Ambos comparten el DAG marcado no ponderado (fuente `M`, sumidero `C(u)`); la
única diferencia es la fibra: un `2`-ciclo interno (`β=1`, `w=2`) frente a un
singleton (`β=0`, `w=1`). `β` certifica aquí la fibra gruesa ya conocida, no
introduce una coordenada nueva.

## 3. Los 50 puentes `both` de `wheels_29`

| métrica | TP | FP | FN | TN | lectura |
|---|---:|---:|---:|---:|---|
| `β_max>0` vs `relay` | **2** | **0** | **0** | **48** | identidad |
| `β_max_sin_lazos>0` vs `relay` | **2** | **0** | **0** | **48** | identidad |
| `β_lost>0` vs `relay` | 2 | **5** | 0 | 43 | no predice |
| `β_cond>0` vs `relay` | 2 | **19** | 0 | 29 | no predice |

- 2 relevos `both` (sin mismatches frente a sellos): `huggingface_hub`
  `huggingface_hub.utils._runtime → huggingface_hub` (`C2=11`; familia no
  trivial `[(11, 8), (7, 7)]` tras la `M=33`) y `pinecone`
  `pinecone.admin → pinecone.admin.admin` (`C2=2`; familia `[(2, 1)]`).
- Los 48 terminales tienen todas las componentes de `lost` como singletons
  (`w=1`, `β=0`): `β_max` es 0 en los 48.
- `beta_lost` (incluye aristas entre componentes del DAG perdido) es positivo
  en 5 terminales (`β_lost ∈ {1,2,3,5,46}`): son "diamantes" no cíclicos, no
  relevo. `beta_cond` (rango no dirigido de la condensación) es positivo en
  19 terminales. Ambos son ejes potenciales para otra pregunta (p. ej. `φ` o
  redundancia), no para el bit de relevo.
- Multiset total de fibras no triviales en los 50 `both`:
  `{(11,8):1, (7,7):1, (2,1):1}`. No hay auto-lazos que alteren la identidad
  (`β=β_sin_lazos` en todas las componentes de estos 50).

## 4. Los 6 puentes `both` de la primaria PyPI y la corrección global→inducida

| paquete | puente | guardado `lado, M, C2` | global `β_max` | inducido `lado, M, C2, β_max` |
|---|---|---|---|---|
| `coverage` | `coverage.data → coverage.sqldata` | `both, 18, 0` | 0 | `both, 18, 0, 0` |
| `dynaconf` | `dynaconf.vendor.ruamel.yaml.compat → dynaconf.vendor.ruamel.yaml` | `both, 16, 8` | 8 | `both, 8, 0, 0` |
| `joblib` | `joblib._memmapping_reducer → joblib.numpy_pickle` | `both, 3, 2` | 1 | `forward_only, 2, 0, 0` |
| `joblib` | `joblib.backports → joblib._memmapping_reducer` | `both, 3, 2` | 1 | `return_only, 2, 0, 0` |
| `joblib` | `joblib.compressor → joblib.backports` | `both, 3, 3` | 3 | `return_only, 3, 0, 0` |
| `prompt-toolkit` | `prompt_toolkit.styles → prompt_toolkit.styles.style_transformation` | `both, 96, 0` | 0 | `both, 96, 0, 0` |

- Bajo la definición guardada (global), las matrices de `β_max>0` vs `relay`
  son exactamente `4 TP / 0 FP / 0 FN / 2 TN` (identidad); `β_lost>0` da
  `4 TP / 0 FP` en esta muestra y `β_cond>0` da `4 TP / 1 FP`.
- Bajo la definición inducida (`M` sobre `L-e`, §2 de la nota de tasa-both),
  los 6 son **terminales** (`0` relevos): `dynaconf` conserva `lado both`
  pero su `C2=8` era en realidad el `M_L` residual (familia de singletons,
  `β_max=0`); los 3 de `joblib` salen de `both` (`1 forward_only`, `2
  return_only`) y también son terminales; `coverage` y `prompt-toolkit` ya
  eran terminales. Fibras no triviales guardadas en el análisis global:
  `{(2,1):2, (3,3):1, (8,8):1}`; en la inducida: ninguna.
- Extensión de control a los **44 puentes `both` inducidos de los 90 PyPI**:
  `2` relevos (`litestar` con familias `(4,5)` y `(5,6)`), `42` terminales.
  - `β_max_sin_lazos>0`: `2 TP / 0 FP / 0 FN / 42 TN` (identidad).
  - `β_max` con auto-lazos: `2 TP / 2 FP / 0 FN / 40 TN`; los 2 FP son
    `gunicorn` (`L=2`, un singleton de `lost` con auto-lazo: `w=1`, `E_int=1`,
    `β=1`), lo que muestra que el peso de fibra debe separar `w≥2` de
    `β_con_lazos` (o excluir auto-lazos al hablar de SCC no trivial).
  - `β_lost>0`: `2 TP / 11 FP / 31 TN`; `β_cond>0`: `2 TP / 11 FP / 31 TN`.
    Ambos fallan como predictores.

## 5. Veredicto y lectura

- **`H_RELEVO_BETA` como predictor independiente = falsada / identidad.** La
  implicación `w(C)≥2 ⇒ β_sin_lazos(C)≥1` vale para toda SCC (una SCC de
  `n≥2` tiene al menos una arista saliente por vértice, `E≥n`); el recíproco
  vale al excluir auto-lazos en singletons. Por tanto `β` no es una variable
  predictiva nueva para `C2>0`.
- **Los rangos ciclomáticos "horizontales" no predicen relevo:** `β_lost` y
  `β_cond` capturan ciclos no dirigidos del DAG (diamantes) y generan 5 y 19
  falsos positivos en 50 `both`; ampliados a 44 `both` inducidos PyPI, 11 y
  11 FP. Sirven para medir redundancia/estructura del cociente, no relevo.
- **La corrección PyPI también toca a `β`:** los `β=1,1,3,8` de la primaria
  (`joblib`, `dynaconf`) eran artefactos de `M_G` fuera de `L`; con `M_L`
  todos los `both` primarios tienen `β=0` y `0` relevos. El testigo `mlflow`
  vs `aiohttp` sigue siendo válido (está en `wheels_29` y la definición
  global e inducida coinciden ahí), pero no añade un mecanismo nuevo.

## 6. Conexiones, familias de invariantes y proyección

1. **Familia de fibra `(w, β_sin_lazos, auto-lazos)`.** El objeto fiel de una
   componente perdida no es un número sino la terna
   `(w, β_sin_lazos, número de auto-lazos)`; las familias observadas en este
   corte son `[(11,8), (7,7), (2,1)]` (`huggingface_hub`/`pinecone`) y
   `[(4,5), (5,6)]` (`litestar`), con `β_exceso = β - (w-1)` como posible
   parámetro de "densidad interna" (0 para un ciclo dirigido simple; 1+ para
   un ciclo con cuerdas). Queda como invariante descriptivo a cruzar con
   `C2_size`, `φ` o `Δ_obs` solo en muestra nueva; aquí no se afirma.
2. **Dos espacios de ciclos ortogonales.** `β` interno de fibra ("vertical",
   dentro de SCC de `lost`) vs `β_lost`/`β_cond` ("horizontal", en el DAG de
   la condensación). El primero es identidad del bit de relevo; el segundo
   mide redundancia de rutas en el DAG y no predice relevo (muchos FP). Esto
   abre `H_RELEVO_DIAMANTE`: estudiar si `β_cond`/`β_lost` predicen
   observabilidad (`φ`, `Δ_obs`) o si son ruido de proyección; requiere
   preregistro y muestra nueva.
3. **Proyección fiel mínima.** Sumando `H_RELEVO_ORDEN` y este corte, una
   proyección que preserve el relevo debe retener al menos:
   `M(e)` con su dominio (`L-e`), la partición SCC de `L-e` con
   `(w(C), β_sin_lazos(C), auto-lazos)` de cada fibra perdida, y el espectro
   externo de `G\L` (por la dominancia externa de la nota de tasa-both). El
   cociente no ponderado y el colapso de `M` a un punto olvidan todo eso; el
   `β` interno no crea un grado de libertad extra al bit `w≥2`, pero la
   familia `(w,β)` sí enriquece la descripción de la fibra.
4. **Lectura proyectiva (encuadre, no teorema):** la fibra es el "grosor" de
   cada estrato del cociente; `β` mide su contenido cíclico interno, mientras
   que los diamantes del DAG son la "curvatura" del cociente. El relevo vive
   en la existencia de un estrato grueso, no en su curvatura horizontal; esto
   reordena la jerarquía de invariantes de la torre: primero `w` (apagado
   binario), luego `(β_interno, β_horizontal)` como coordenadas de familia, y
   aparte el espectro externo.

## 7. Contenido y reproducir

- `DISENO_H_RELEVO_BETA.md` — diseño, definiciones, pruebas y falsador.
- `medir_beta.py` — sonda autocontenida (sin red) para testigo, 50 `both` de
  `wheels_29`, 6 `both` primarios PyPI (global e inducido), 44 `both`
  inducidos de los 90 y verificación de identidades.
- `resultado_relevo_beta.json` — resultado completo con familias y checks.
- `salida_relevo_beta.txt` — resumen legible.
- `datos/` — copias congeladas de `grafos_29.json`, `relevo_wheels_29.json`,
  `grafos_pypi.json`, `resultado_replica_pypi.json`; `instrumento/fase_py.py`
  v0.4.0 (MIT).
- `ORDEN_OPERATIVO_RELEVO_BETA.md`, manifiestos SHA-256.

```bash
cd /Users/marlene/lanzamiento-corpus/investigacion-relevo-beta
python3.14 -B medir_beta.py
shasum -a 256 -c SHA256SUMS_RELEVO_BETA.txt
shasum -a 256 -c SHA256SUMS.txt
```

## 8. Lo que este corte no afirma

- No afirma que `β` carezca de sentido: es una coordenada válida de la fibra
  (`β(C)≥1` certifica SCC no trivial sin auto-lazos), pero **no predice** el
  relevo más allá de `w≥2`; no se le atribuye poder predictivo independiente.
- No afirma que `β_lost`/`β_cond` sean inútiles para otros ejes; solo no
  predicen relevo en estas 50+6 (y 44) muestras.
- No introduce paquetes nuevos ni prueba `Δ_obs`/`φ`; no reabre
  `H_RELEVO_DIRECCION`, `H_RELEVO_OBS`, F1 ni `H_RELEVO_ORDEN`.
- La corrección de los 6 `both` primarios PyPI se apoya en la definición
  inducida y en la regla de dominancia externa verificadas 587/587 en la nota
  `investigacion-relevo-tasa-both`.
