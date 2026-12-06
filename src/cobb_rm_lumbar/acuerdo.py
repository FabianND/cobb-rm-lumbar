"""Medidas de acuerdo entre dos mediciones del mismo estudio (T1 y T2), como en los cuadernos 10 a 12."""
import numpy as np
from scipy import stats


def icc_a1(Y) -> float:
    "ICC(A,1): acuerdo absoluto, dos vías, medida única (McGraw y Wong, 1996). Y tiene una fila por sujeto."
    Y = np.asarray(Y, float)
    n, k = Y.shape
    mu = Y.mean()
    ssr, ssc = k * ((Y.mean(1) - mu) ** 2).sum(), n * ((Y.mean(0) - mu) ** 2).sum()
    sse = ((Y - mu) ** 2).sum() - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))


def limites_de_acuerdo(t1, t2) -> dict:
    "Bland y Altman sobre d = t2 − t1: sesgo, DE, límites, ancho (3,92·DE), coeficiente de repetibilidad y forma."
    d = np.asarray(t2, float) - np.asarray(t1, float)
    de = d.std(ddof=1)
    return {"n": len(d), "sesgo": d.mean(), "de": de, "lim_inf": d.mean() - 1.96 * de, "lim_sup": d.mean() + 1.96 * de,
            "ancho_limites": 3.92 * de, "cr": 1.96 * np.sqrt((d ** 2).mean()),
            "p2_5": np.percentile(d, 2.5), "p97_5": np.percentile(d, 97.5),
            "de_robusta": 1.4826 * stats.median_abs_deviation(d), "curtosis_exceso": stats.kurtosis(d)}


def ic_bootstrap(f, n: int, rng=None, reps: int = 2000, semilla: int = 2026):
    "IC 95 % por remuestreo de n unidades (estudios); f recibe los índices remuestreados y devuelve un número."
    rng = rng or np.random.default_rng(semilla)
    v = np.array([f(rng.integers(0, n, n)) for _ in range(reps)], float)
    return np.nanpercentile(v, [2.5, 97.5])
