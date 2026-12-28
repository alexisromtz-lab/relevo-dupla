# Orden operativo · H_RELEVO_DIRECCION

**Fecha:** 22-Dic-2026 · **Estado:** corte cerrado (ley verificada 5,780/5,780).
**Base científica:** `NOTA_RELEVO_DIRECCION.md`;
`DISENO_H_RELEVO_DIRECCION.md` (preregistro y teorema).

## 1. Piezas

| pieza | ubicación | estado |
|---|---|---|
| preregistro + teorema | `DISENO_H_RELEVO_DIRECCION.md` | completo |
| verificador exacto | `verificar_direccion.py` | autocontenido sobre `datos/` |
| resultado | `resultado_relevo_direccion.json` · `salida_relevo_direccion.txt` | 11/11 checks verde |
| nota | `NOTA_RELEVO_DIRECCION.md` | completa |
| entradas congeladas | `datos/grafos_29.json`, `datos/relevo_wheels_29.json` | hashes sellados |
| instrumento | `instrumento/` | `fase_py.py` v0.4.0 + módulos |
| manifiestos | `SHA256SUMS_RELEVO_DIRECCION.txt`, `SHA256SUMS.txt` | generar al cierre |

## 2. Decisiones que se pueden sostener

- La dirección de un puente queda determinada por la membresía de `u`/`v` en
  `M(e)`: `u∈M ⇒ forward_only`, `v∈M ⇒ return_only`, ninguno ⇒ `both`.
- 5,780/5,780 puentes; 38/38 relevos; 0 mismatches; `neither` y `u,v∈M`
  imposibles.
- Los 5 paquetes contraejemplo (`anthropic`, `dagster`, `huggingface_hub`,
  `mlflow`, `pinecone`) quedan explicados por tener al menos un relevo con
  `v∈M` o ninguno en `M`; no son anomalías.
- No se modifica F1 ni ningún árbol sellado.

## 3. Comandos exactos

```bash
cd /Users/marlene/lanzamiento-corpus/investigacion-relevo-direccion
python3.14 -B verificar_direccion.py
shasum -a 256 -c SHA256SUMS_RELEVO_DIRECCION.txt
shasum -a 256 -c SHA256SUMS.txt
```

## 4. Trabajo abierto

- `H_RELEVO_OBS` fuera de muestra con `cohorte:*` (6 `deferred` nuevos; ver
  `NOTA_RELEVO_DIRECCION.md` §8). No usar `peel:*`/`topk:*`/`wandb_*` como
  muestra independiente.
- No se reabre F1.
