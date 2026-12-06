"""Prueba lenta: necesita red (descarga el script del commit fijado), Tiger, scikit-image y SimpleITK.
Se ejecuta con `pytest -m lento`; la integración continua la omite."""
import numpy as np
import pandas as pd
import pytest

pytestmark = pytest.mark.lento


def columna_sintetica(direccion, amplitud_mm):
    """Máscara sintética en la numeración de SPIDER a lo largo de x(z) = −A·sen(π(z + 100)/200). Con A > 0 el vértice
    queda hacia −x, la derecha del paciente en LPS (cuaderno 10, celda 13, sin cambios)."""
    sitk = pytest.importorskip("SimpleITK")
    esp, tam = np.array([0.7, 0.7, 4.0]), np.array([200, 330, 31])
    D = np.array(direccion, dtype=float).reshape(3, 3)
    centro = (tam - 1) / 2 * esp
    I, J, K = np.meshgrid(*(np.arange(n) for n in tam), indexing="ij")
    P = (np.stack([I, J, K], -1).reshape(-1, 3) * esp - centro) @ D.T
    curva = lambda z: -amplitud_mm * np.sin(np.pi * (z + 100) / 200)
    pendiente = lambda z: -amplitud_mm * np.pi / 200 * np.cos(np.pi * (z + 100) / 200)
    etiqueta = np.zeros(len(P), np.uint16)
    for k in range(11):
        zc = -85 + 16 * k
        phi = np.arctan(pendiente(zc))
        n, u = np.array([np.sin(phi), 0, np.cos(phi)]), np.array([np.cos(phi), 0, -np.sin(phi)])
        q = P - np.array([curva(zc), 0.0, zc])
        mitad = 12.0 if k % 2 == 0 else 4.0
        dentro = (np.abs(q @ n) <= mitad) & (((q @ u) / 22) ** 2 + (q[:, 1] / 16) ** 2 <= 1)
        etiqueta[dentro] = k // 2 + 1 if k % 2 == 0 else 201 + k // 2
    canal = ((P[:, 0] - curva(P[:, 2])) ** 2 / 36 + (P[:, 1] - 30) ** 2 / 25 <= 1) & (np.abs(P[:, 2] + 5) < 100)
    etiqueta[canal & (etiqueta == 0)] = 100
    img = sitk.GetImageFromArray(np.transpose(etiqueta.reshape(tam), (2, 1, 0)))
    img.SetSpacing(tuple(esp)); img.SetDirection(tuple(D.ravel())); img.SetOrigin(tuple(-(centro @ D.T)))
    return img


@pytest.mark.parametrize("direccion", [[0, 0, 1, 1, 0, 0, 0, -1, 0], [0, 0, -1, 1, 0, 0, 0, -1, 0]])
def test_signo_con_columnas_de_lado_conocido(tmp_path, direccion):
    sitk = pytest.importorskip("SimpleITK")
    pytest.importorskip("tiger")
    from cobb_rm_lumbar import angulo_de_serie
    from cobb_rm_lumbar.planos import codigo_del_script, planos_de_mascara
    codigo = codigo_del_script(version="caja")
    for amplitud, signo in ((20.0, 1), (-20.0, -1)):              # convexidad derecha → positivo
        ruta = tmp_path / f"sintetica_{amplitud:+.0f}.mha"
        sitk.WriteImage(columna_sintetica(direccion, amplitud), str(ruta), useCompression=True)
        caras = pd.DataFrame(planos_de_mascara(ruta, codigo, id_serie=ruta.stem))
        r = angulo_de_serie(caras, "eje_lateral")
        assert np.sign(r["con_signo"]) == signo and r["angulo"] > 3
