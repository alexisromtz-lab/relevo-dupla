# relevo-dupla v1.0.0 — Salida 5

## Cerrado

- **`H_RELEVO_DIRECCION` (teorema de orden exacto):** 5,780/5,780 puentes
  con `forward_only ⇔ u∈M(e)`, `return_only ⇔ v∈M(e)`,
  `both ⇔ u,v∉M(e)`, `u,v∈M` imposible; 0 mismatches; 38/38 relevos y
  reparto exacto 29/7/2/0; premisas del teorema 38/38; 5 paquetes
  contraejemplo exactos (`anthropic`, `dagster`, `huggingface_hub`, `mlflow`,
  `pinecone`).
- **`H_RELEVO_OBS` (falsada fuera de muestra):** `n=6` estados `cohorte:*`
  `deferred`; `ρ(relay_rate, Δ_obs) = +0.0926`, IC bootstrap 95 %
  `[−0.8944, +0.9487]` cubre 0, `p_perm = 0.90` (720), AUC `0.667 < 0.75`;
  falsador dispara. La correlación `+0.785` de `wheels_29` queda como
  artefacto de `n=10` con 6 ceros.

## No cambia / no afirma

- No reabre F1 (`deferred n=10`, `ρ = −0.2671`, falsador no dispara) ni toca
  `publicacion/salida-4` (`73b7462`, tag `v1.0.0`).
- `n=6` no probaría ausencia de asociación en todo dominio; sólo que no
  sobrevive al falsador preregistrado en la única muestra independiente sin
  red.
- No se afirma independencia de ejes.

## Trabajo abierto (separado)

- `H_RELEVO_ORDEN`: caracterizar `C2(e)>0` en `Cond(L - e)` sobre los mismos
  5,780 puentes (perfil de intervalo y proyección del núcleo `M(e)`).
- Ampliación PyPI `n ≥ 15` `deferred` sólo después de `H_RELEVO_ORDEN`.

## Verificación

- Re-ejecución fresca en esta sesión, en copia aislada: dirección 148.9 s y
  obs 6.4 s, RC 0; salidas sustantivas idénticas a los sellos (sólo difiere
  el reloj `tiempo_s`).
- `verificar_publicacion.py`: VERDE sin red.
- Licencia dual: código GPL-3.0-or-later (`LICENSE`); `fase_py.py` upstream
  MIT (`LICENSE-MIT-fase_py.txt`); notas, JSON, salidas, datos y manifiestos
  CC BY 4.0 (`LICENSE-CC-BY-4.0.txt`).
