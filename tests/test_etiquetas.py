import numpy as np
import pytest
from cobb_rm_lumbar import orden_nivel, tipo_tss, NOMBRE_DISCO_TSS
from cobb_rm_lumbar.etiquetas import traducir_a_spider


def test_nombres_y_orden():
    assert NOMBRE_DISCO_TSS[100] == "L5-S" and NOMBRE_DISCO_TSS[91] == "T12-L1" and NOMBRE_DISCO_TSS[82] == "T11-T12"
    assert [orden_nivel(n) for n in ("L5-S", "L5-L6", "L4-L5", "T12-L1", "T11-T12")] == [0.0, 0.5, 1.0, 5.0, 6.0]
    assert (tipo_tss(2), tipo_tss(45), tipo_tss(50), tipo_tss(100)) == ("canal", "vertebra", "sacro", "disco")


def test_traduccion_ordena_de_caudal_a_craneal():
    sitk = pytest.importorskip("SimpleITK")
    arr = np.zeros((40, 8, 8), np.uint8)                  # ejes de numpy: z, y, x
    # de abajo hacia arriba en el arreglo: sacro 50, disco 100 (L5-S), L5 (45), disco 95, L4 (44); canal 2
    for z0, l in ((0, 50), (6, 100), (9, 45), (15, 95), (18, 44)):
        arr[z0:z0 + 3, 2:5, 2:5] = l
    arr[:, 6, 6] = 2
    img = sitk.GetImageFromArray(arr)
    img.SetDirection((1, 0, 0, 0, 1, 0, 0, 0, 1))         # índice z creciente = +z físico = craneal en LPS
    traducida, tabla = traducir_a_spider(img, "tss")
    t = {f["etiqueta_original"]: f["etiqueta_spider"] for f in tabla}
    assert t == {2: 100, 44: 2, 45: 1, 50: 0, 95: 202, 100: 201}
    assert set(np.unique(sitk.GetArrayFromImage(traducida))) == {0, 1, 2, 100, 201, 202}
