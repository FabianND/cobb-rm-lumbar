"""Planos de las caras de los discos con ``compute-Cobb-angle.py`` (DIAGNijmegen/cobb-angle-algorithm).

Se descarga el script del commit fijado, se verifica su huella, se aplica la adaptación a NumPy 2 (cuaderno 02) y, si se
pide, la versión con la caja de cada disco (cuaderno 10, que reprodujo exactamente los planos de los cuadernos 03 y 05
en 894 máscaras de SPIDER). Necesita Tiger (commit 4c63f6d), scikit-image, SciPy, matplotlib y requests.
"""
import contextlib
import hashlib
import io
import shutil
import tempfile
from pathlib import Path

import numpy as np

from .formulas import formulas_de

COMMIT_SCRIPT = "72c712f31e1f3069aef77b98b20af448bbc5615a"
SHA256_SCRIPT = "4b6de7ca4f12b134dfb9fc6b373768a4a3b9a8763d66238b5798c7eaa7c89849"
COMMIT_TIGER = "4c63f6d58ed3f8e7a0cec04b0352949f7b512919"
URL_SCRIPT = f"https://raw.githubusercontent.com/DIAGNijmegen/cobb-angle-algorithm/{COMMIT_SCRIPT}/compute-Cobb-angle.py"

_LINEA_EIG = "    eigenvalues, eigenvectors = np.linalg.eig(matrix)\n"
_PARCHE_EIG = "    eigenvalues, eigenvectors = eigenvalues.real, eigenvectors.real  # adaptación a NumPy 2 (ver cuaderno 02)\n"
_LINEA_IMPORT = "from skimage import measure\n"
_LINEA_MC = "        verts, faces, normals, values = measure.marching_cubes(mask_temp, 0.5)\n"
_CAJA = ("        _caja = tuple(slice(max(s.start - 1, 0), min(s.stop + 1, n))  # caja del disco con un vóxel de margen\n"
         "                      for s, n in zip(_ndimage.find_objects((mask_temp > 0).astype(np.uint8))[0], mask_temp.shape))\n"
         "        verts, faces, normals, values = measure.marching_cubes(mask_temp[_caja], 0.5)\n"
         "        verts = verts + np.array([s.start for s in _caja], dtype=verts.dtype)  # vértices en la posición del volumen\n")


def codigo_del_script(original: bytes = None, version: str = "caja") -> str:
    """Texto del script listo para ejecutar. `original` son los bytes descargados (si no se dan, se descargan);
    version = 'original' (solo la adaptación a NumPy 2) o 'caja'."""
    if original is None:
        import requests
        original = requests.get(URL_SCRIPT, timeout=60).content
    assert hashlib.sha256(original).hexdigest() == SHA256_SCRIPT, "El script descargado NO coincide con el verificado"
    texto = original.decode("utf-8")
    assert texto.count(_LINEA_EIG) == 1
    numpy2 = texto.replace(_LINEA_EIG, _LINEA_EIG + _PARCHE_EIG)
    if version == "original":
        return numpy2
    assert numpy2.count(_LINEA_IMPORT) == 1 and numpy2.count(_LINEA_MC) == 1
    return (numpy2.replace(_LINEA_IMPORT, _LINEA_IMPORT + "from scipy import ndimage as _ndimage  # para la caja de cada disco\n")
                  .replace(_LINEA_MC, _CAJA))


def ejecutar_script(ruta, codigo: str) -> dict:
    "Corre el script sobre una máscara (numeración de SPIDER) y devuelve su espacio de nombres, sin mostrar figuras."
    import matplotlib.pyplot as plt
    with tempfile.TemporaryDirectory() as ti, tempfile.TemporaryDirectory() as to:
        shutil.copy(ruta, Path(ti) / Path(ruta).name)
        fuente = (codigo.replace("mask_path = Path('path/to/spine/segmentations')", f"mask_path = Path({ti!r})")
                        .replace("image_path = Path('path/to/output/images')", f"image_path = Path({to!r})"))
        ns = {"__name__": "compute_cobb_angle"}
        mostrar_original, figuras_previas = plt.show, set(plt.get_fignums())
        plt.show = lambda *a, **k: None
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(fuente, "compute-Cobb-angle.py", "exec"), ns)
        finally:
            plt.show = mostrar_original
            for num in set(plt.get_fignums()) - figuras_previas:
                plt.close(num)
    return ns


def filas_de_planos(ns: dict, **ident) -> list:
    "Una fila por cara de disco con los planos del script (columnas de planos_por_cara.csv del cuaderno 10)."
    labels, discos = [int(l) for l in ns["labels"]], ns["all_discs"]
    d_inf, d_sup = labels[ns["index_highest_vertebra"]], labels[ns["index_lowest_vertebra"]]
    filas = []
    for lab in labels:
        d = discos[lab]
        for cara, normal, punto, angulo, seleccion_v, elegida in (
                ("inferior", d.normal_L, d.point_L, d.angle_L, d.lower, lab == d_inf),
                ("superior", d.normal_U, d.point_U, d.angle_U, d.upper, lab == d_sup)):
            n = np.asarray(normal, dtype=float)
            u = n / np.linalg.norm(n)
            filas.append({**ident, "disco": lab, "cara": cara,
                          "nx": n[0], "ny": n[1], "nz": n[2], "px": punto[0], "py": punto[1], "pz": punto[2],
                          "n_vertices": int(np.sum(seleccion_v)),
                          "angulo_coronal_script": float(angulo),
                          "arcsen_nx": float(np.degrees(np.arcsin(np.clip(u[0], -1, 1)))),
                          "eje_lateral": float(formulas_de(*u)["eje_lateral"]),
                          "inclinacion_sagital": float(np.degrees(np.arctan(u[1] / u[2]))),
                          "elegida_script": bool(elegida), "angulo_script_serie": float(ns["angle"])})
    return filas


def planos_de_mascara(ruta, codigo: str, **ident) -> list:
    "Planos de una máscara; lista vacía si el script no encuentra discos (asigna 9999)."
    ns = ejecutar_script(ruta, codigo)
    if float(ns["all_scans"][Path(ruta).stem]) == 9999:
        return []
    return filas_de_planos(ns, **ident)
