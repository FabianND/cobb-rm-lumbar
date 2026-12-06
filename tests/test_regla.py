import numpy as np
import pandas as pd
import pytest
from cobb_rm_lumbar import (tabla_de_caras, regla_articulo, regla_articulo_vectorizada, angulo_de_serie,
                            angulo_restringido, pares_casi_maximos)
from conftest import ruta_salidas


def caras_de(sup, inf, discos=None):
    discos = discos or list(range(201, 201 + len(sup)))
    filas = []
    for d, s, i in zip(discos, sup, inf):
        filas += [{"disco": d, "cara": "superior", "angulo_coronal_script": s, "inclinacion_sagital": 0.0},
                  {"disco": d, "cara": "inferior", "angulo_coronal_script": i, "inclinacion_sagital": 0.0}]
    return pd.DataFrame(filas)


def test_caso_a_mano():
    # superior del disco caudal (202: 1°) contra inferior del craneal (203: -4°): |−4 − 1| = 5°
    caras = caras_de(sup=[0.0, 1.0, 5.0], inf=[0.0, 2.0, -4.0])
    assert regla_articulo(tabla_de_caras(caras)) == (5.0, 202, 203)
    a, ia, ib, s = regla_articulo_vectorizada([0.0, 1.0, 5.0], [0.0, 2.0, -4.0])
    assert (a[0], ia[0], ib[0], s[0]) == (5.0, 1, 2, -5.0)
    r = angulo_de_serie(caras, "angulo_coronal_script")
    assert r["con_signo"] == -5.0 and (r["disco_caudal"], r["disco_craneal"]) == (202, 203)


def test_bucle_y_vectorizada_coinciden():
    rng = np.random.default_rng(2026)
    for _ in range(300):
        n = int(rng.integers(2, 10))
        sup, inf = rng.normal(0, 6, n), rng.normal(0, 6, n)
        ang, a, b = regla_articulo(tabla_de_caras(caras_de(sup, inf)))
        v, ia, ib, _ = regla_articulo_vectorizada(sup, inf)
        assert abs(ang - v[0]) < 1e-12 and (a - 201, b - 201) == (ia[0], ib[0])


def test_restringido_y_casi_maximos():
    caras = caras_de(sup=[0.0, 1.0, 5.0, 2.0], inf=[0.0, 2.0, -4.0, 9.0])
    assert angulo_restringido(caras, "angulo_coronal_script", [201, 202])[0] == 2.0
    assert np.isnan(angulo_restringido(caras, "angulo_coronal_script", [201])[0])
    tabla = tabla_de_caras(caras)
    assert pares_casi_maximos(tabla, 0.0) == [regla_articulo(tabla)[1:]]
    assert len(pares_casi_maximos(tabla, 100.0)) == 6


@pytest.mark.parametrize("columna, referencia", [("angulo_coronal_script", "cobb_articulo"),
                                                 ("arcsen_nx", "cobb_articulo_arcsen")])
def test_reproduce_el_cuaderno_07_en_spider(columna, referencia):
    "La regla del artículo sobre los planos manuales de SPIDER (cuaderno 03) reproduce la tabla del cuaderno 07."
    planos = pd.read_csv(ruta_salidas("resultados_semana2", "03_disco_caudal_y_variantes", "planos_por_disco.csv"))
    ref = pd.read_csv(ruta_salidas("resultados_semana4", "07_regla_del_articulo_y_preguntas_pendientes",
                                   "reglas_por_mascara.csv")).set_index("serie")
    planos = planos[planos["serie"].isin(ref.index)]
    nuevos = {s: regla_articulo(tabla_de_caras(c, columna))[0] for s, c in planos.groupby("serie")}
    dif = np.abs(pd.Series(nuevos) - ref.loc[list(nuevos), referencia])
    assert len(nuevos) == len(ref) and dif.max() < 1e-6
