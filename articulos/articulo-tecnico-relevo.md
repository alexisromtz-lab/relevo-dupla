# Por qué un DAG de dependencias sin pesos oculta relevos de acoplamiento

## Y cómo dos trampas de medición revierten resultados que parecían sólidos

*Caso real sobre 29 wheels de Python (5,780 puentes internos) y 90 paquetes
PyPI (587 puentes). Todos los números de este artículo son reproducibles sin
red a partir del release `relevo-dupla v1.1.0`.*

---

### El problema que nadie mira

Todo análisis de impacto —blast radius— de un paquete Python empieza igual:
se extraen los imports, se construye un grafo dirigido y se pregunta «si este
módulo cambia, ¿qué se rompe?». La respuesta habitual —cuántos módulos
dependen transitivamente de él— responde a la pregunta equivocada. La pregunta
útil de ingeniería es **qué aristas son estructurales y cuáles son puentes**:
si quito esta arista, ¿el flujo sigue existiendo por otra ruta, o el
acoplamiento cambia de forma? En un paquete grande casi todas las aristas son redundantes y muy pocas son
puentes. Confundir ambas cosas es la causa número uno de que un refactor
«seguro» rompa producción.

Nuestro corpus: 29 wheels reales del ecosistema Python en un snapshot
congelado —`mlflow`, `aiohttp`, `gunicorn`, `litestar`, `sqlalchemy`, `openai`,
`anthropic`, `dagster`, `wandb` y compañía— con `import`, `deferred` y `type`
fusionadas por paquete. Total:
**5,780 puentes**, es decir, aristas cuya retirada altera la partición en
componentes fuertemente conexas (SCC) del paquete.

### La tentación de tratar el grafo como ambiente

El primer resultado fue limpio hasta lo sospechoso: en 5,780 de 5,780 puentes,
la dirección del puente queda **fijada** por la posición del SCC mayor `M(e)`
en la condensación del grafo sin esa arista. Si el origen `u` está en `M`,
el puente es `forward_only`; si el destino `v` está en `M`, `return_only`; si
ninguno está, `both`; y `u` y `v` no pueden estar los dos. Cero excepciones.
Un teorema de orden exacto, no una correlación.

Ese resultado invita a una conclusión errónea: «`M(e)` es una propiedad del
paquete». No lo es. **`M(e)` depende del dominio sobre el que se calcula**, y
ese detalle es el que costó dos hipótesis.

### Trampa 1: `M_global` frente a `M_inducida`

Cuando el grafo padre tiene más de un SCC no trivial, hay dos definiciones
razonables de «el SCC mayor»:

- `M_G(e)`: el SCC mayor de `G − e`, el grafo **completo**.
- `M_L(e)`: el SCC mayor de `L − e`, donde `L` es el SCC mayor de `G`. Es
  decir, el núcleo residual **inducido**.

No son lo mismo. Si un SCC externo a `L` es más grande que el núcleo residual
de `L − e`, la definición global **sustituye** a `M(e)` por un componente que
nunca estuvo en el flujo que se está analizando. El puente deja de medirse
contra su propio grafo.

En los 90 paquetes PyPI, 15 tienen un SCC externo y la discrepancia afecta a
**7 de 587 puentes**. Siete de quinientos ochenta y siete: un 1.2 %. Y sin
embargo bastó para fabricar un resultado con `p = 0.0068`. El estrato `both`
—puentes que no tocan el núcleo, los candidatos naturales a «relevo»— pasaba
de `4/6` (66.7 %, un pico espectacular) a **`0/3`** (0 %). Cuatro de los seis
casos eran espurios: tres de `joblib` y uno de `dynaconf`, con el `M` global
apuntando a un SCC del vendor o del propio paquete ajeno al núcleo.

**La lección operativa:** en cualquier medición de puentes sobre paquetes
multi-SCC, `M(e)` debe declarar su dominio. Un `M` global mezcla el núcleo con
el exterior y produce relevos fantasma. Es el equivalente a medir la
resistencia de una viga incluyendo el andamio.

La trampa, además, es **local y comprobable**. La regla exacta,
verificada 587/587: `M_G(e) ≠ M_L(e)` si y solo si el mayor SCC externo domina
al núcleo residual bajo `(−|C|, min nodo)`.

Por eso el primer acto de este cierre fue preguntar si la trampa toca la
muestra grande. Sobre los 5,780 puentes de `wheels_29`: **14 de 29 paquetes
tienen SCC externa no trivial, y aun así `M_G = M_L` en 5,780 de 5,780**.
Cero divergencias, cero cambios de lado, cero cambios de relevo. El margen
`|M_L| − |max_outside|` va de 1 (`databricks-sdk`) a 1,372 (`openai`); solo
`fastapi` llega a empate a cinco nodos y lo resuelve el desempate por nodo
mínimo. La ley de dirección y los 38 relevos (29 `forward_only`, 7
`return_only`, 2 `both`) se sostienen íntegros: el paquete publicado no
necesita reescritura, solo un adendo que lo diga con números.

### Trampa 2: auto-lazos y la diferencia entre «peso» y «rango ciclomático»

La segunda trampa es más sutil y más instructiva. Tras caracterizar el relevo
como «el componente perdido tiene tamaño ≥ 2», la pregunta natural es si el
**número ciclomático** `β` —rangos del grafo— predice el relevo mejor que ese
bit. La respuesta es no, y el motivo es un teorema de una línea: una SCC de
`n ≥ 2` nodos tiene al menos una arista saliente por vértice, luego `E ≥ n` y
`β = E − n + 1 ≥ 1`. Es decir, `w ≥ 2` **implica** `β_sin_lazos ≥ 1` siempre.
No hay información nueva: hay una reformulación.

Nuestro testigo isomorfo lo deja transparente. Dos puentes con el mismo DAG
marcado no ponderado:

- `mlflow.tracing.config → mlflow.entities.span`: `L = 619`, fibra
  `(w, E_int, β) = (2, 2, 1)`, relevo.
- `aiohttp.client_middlewares → aiohttp.client_reqrep`: `L = 43`, fibra
  `(1, 0, 0)`, terminal.

Idéntica estructura de rutas; la única diferencia es que el primero pierde un
2-ciclo y el segundo un singleton. `β` certifica el grosor de la fibra, no
añade un grado de libertad. En los 50 puentes `both` de `wheels_29`:
`β_max > 0` da **2 TP / 0 FP / 0 FN / 48 TN** — identidad perfecta. Pero
`β_lost` (ciclos del subgrafo perdido) da **5 falsos positivos** y `β_cond`
(rango de la condensación) da **19 falsos positivos en 50**. Son «diamantes»
del DAG: redundancia de rutas, no relevo. La métrica que parecía más
sofisticada era la que más mentía.

El detalle que casi se escapa: `gunicorn`. En los 44 `both` inducidos de PyPI,
`β_max` **con** auto-lazos produce 2 falsos positivos sobre un paquete de
`L = 2` cuyo componente perdido es un singleton con auto-lazo (`w = 1`,
`E_int = 1`, `β = 1`). Al excluir auto-lazos, la identidad vuelve a
`2/0/0/42`. Un solo paquete diminuto basta para romper una definición
descuidada: en grafos de dependencias, **el peso de fibra y el rango
ciclomático no son intercambiables**.

### Lo que sí se sostiene

Después de dos falsaciones, el inventario honesto es corto y firme:

1. **Ley de dirección**, 5,780/5,780, con reparto 29/7/2/0 y premisas
   verificadas en los 38 relevos. Los cinco paquetes contraejemplo
   (`anthropic`, `dagster`, `huggingface_hub`, `mlflow`, `pinecone`) quedan
   explicados por membresía en `M(e)`.
2. **Identidad de fibra** `w ≥ 2 ⇔ β_sin_lazos ≥ 1`.
3. **Falsación fuera de muestra** de la hipótesis «más relevo ⇒ más
   observabilidad»: `ρ = +0.0926` con IC 95 % `[−0.8944, +0.9487]`,
   `p_perm = 0.90`, AUC 0.667. La correlación de +0.785 que se veía en la
   muestra pequeña era artefacto de seis ceros.
4. **Falsación del pico `both`** en PyPI: `2/44` frente a `17/543`, OR 1.473,
   Fisher `p = 0.646`, estratificado `p = 0.174`. Con un único residuo:
   `litestar`, `2/5` frente a `2/78`, que no replica en los otros 25 paquetes
   con puentes `both`.

Y lo que queda abierto, dicho sin adornos: la ley de dominancia externa más
allá de la identidad de orden, una posible relación entre `β_cond` y
observabilidad, y la asimetría de dirección en PyPI (OR 1.29, `p = 0.56`, sin
potencia para decidir nada).

### Qué significa esto para un equipo de plataforma

Tres consecuencias prácticas, todas baratas:

- **Declara el dominio de tus métricas de grafo.** Si tu herramienta calcula
  centralidad, SCC o blast radius sobre el grafo completo cuando analizas un
  subsistema, estás midiendo el andamio. Un 1.2 % de aristas mal clasificadas
  puede ser la diferencia entre un `p = 0.007` y un `p = 0.65`.
- **Desconfía de la métrica que «mejora» el resultado.** Los rangos
  ciclomáticos daban más falsos positivos que un bit trivial; antes de adoptar
  una métrica, verifica si es *idéntica* a la que ya tenías.
- **Falsar es más barato que escalar.** Cada una de estas correcciones costó
  minutos de cómputo local, sin red y sin descargar un solo paquete. Lo caro
  fue aceptar que el resultado bonito era un artefacto.

Un dictamen de dependencias que no pueda responder «¿este resultado cambia si
cambio la definición de núcleo?» no es un dictamen: es una captura de
pantalla con `p < 0.05`. La diferencia entre las dos cosas es exactamente el
trabajo que documentamos aquí, y es la parte que se puede auditar.

---

*Repositorio reproducible (release `v1.1.0`, offline, sin red):
nota de dirección, bundles sellados de ambas falsaciones, chequeo
`M_global` vs `M_inducida` con 7/7 comprobaciones y manifiestos SHA-256.
Código GPL-3.0-or-later; notas, datos y salidas CC BY 4.0. DOI de Zenodo en
trámite.*
