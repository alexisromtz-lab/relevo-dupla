# H_RELEVO_BETA — diseño del corte

**Fecha:** 22-Dic-2026 · **Estado:** diseño operativo fijado antes de sellar el
resultado. **Ámbito:** `wheels_29` (testigo `mlflow`/`aiohttp` y sus 50
puentes `both`) y muestra primaria PyPI `n=15` (6 puentes `both` guardados),
más extensión de control a los 44 puentes `both` inducidos de los 90
paquetes PyPI ya medidos. Sin red ni descargas nuevas.
**Licencia:** código GPL-3.0-or-later; nota, JSON, salida y manifiestos
CC BY 4.0; `instrumento/fase_py.py` upstream MIT.

**Nota de transparencia.** Antes de fijar este diseño se hizo un diagnóstico
exploratorio en scratchpad sobre los mismos datos congelados; allí se vio que
el número ciclomático interno `β(C)=E(C)-|C|+1` de una fibra `C` coincide
algebraicamente con `|C|≥2` en SCCs sin auto-lazos, y que los rangos
ciclomáticos del subgrafo `lost` y de la condensación `D` generan falsos
positivos. No se descargaron paquetes ni se usó muestra nueva. El diseño fija
las definiciones y el falsador; el veredicto se reporta literal.

## 1. Hipótesis

`H_RELEVO_BETA`: refinar el peso de fibra `w(C)=|C|` a
`β(C)=E_interno(C)-|C|+1` (número ciclomático interno de cada SCC de `lost`)
y comprobar si `β` predice `C2(e)>0` más allá de la identidad tautológica
`w(C)≥2`, y si los rangos ciclomáticos "horizontales" (`β_lost` del subgrafo
inducido por `lost`, `β_cond` de la condensación `D`) predicen el relevo.

## 2. Definiciones congeladas

- Para cada puente `e=(u,v)` de `L`:
  - `L-e` = subgrafo inducido por `L` sin la arista `e`.
  - Partición SCC completa `C` de `L-e` (incluye singletons).
  - `M(e)` canónico = SCC no trivial mayor de `L-e` (vacío si no hay);
    `lost = L - M(e)`.
  - Para cada componente `C` que intersecta `lost`:
    - `w(C) = |C|`;
    - `β(C) = E_interno(C) - |C| + 1` con auto-lazos incluidos;
    - `β_sin_lazos(C) = E_interno_sin_autolazos(C) - |C| + 1`.
    - `E_interno(C)` = número de aristas dirigidas únicas `(a,b)` en `L-e`
      con `a,b ∈ C`.
  - `C2(e) = max{w(C) : C en lost, w(C)≥2}`; `relay ⇔ C2(e)>0`.
  - `β_max = max β(C)` (respectivamente `β_max_sin_lazos`) sobre las
    componentes de `lost`.
  - `β_lost`: rango ciclomático no dirigido del subgrafo inducido por `lost`:
    `|E_lost| - |lost| + c_weak(lost)` (incluye aristas entre componentes
    distintas de `lost`, es decir, "diamantes" del DAG).
  - `β_cond`: rango ciclomático no dirigido de la condensación `D` de `L-e`:
    `|E_D| - |V_D| + c_weak(D)`.
  - **Familia de fibra:** multiset `{(w(C), β(C))}` sobre componentes de
    `lost`; se registra también `(w, β_sin_lazos, E_interno)`.
- **Definición global** (la usada en `resultado_replica_pypi.json`): `M(e)` =
  SCC no trivial mayor de `G-e`, para comparar y corregir los 6 `both`
  primarios de PyPI.
- `w(C)≥2 ⇔ β_sin_lazos(C)≥1` es la identidad algebraica que se verifica;
  `β` con auto-lazos puede dar `β=1` en un singleton con lazo (`w=1`).

## 3. Pruebas y falsadores

- **Testigo:** `mlflow` `mlflow.tracing.config → mlflow.entities.span`
  (relevo, `C2=2`) vs `aiohttp`
  `aiohttp.client_middlewares → aiohttp.client_reqrep` (terminal, `C2=0`):
  mismo DAG marcado no ponderado, distinta fibra; se reportan `w`, `β` y
  `β_sin_lazos` de la fibra perdida.
- **W1:** los 50 puentes `both` de `wheels_29` (sellados): matriz de confusión
  de `β_max>0` (y `β_sin_lazos>0`) vs `relay`, de `β_lost>0` vs `relay` y de
  `β_cond>0` vs `relay`; multiset de familias no triviales.
- **W2:** los 6 puentes `both` de la primaria PyPI guardados (definición
  global) y su corrección inducida: ¿`β` predice el relevo guardado y qué
  queda tras la definición inducida?
- **W3 (control extendido):** los 44 puentes `both` inducidos de los 90
  paquetes PyPI: matriz de confusión y efecto de auto-lazos.
- **Falsador de `H_RELEVO_BETA` como predictor independiente:** si
  `β_max>0` tiene 0 FP y 0 FN frente a `relay` porque
  `w(C)≥2 ⇔ β_sin_lazos(C)≥1` (identidad sobre la partición SCC), y los
  rangos ciclomáticos de `lost`/`D` tienen falsos positivos, entonces `β` **no
  añade información predictiva** sobre el bit de relevo; solo refina el peso
  de fibra. La hipótesis cuantitativa "β predice C2>0" se falsa como
  independiente y se reetiqueta como identidad estructural, no como ley nueva.

## 4. Qué no afirma

No descarga paquetes ni cruza con `φ`/`Δ_obs` (fuera de este corte); no
declara que `β_lost`/`β_cond` sean inútiles para otros ejes (pueden ser
invariantes de observabilidad), solo que no predicen relevo en estas muestras.
