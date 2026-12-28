# Correo académico corto (comunidad MSR / ingeniería empírica de software)

**Uso:** cuerpo de 9 líneas para un correo tras publicar el DOI. No sustituye al
artículo; lo anuncia y separa con precisión lo verificado de lo abierto.

---

Asunto: Falsación de dos métricas de relevo en DAG de dependencias Python (5,780 puentes, release reproducible)

Estimado/a colega:

Publicamos un corte empírico reproducible y offline sobre 29 wheels de Python
(5,780 puentes) y 90 paquetes PyPI (587 puentes). El DOI de versión se indicará
al depositar; repositorio previsto: https://github.com/alexisromtz-lab/relevo-dupla
1. Verificado: la dirección del puente queda fijada por el SCC mayor en
   Cond(L−e), 5,780/5,780; 38 relevos con reparto 29/7/2/0.
2. Verificado: identidad de fibra `w ≥ 2 ⇔ β_sin_lazos ≥ 1`
   (2 TP / 0 FP / 0 FN / 48 TN).
3. Verificado: `H_RELEVO_OBS` falsada fuera de muestra
   (ρ = +0.09; IC 95 % [−0.89, +0.95]; p_perm = 0.90; AUC 0.667).
4. Verificado: corregir `M_global → M_inducida` revierte el pico `both` de PyPI
   (`4/6 → 0/3`; `2/44` vs `17/543`, OR 1.47, p = 0.65).
5. Verificado: `β_lost` y `β_cond` no predicen relevo (5 y 19 FP en 50).
6. Verificado: la trampa de definición no altera `wheels_29` (0/5,780).
7. Abierto: dominancia externa como ley general, `β_cond` frente a
   observabilidad y asimetría direccional en PyPI (OR 1.29, p = 0.56, sin potencia).
Código GPL-3.0-or-later; datos CC BY 4.0; reproducción offline con `python3.14 -B`.

Un saludo,
[Nombre] · [afiliación] · [correo]

---

## Notas de uso

- El DOI de versión se añade en el correo externo tras el primer depósito; no se incluye un DOI circular dentro del paquete.
- Las seis primeras líneas numeradas son las únicas defendibles en revisión; la
  séptima se enuncia como pregunta, nunca como hallazgo.
- Las líneas van partidas a ~78 columnas para clientes de correo; la cuenta de
  «9 líneas» es de contenido (intro + 7 puntos + licencia), sin saludo ni firma.
- No añadir la tabla `4/6` sin la corrección `0/3`: es precisamente el error que
  el corte documenta.
