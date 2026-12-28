# H_RELEVO_TASA_BOTH — el pico `both` de PyPI es selección del grafo padre y artefacto de definición (resultado)

**Fecha:** 22-Dic-2026 · **Estado:** corte cerrado; `H_RELEVO_TASA_BOTH`
**falsada** (el falsador de selección del grafo padre se dispara). El pico
`both` de la muestra primaria PyPI (`4/6`) desaparece al usar la definición
inducida `M(e)=SCC mayor de L-e`: queda `0/3`. En los 90 paquetes, `both` es
`2/44` (4.55 %) frente a `toca-M` `17/543` (3.13 %) (OR 1.47, Fisher
`p=0.646`), y el test exacto estratificado por paquete no es significativo
(`p_1cola=0.174`; observado `2` vs esperado `0.803`). **Base:**
`investigacion-relevo-pypi/NOTA_REPLICA_PYPI.md` T2–T3. **Ámbito:** los
mismos 90 paquetes PyPI (587 puentes), sin red, sin paquetes nuevos.
**Licencia:** código GPL-3.0-or-later; nota, JSON, salida y manifiestos
CC BY 4.0.

## 1. Resultado en una línea

El pico `both` de PyPI (`4/6 = 66.7 %` en la primaria; `6/47 = 12.8 %` en los
90) no era una propiedad geométrica de la frontera `u,v ∉ M(e)`: era
**selección del grafo padre** (paquetes que ya traían otro SCC no trivial
fuera de `L`) amplificada por usar `M(e)` como el SCC mayor de todo `G-e` en
lugar del SCC mayor de `L-e`. Con la definición inducida de `Cond(L-e)`:

- primaria `n=15`: `both` `0/3` relevos (antes `4/6`);
- todos los 90: `both` `2/44 = 4.55 %` vs `toca-M` `17/543 = 3.13 %`
  (`OR=1.47`, Fisher dos colas `p=0.646`, una cola `p=0.424`);
- estratificado por paquete: observado `2` relays `both` vs esperado `0.803`
  bajo H0, `p_1cola=0.1738`, `p_2colas=0.1738`; los 2 relays viven en un
  único paquete (`litestar`: `2/5` vs `2/78`, Fisher `p=0.0168`) y no se
  replican en los otros 25 paquetes con puentes `both`.

## 2. Corrección de definición (7/587 registros del corte PyPI)

El script sellado `medir_replica_pypi.py` calculaba `big` como el SCC mayor de
`G-e` completo. En paquetes con otro SCC no trivial fuera de `L`, ese SCC
externo puede superar al núcleo residual de `L-e` y sustituir a `M(e)`. Se
verificó una regla exacta (**587/587** puentes):

> `M_G(e) ≠ M_L(e)` ⇔ el mayor SCC no trivial externo a `L` domina a
> `M_L(e)` bajo `(-|C|, min nodo)`.

Los 15/90 paquetes con SCC externo (`prior_other`) son: `coverage`, `dnspython`,
`dynaconf`, `gunicorn`, `invoke`, `joblib`, `jsonschema`, `litestar`,
`mistune`, `omegaconf`, `rq`, `taskiq`, `toolz`, `tortoise-orm`, `typer`.
Dentro de ellos, **7/587** puentes cambian de registro:

| paquete | puente `u → v` | `max_outside` | `M_L` | `M_G` (saved) | `C2_ind` | `C2_saved` | `lado` saved → ind | efecto |
|---|---|---:|---:|---:|---:|---:|---|---|
| `dynaconf` | `dynaconf.vendor.ruamel.yaml.compat → dynaconf.vendor.ruamel.yaml` | 16 | 8 | 16 | 0 | 8 | `both → both` | relay espurio → terminal |
| `gunicorn` | `gunicorn.app.pasterapp → gunicorn.app.wsgiapp` | 2 | 0 | 2 | 0 | 0 | `both → both` | `M` ausente (L=2) |
| `gunicorn` | `gunicorn.app.wsgiapp → gunicorn.app.pasterapp` | 2 | 0 | 2 | 0 | 0 | `both → both` | `M` ausente (L=2) |
| `joblib` | `joblib._memmapping_reducer → joblib.numpy_pickle` | 3 | 2 | 3 | 0 | 2 | `both → forward_only` | relay espurio → terminal |
| `joblib` | `joblib.backports → joblib._memmapping_reducer` | 3 | 2 | 3 | 0 | 2 | `both → return_only` | relay espurio → terminal |
| `joblib` | `joblib.compressor → joblib.backports` | 3 | 3 | 3 | 0 | 3 | `both → return_only` | relay espurio → terminal |
| `toolz` | `toolz → toolz.curried` | 2 | 0 | 2 | 0 | 0 | `both → both` | `M` ausente (L=3, resto singletons) |

- Recomprobar la definición global reproduce los 587 registros sellados
  (`587/587`, 0 mismatches): la corrección no viene de un bug de lectura del
  JSON, sino de una **diferencia real de definición** entre el corte PyPI
  (`M` sobre `G-e`) y `verificar_orden.py`/`Cond(L-e)` (`M` sobre `L-e`).
- Bajo la definición inducida, la **ley de dirección** y la **identidad de
  fibra** siguen cumpliéndose **587/587**; no se rompe ningún teorema. Lo que
  cambia es la clasificación de 7 puentes y, con ella, las tablas T2 de PyPI.
- Impacto en T2:
  - primaria `n=15` (244 puentes): antes `forward_only 4/145`, `return_only
    2/93`, `both 4/6`; inducida `forward_only 4/146` (2.74 %), `return_only
    2/95` (2.11 %), `both 0/3` (0 %). La desigualdad direccional sigue
    cumpliéndose sin significancia (`OR=1.338`, Fisher 1 cola `p=0.556`).
  - todos los 90: inducida `forward_only 14/318` (4.40 %), `return_only
    3/225` (1.33 %), `both 2/44` (4.55 %), `toca-M 17/543` (3.13 %).

## 3. H_RELEVO_TASA_BOTH: tablas y falsador

### 3.1 Definición inducida (canónica `Cond(L-e)`)

| estrato | `both` relays / puentes | tasa | `toca-M` relays / puentes | tasa | OR | Fisher 2 colas |
|---|---:|---:|---:|---:|---:|---:|
| todos 90 | **2 / 44** | **4.55 %** | 17 / 543 | 3.13 % | 1.473 | 0.646 |
| `prior_other=True` (15 pkg, 191 puentes) | **2 / 12** | **16.67 %** | 7 / 179 | 3.91 % | 4.914 | 0.102 |
| `prior_other=False` (396 puentes) | **0 / 32** | **0 %** | 10 / 364 | 2.75 % | 0.0 | 1.000 |
| primaria `n=15` (244 puentes) | **0 / 3** | **0 %** | 6 / 241 | 2.49 % | 0.0 | 1.000 |

- **Falsador de selección disparado:** todo el exceso está en paquetes
  `prior_other=True`; en los 396 puentes de paquetes sin SCC externo hay 0/32
  relevos `both`. Además, dentro de `prior_other=True` el exceso no es
  estable: los 2 únicos relevos `both` son de `litestar`.
- **Test exacto estratificado por paquete** (inducida): 53 paquetes, 5
  estratos informativos; `r_both` observado = `2`, esperado = `0.803` bajo H0;
  `p_1cola=0.1738`, `p_2colas=0.1738`. No significativo.
- `litestar` es el único paquete con relevos `both`: `2/5` vs `toca-M`
  `2/78` (`OR=25.3`, Fisher dos colas `p=0.0168`), con fibras `C2=4` y `C2=5`;
  aparece en 1 de 26 paquetes con puentes `both` y no replica en ninguno de
  los otros 25 (25 con 0 relays `both`).

### 3.2 Definición global guardada (para comparar con el corte previo)

| estrato | `both` relays / puentes | tasa | `toca-M` relays / puentes | tasa | OR | Fisher 2 colas |
|---|---:|---:|---:|---:|---:|---:|
| todos 90 | 6 / 47 | 12.77 % | 17 / 540 | 3.15 % | 4.502 | 0.00677 |
| `prior_other=True` | 6 / 15 | 40.0 % | 7 / 176 | 3.98 % | 16.095 | 1.02e-4 |
| `prior_other=False` | 0 / 32 | 0 % | 10 / 364 | 2.75 % | 0.0 | 1.0 |
| primaria `n=15` | 4 / 6 | 66.7 % | 6 / 238 | 2.52 % | 77.33 | 2.10e-5 |

Con la definición global, el test estratificado daba `p=0.0037` (6 observados
vs 2.375 esperados), pero **4 de los 6 relevos `both` son exactamente los 4
espurios de §2** (`dynaconf` 1, `joblib` 3) y los otros 2 son `litestar`.
Es decir, el efecto “fuerte” del `both` de PyPI era en gran parte el artefacto
`M_G` fuera de `L`; el residuo (2/12 dentro de `prior_other=True`) solo
sobrevive en un paquete.

**Veredicto literal:** `H_RELEVO_TASA_BOTH = falsada` como propiedad
geométrica general de la frontera `both`; el falsador de selección del grafo
padre se dispara.

## 4. Conexiones nuevas, familias de invariantes y proyección

1. **`H_RELEVO_DOMINANCIA_EXTERNA` (ley de frontera de definición, 587/587).**
   El espectro de SCCs del grafo padre no es ambiente: actúa como referencia
   que puede **desplazar el punto al infinito** `M(e)`. Si el mayor SCC externo
   gana al núcleo residual bajo `(-|C|, min nodo)`, la definición global y la
   inducida difieren y aparecen falsos `both`/falsos relevos. Esto sugiere
   clasificar los paquetes por su **familia de espectro SCC**
   `{(|C|, β(C)) : C ∈ SCC(G)}` y estudiar los puentes por estrato de
   dominancia externa (`max_outside / |M_L|`), no como si todos los grafos
   tuvieran un único SCC dominante.
2. **Consecuencia metodológica directa.** Cualquier medición futura de puentes
   en paquetes multi-SCC debe usar `Cond(L-e)` con `M(e)` inducido en `L-e`
   (como `verificar_orden.py`) y controlar `prior_other`; usar el mayor SCC de
   `G-e` mezcla el núcleo con el exterior. El corte previo
   `investigacion-relevo-pypi` queda como corte sellado con esta salvedad de
   7 registros; no se reescribe aquí.
3. **Proyección fiel.** A la lección de `H_RELEVO_ORDEN` (el cociente sin pesos
   olvida `w(C)` y la fibra) se añade una segunda coordenada de kernel: la
   proyección que colapsa `G` a `L` **también olvida el complemento externo**
   (`SCC(G)\{L}`). El objeto fiel del puente debe declarar el dominio
   (`G-e` vs `L-e`) y retener el espectro externo; en la analogía proyectiva,
   `M(e)` solo es un punto al infinito bien definido dentro de `L-e`, y los
   SCCs externos son marcos de referencia que pueden cambiarlo si se mezclan.
4. **Observación exploratoria para `H_RELEVO_TASA_LADO`:** en los 90 paquetes
   (no solo los 244 primarios), bajo la definición inducida aparece
   `forward_only 14/318` vs `return_only 3/225` (`OR=3.45`, Fisher dos colas
   `p=0.047`), concentrado en paquetes no primarios (`10/172` vs `1/130`,
   `p=0.027`). No es una prueba preregistrada del eje de dirección y la
   primaria no cambia (`OR=1.34`, `p=0.556`); se deja como señal a replicar
   fuera de muestra con potencia, no como ley.
5. **Rama abierta derivada:** `H_RELEVO_ESPECTRO_SCC` — predecir la tasa de
   relevo y el signo de `M_G−M_L` a partir del espectro `{(|C|, β(C))}` del
   grafo padre; requiere muestra nueva solo si se quiere validar la
   generalización, ya que aquí la regla de dominancia se verificó como
   identidad de orden en los 587 puentes existentes.

## 5. Contenido y reproducir

- `DISENO_H_RELEVO_TASA_BOTH.md` — diseño, definiciones, pruebas y falsador.
- `medir_tasa_both.py` — sonda autocontenida (sin red) con recomputo global e
  inducido, Fisher, test estratificado exacto y regla de dominancia externa.
- `resultado_relevo_tasa_both.json` — resultado completo (90 paquetes, 587
  puentes, tablas global/inducida, 7 divergentes, estratificación, por
  paquete, checks).
- `salida_relevo_tasa_both.txt` — resumen legible.
- `datos/grafos_pypi.json`, `datos/resultado_replica_pypi.json` — copias
  congeladas de las entradas; `instrumento/fase_py.py` (v0.4.0, MIT).
- `ORDEN_OPERATIVO_RELEVO_TASA_BOTH.md`, manifiestos SHA-256.

```bash
cd /Users/marlene/lanzamiento-corpus/investigacion-relevo-tasa-both
python3.14 -B medir_tasa_both.py
shasum -a 256 -c SHA256SUMS_RELEVO_TASA_BOTH.txt
shasum -a 256 -c SHA256SUMS.txt
```

## 6. Lo que este corte no afirma

- No afirma que `both` nunca pueda tener más relevo en otra muestra; afirma
  que en los 90 paquetes ya medidos, tras la definición inducida y el control
  `prior_other`, **no hay exceso significativo** y el pico previo era
  selección/definición.
- No afirma que `litestar` sea una ley; es un único paquete con `2/5` y queda
  como observación aislada.
- No reabre `H_RELEVO_DIRECCION`, `H_RELEVO_OBS`, F1 ni `H_RELEVO_ORDEN`; no
  modifica los árboles sellados previos, solo documenta la salvedad de 7
  registros del corte PyPI.
- Las regularidades de dominancia externa y dirección no se extrapolan a
  muestras nuevas sin preregistro y potencia.
