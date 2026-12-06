import numpy as np
from cobb_rm_lumbar import formulas_de, inclinacion_sagital


def normal_aleatoria(rng, max_grados=35):
    "Normal unitaria inclinada a lo sumo max_grados respecto del eje craneocaudal, con nz > 0."
    while True:
        n = rng.normal(size=3)
        n[2] = abs(n[2]) + 1.5
        n /= np.linalg.norm(n)
        if np.degrees(np.arccos(n[2])) <= max_grados:
            return n


def test_valores_conocidos():
    f = formulas_de(0.0, 0.0, 1.0)
    assert all(abs(v) < 1e-12 for v in f.values())
    n = np.array([np.sin(np.radians(10)), 0.0, np.cos(np.radians(10))])   # cara inclinada 10° solo en el plano coronal
    f = formulas_de(*n)
    for v in f.values():
        assert abs(v - 10) < 1e-9
    assert abs(inclinacion_sagital(np.sin(np.radians(20)), np.cos(np.radians(20))) - 20) < 1e-9


def test_eje_lateral_es_la_recta_entre_los_extremos_laterales():
    """En un platillo elíptico cuyos ejes son u (la dirección del plano más cercana al eje lateral) y v = n × u, los dos
    puntos más laterales son los extremos de u, sea cual sea la relación de semiejes. Vista de frente (sin y), la recta
    entre ellos tiene la inclinación del eje lateral proyectado (con la convención de signo de arctan(nx/nz): la de la
    normal, opuesta a la pendiente dz/dx)."""
    rng = np.random.default_rng(2026)
    x = np.array([1.0, 0.0, 0.0])
    for _ in range(500):
        n = normal_aleatoria(rng)
        u = x - n[0] * n
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        a, b = rng.uniform(15, 30), rng.uniform(10, 25)
        t = np.linspace(0, 2 * np.pi, 20001)
        p = np.outer(a * np.cos(t), u) + np.outer(b * np.sin(t), v)
        izq, der = p[np.argmin(p[:, 0])], p[np.argmax(p[:, 0])]
        theta = -np.degrees(np.arctan((der[2] - izq[2]) / (der[0] - izq[0])))
        assert abs(theta - formulas_de(*n)["eje_lateral"]) < 1e-3


def test_arctan_es_la_traza_coronal():
    rng = np.random.default_rng(7)
    for _ in range(200):
        n = normal_aleatoria(rng)
        # traza del plano n·p = 0 en el corte coronal y = 0: z = -(nx/nz) x
        assert abs(-np.degrees(np.arctan(-n[0] / n[2])) - formulas_de(*n)["arctan"]) < 1e-9


def test_arreglos():
    rng = np.random.default_rng(1)
    N = np.array([normal_aleatoria(rng) for _ in range(50)])
    f = formulas_de(N[:, 0], N[:, 1], N[:, 2])
    assert f["eje_lateral"].shape == (50,)
    assert np.all(np.abs(f["eje_lateral"]) <= np.abs(f["arctan"]) + 1e-9)   # el eje lateral nunca supera a arctan
