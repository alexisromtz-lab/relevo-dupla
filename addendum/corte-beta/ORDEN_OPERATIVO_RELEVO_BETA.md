# Orden operativo — H_RELEVO_BETA

1. **Entradas congeladas:** `datos/grafos_29.json`,
   `datos/relevo_wheels_29.json`, `datos/grafos_pypi.json`,
   `datos/resultado_replica_pypi.json`; instrumento
   `instrumento/fase_py.py` v0.4.0 (MIT). Sin red.
2. **Ejecutar:** `python3.14 -B medir_beta.py`.
   - Testigo `mlflow` vs `aiohttp` (`C2=2,β=1` vs `C2=0,β=0`).
   - 50 `both` de `wheels_29`: `β_max>0` = identidad perfecta (2 TP/0 FP/0
     FN/48 TN); `β_lost>0` 5 FP; `β_cond>0` 19 FP.
   - 6 `both` primarios PyPI: guardado global 4/6 relevos; inducido 0/6 (0/3
     `both`), `β_max=0` en todos.
   - Control extendido 44 `both` inducidos de los 90: identidad sin auto-lazos
     (2 TP/0 FP/0 FN/42 TN); con auto-lazos 2 FP de `gunicorn`; `β_lost` y
     `β_cond` 11 FP cada uno.
3. **Sellar:** `shasum -a 256 -c SHA256SUMS_RELEVO_BETA.txt` y
   `shasum -a 256 -c SHA256SUMS.txt`.
4. **Veredicto:** `H_RELEVO_BETA` no es predictor independiente; `β` interno
   es identidad con `w≥2` (sin auto-lazos); los rangos ciclomáticos de
   `lost`/DAG fallan; testigo confirma la fibra. Sin nuevas descargas.
5. **No tocar:** árboles sellados previos ni `publicacion/salida-4`
   (`73b7462`) / `publicacion/salida-5` (`05fa87f`, tag `v1.0.0`).
