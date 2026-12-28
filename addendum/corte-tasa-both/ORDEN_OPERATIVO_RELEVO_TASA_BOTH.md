# Orden operativo — H_RELEVO_TASA_BOTH

1. **Entradas congeladas:** `datos/grafos_pypi.json` (90 paquetes) y
   `datos/resultado_replica_pypi.json` (587 puentes); instrumento
   `instrumento/fase_py.py` v0.4.0 (MIT). Sin red.
2. **Ejecutar:** `python3.14 -B medir_tasa_both.py`.
   - Recomputa la definición global y verifica que reproduce los 587 registros
     sellados (`587/587`).
   - Recomputa la definición inducida `M_L(e)` sobre `L-e`, verifica ley de
     dirección e identidad de fibra (`587/587`).
   - Verifica `M_G ≠ M_L` ⇔ dominancia externa (`587/587`; 7 divergentes).
   - Calcula Fisher y test estratificado exacto por paquete para
     `both` vs `toca-M`, global e inducida.
3. **Sellar:** `shasum -a 256 -c SHA256SUMS_RELEVO_TASA_BOTH.txt` y
   `shasum -a 256 -c SHA256SUMS.txt`.
4. **Veredicto:** `H_RELEVO_TASA_BOTH` falsada por selección del grafo padre y
   definición global; `both` primaria inducida `0/3`; todos 90 `2/44` vs
   `toca-M 17/543` (`OR 1.47`, Fisher `p=0.646`; estratificado `p=0.174`).
5. **No tocar:** árboles sellados de `investigacion-relevo-pypi`,
   `investigacion-relevo-orden`, `publicacion/salida-4` (`73b7462`) ni
   `publicacion/salida-5` (`05fa87f`, tag `v1.0.0`). La salvedad de 7 registros
   del corte PyPI queda documentada aquí.
