# H_RELEVO_TASA_BOTH — diseño del corte

**Fecha:** 22-Dic-2026 · **Estado:** diseño operativo fijado antes de sellar el
resultado. **Ámbito:** los 90 paquetes PyPI ya medidos en
`investigacion-relevo-pypi` (587 puentes), sin red y sin paquetes nuevos.
**Licencia:** código GPL-3.0-or-later; nota, JSON, salida y manifiestos
CC BY 4.0; `instrumento/fase_py.py` upstream MIT.

**Nota de transparencia.** Antes de fijar este diseño se realizó un diagnóstico
exploratorio en scratchpad sobre los mismos ficheros congelados; allí se
detectó que la definición global de `M(e)` (mayor SCC de `G-e`) diverge de la
definición inducida sobre `L-e` en 7/587 puentes y que la divergencia coincide
con la dominancia de un SCC externo sobre el núcleo residual. No se descargó
ningún paquete ni se usó muestra nueva. El diseño fija ahora la definición
inducida, los controles y los falsadores; el veredicto se reporta literal.

## 1. Hipótesis

En la frontera `both` (`u ∉ M(e)` y `v ∉ M(e)`), el puente vive íntegramente
en la zona no absorbida por `M(e)`; se propone que por ello la tasa de relevo
`P(C2(e)>0 | both)` es mayor que en los puentes que tocan `M(e)`
(`forward_only ∪ return_only`), controlando si el grafo padre `G` ya tenía un
segundo SCC no trivial fuera de `L` antes de quitar `e` (`prior_other`).

## 2. Definiciones congeladas

- `G`: grafo de módulos con aristas en `import ∪ deferred ∪ type`; `SCC(G)` no
  triviales (`|C| ≥ 2`); `L` = SCC mayor de `G` (desempate
  `(-|C|, min nodo)`).
- `prior_other(pkg)`: existe un SCC no trivial de `G` distinto de `L`.
- Para cada puente `e=(u,v)` sellado:
  - **Definición inducida (canónica para `Cond(L-e)`):**
    `M_L(e)` = SCC no trivial mayor de `L-e` (vacío si no hay ninguno);
    `lost = L - M_L(e)`;
    `Cs = {C : C SCC no trivial de L-e, C ∩ lost ≠ ∅}`;
    `C2_ind(e) = max{|C| : C ∈ Cs}` (0 si `Cs` vacío);
    `relay_ind ⇔ C2_ind > 0`.
  - **Definición global (la usada en `resultado_replica_pypi.json`):**
    `M_G(e)` = SCC no trivial mayor de `G-e`; mismo `C2`, `lost = L - M_G(e)`.
  - `lado` por la ley de dirección: `forward_only ⇔ u ∈ M`,
    `return_only ⇔ v ∈ M`, `both ⇔ u,v ∉ M` (y `u,v ∈ M` imposible).
  - `dominancia_externa(e)`: `M_G(e) ≠ M_L(e)` si y sólo si el mayor SCC no
    trivial fuera de `L` domina a `M_L(e)` bajo `(-|C|, min nodo)`.

## 3. Pruebas y falsadores

- **P1 (todos los 90, inducida):** `P(C2>0 | both)` vs
  `P(C2>0 | forward_only ∪ return_only)` con Fisher exacto y OR.
- **P2 (estratificado por `prior_other`):** misma comparación en
  `prior_other=True` y `prior_other=False`.
- **P3 (dentro del mismo paquete):** test exacto condicional de asociación
  estratificado por paquete, condicionando los márgenes de relevos por paquete
  y contando `r_both` (distribución hipergeométrica por estrato, convolución).
  Se reporta `p` de una cola (`both > toca-M`) y `p` de dos colas por
  ordenación de probabilidad (convención Fisher).
- **Falsador de la hipótesis:** si tras fijar la definición inducida y
  controlar `prior_other`, el exceso de `both` desaparece (OR ≤ 1 o `p ≥ 0.05`
  en el test estratificado; o todo el exceso queda en paquetes `prior_other`
  y en un único paquete sin replicación), el efecto se clasifica como
  **selección del grafo padre**, no como propiedad geométrica de la frontera
  `u,v ∉ M(e)`, y `H_RELEVO_TASA_BOTH` se falsa.
- **Controles estructurales obligatorios:**
  1. recomputar la definición global y verificar que reproduce los 587
     registros sellados;
  2. verificar la ley de dirección y la identidad de fibra bajo la definición
     inducida (`587/587`);
  3. verificar la regla de dominancia externa (`587/587`);
  4. reportar los registros donde global e inducida difieren.

## 4. Qué no afirma

No reabre `H_RELEVO_DIRECCION`, `H_RELEVO_OBS`, F1 ni `H_RELEVO_ORDEN` como
resultados nuevos; corrige la definición usada en las tablas T2/T3 del corte
PyPI. No descarga paquetes ni prueba una muestra aleatoria de PyPI.
