import numpy as np
from cobb_rm_lumbar import icc_a1, limites_de_acuerdo, ic_bootstrap


def test_icc_shrout_fleiss():
    "Ejemplo clásico de Shrout y Fleiss (1979): ICC(A,1) = 0,29."
    Y = np.array([[9, 2, 5, 8], [6, 1, 3, 2], [8, 4, 6, 8], [7, 1, 2, 6], [10, 5, 6, 9], [6, 2, 4, 7]])
    assert abs(icc_a1(Y) - 0.2898) < 1e-3


def test_icc_acuerdo_perfecto_y_sesgo():
    x = np.arange(20.0)
    assert abs(icc_a1(np.column_stack([x, x])) - 1) < 1e-12
    assert icc_a1(np.column_stack([x, x + 5])) < 1           # un sesgo constante baja el ICC de acuerdo absoluto


def test_limites():
    rng = np.random.default_rng(0)
    t1 = rng.normal(5, 3, 5000)
    t2 = t1 + 0.3 + rng.normal(0, 1, 5000)
    r = limites_de_acuerdo(t1, t2)
    assert abs(r["sesgo"] - 0.3) < 0.05 and abs(r["de"] - 1) < 0.05
    assert abs(r["ancho_limites"] - (r["lim_sup"] - r["lim_inf"])) < 1e-9


def test_bootstrap_cubre_la_media():
    x = np.random.default_rng(3).normal(10, 2, 400)
    lo, hi = ic_bootstrap(lambda i: x[i].mean(), len(x), reps=500)
    assert lo < x.mean() < hi
