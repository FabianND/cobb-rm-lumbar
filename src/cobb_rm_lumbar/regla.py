"""Regla del artículo (van der Graaf et al., 2024) sobre los discos en numeración de SPIDER (201, 202, ... de caudal a
craneal): el ángulo es el mayor |inclinación de la cara inferior del disco craneal − inclinación de la cara superior del
disco caudal| entre todos los pares de discos. Las funciones son las del cuaderno 07 (bucle) y del cuaderno 12
(vectorizada), sin cambios de lógica.
"""
import numpy as np
import pandas as pd

# Discos de TotalSpineSeg que forman el ángulo lumbar del cuaderno 11: T12-L1 (91), L1-L2 a L4-L5 (92-95), L5-L6 (96)
# y el último lumbar con el sacro (100)
DISCOS_LUMBARES_TSS = (91, 92, 93, 94, 95, 96, 100)


def tabla_de_caras(caras: pd.DataFrame, columna: str = "angulo_coronal_script") -> pd.DataFrame:
    "Una fila por disco con la inclinación de su cara inferior y de su cara superior (columnas 'inferior', 'superior')."
    return caras.pivot(index="disco", columns="cara", values=columna)


def maximo_entre_discos(tabla, cara_primero, cara_segundo, orden="caudal_a_craneal", excluir=()):
    """Recorre los discos en el orden indicado y, para cada par (primero, segundo) con el primero antes que el segundo,
    compara la cara `cara_primero` del primero con la cara `cara_segundo` del segundo. Devuelve (máximo, primero,
    segundo). En empate se queda el primer par encontrado, como el script."""
    discos = sorted(tabla.index, reverse=(orden == "craneal_a_caudal"))
    mejor = (np.nan, np.nan, np.nan)
    for i, a in enumerate(discos):
        for b in discos[i + 1:]:
            if (a, cara_primero) in excluir or (b, cara_segundo) in excluir:
                continue
            v = abs(tabla.loc[a, cara_primero] - tabla.loc[b, cara_segundo])
            if np.isnan(mejor[0]) or v > mejor[0]:
                mejor = (float(v), int(a), int(b))
    return mejor


def regla_articulo(tabla, **kw):
    "Cara superior del disco de abajo contra cara inferior del de arriba. Devuelve (ángulo, disco caudal, disco craneal)."
    return maximo_entre_discos(tabla, "superior", "inferior", "caudal_a_craneal", **kw)


def regla_articulo_vectorizada(sup, inf):
    """La misma regla sobre arreglos ordenados de caudal a craneal; `sup` e `inf` pueden tener una dimensión inicial de
    repeticiones. Devuelve (ángulo, índice caudal, índice craneal, valor con signo = inf[craneal] − sup[caudal])."""
    sup, inf = np.atleast_2d(np.asarray(sup, float)), np.atleast_2d(np.asarray(inf, float))
    n = sup.shape[1]
    ia, ib = np.triu_indices(n, 1)
    d = inf[:, ib] - sup[:, ia]
    k = np.nanargmax(np.abs(d), axis=1)
    f = np.arange(len(d))
    return np.abs(d[f, k]), ia[k], ib[k], d[f, k]


def angulo_de_serie(caras: pd.DataFrame, columna: str) -> dict:
    """Ángulo de una serie con la inclinación `columna` (cuaderno 10): ángulo, valor con signo (cara craneal − cara
    caudal del par), discos del par y la mayor inclinación sagital absoluta de las dos caras del par."""
    tabla = tabla_de_caras(caras, columna)
    angulo, a, b = regla_articulo(tabla)
    if np.isnan(angulo):
        return {"angulo": np.nan, "con_signo": np.nan, "disco_caudal": np.nan, "disco_craneal": np.nan,
                "incl_sag_par": np.nan}
    sag = caras.set_index(["disco", "cara"])["inclinacion_sagital"]
    return {"angulo": angulo, "con_signo": float(tabla.loc[b, "inferior"] - tabla.loc[a, "superior"]),
            "disco_caudal": a, "disco_craneal": b,
            "incl_sag_par": float(max(abs(sag[(a, "superior")]), abs(sag[(b, "inferior")])))}


def angulo_restringido(caras: pd.DataFrame, columna: str, discos_permitidos) -> tuple:
    """Regla del artículo solo con los discos de `discos_permitidos` (p. ej. el ángulo lumbar del cuaderno 11, con la
    columna `disco_tss` y DISCOS_LUMBARES_TSS). Necesita al menos dos discos."""
    c = caras[caras["disco"].isin(discos_permitidos)]
    if c["disco"].nunique() < 2:
        return np.nan, np.nan, np.nan
    return regla_articulo(tabla_de_caras(c, columna))


def pares_casi_maximos(tabla: pd.DataFrame, tolerancia: float) -> list:
    """Pares (caudal, craneal) cuyo ángulo queda a menos de `tolerancia` grados del máximo (cuaderno 12). El primer par
    de la lista es el máximo."""
    discos = sorted(tabla.index)
    valores = [(abs(tabla.loc[b, "inferior"] - tabla.loc[a, "superior"]), int(a), int(b))
               for i, a in enumerate(discos) for b in discos[i + 1:]]
    valores = [v for v in valores if not np.isnan(v[0])]
    if not valores:
        return []
    maximo = max(v[0] for v in valores)
    return [(a, b) for v, a, b in sorted(valores, key=lambda t: -t[0]) if v >= maximo - tolerancia]
