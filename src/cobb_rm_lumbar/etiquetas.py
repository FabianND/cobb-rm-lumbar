"""Etiquetas de TotalSpineSeg y su traducción a la numeración de SPIDER (cuadernos 05 y 09, sin cambios de lógica).

TotalSpineSeg: médula 1, canal 2, vértebras 11-45 (46 = sexta lumbar), sacro 50, discos 63-100.
SPIDER: vértebras 1, 2, ... y discos 201, 202, ... de caudal a craneal; canal (y médula) 100; el sacro queda fuera.
"""
import numpy as np

NOMBRE_DISCO_TSS = {**{63 + k: f"C{k + 2}-C{k + 3}" for k in range(5)}, 71: "C7-T1",
                    **{72 + k: f"T{k + 1}-T{k + 2}" for k in range(11)}, 91: "T12-L1",
                    **{92 + k: f"L{k + 1}-L{k + 2}" for k in range(4)}, 96: "L5-L6", 100: "L5-S"}


def tipo_tss(l: int) -> str:
    "Clase de una etiqueta de TotalSpineSeg."
    return "disco" if 60 <= l <= 100 else "canal" if l in (1, 2) else "sacro" if l == 50 else "vertebra"


def orden_nivel(nombre: str) -> float:
    "Posición de un disco por su nombre anatómico: 0 = L5-S; crece hacia craneal (cuaderno 12)."
    if nombre == "L5-S":
        return 0.0
    if nombre == "L5-L6":
        return 0.5
    try:
        r, k = nombre.split("-")[0][0], int(nombre.split("-")[0][1:])
    except (ValueError, IndexError, AttributeError):
        return np.nan
    return {"L": 5 - k, "T": 17 - k, "C": 24 - k}.get(r, np.nan)


def ejes(img):
    "Ejes de índice (SimpleITK) lateral, anteroposterior y craneocaudal, y la matriz de dirección (cuaderno 09)."
    D = np.array(img.GetDirection()).reshape(3, 3)
    i_lr, i_ap, i_si = (int(np.argmax(np.abs(D[k, :]))) for k in range(3))
    assert len({i_lr, i_ap, i_si}) == 3, "No se pudieron asignar los ejes de la imagen"
    return D, i_lr, i_ap, i_si


def etiquetas_y_alturas(mascara):
    "Etiquetas presentes y altura física (mm, LPS: +z craneal) del centroide de cada una (cuaderno 05)."
    import SimpleITK as sitk
    from scipy import ndimage
    arr = sitk.GetArrayViewFromImage(mascara)
    etiquetas = [int(l) for l in np.unique(arr) if l != 0]
    centros = ndimage.center_of_mass(np.ones(arr.shape, dtype=np.uint8), labels=arr, index=etiquetas)
    return etiquetas, {l: mascara.TransformContinuousIndexToPhysicalPoint(tuple(float(v) for v in c[::-1]))[2]
                       for l, c in zip(etiquetas, centros)}


def traducir_a_spider(mascara, segmentador: str = "tss"):
    """Renumera una máscara automática a la convención de SPIDER, ordenando por la altura del centroide: vértebras
    1, 2, ... y discos 201, 202, ... de caudal a craneal; canal (y médula) = 100; sacro fuera. Devuelve la máscara
    traducida y una tabla con la equivalencia de cada etiqueta. (Cuadernos 05 y 09, sin cambios.)"""
    import SimpleITK as sitk
    arr = sitk.GetArrayFromImage(mascara)
    etiquetas, alturas = etiquetas_y_alturas(mascara)
    voxeles = np.bincount(arr.ravel().astype(np.int64))
    if segmentador == "iis":            # vértebras 1-24 y 101-124 (incompletas), canal 100, discos 201-224
        tipo = {l: "disco" if l > 200 else "canal" if l == 100 else "vertebra" for l in etiquetas}
    elif segmentador == "tss":          # médula 1, canal 2, vértebras 11-45, sacro 50, discos 63-100
        tipo = {l: tipo_tss(l) for l in etiquetas}
    else:
        raise ValueError(segmentador)
    lut = {l: 100 for l in etiquetas if tipo[l] == "canal"}
    lut.update({l: k for k, l in enumerate(sorted((l for l in etiquetas if tipo[l] == "vertebra"), key=alturas.get), 1)})
    lut.update({l: k for k, l in enumerate(sorted((l for l in etiquetas if tipo[l] == "disco"), key=alturas.get), 201)})
    salida = np.zeros(arr.shape, dtype=np.uint16)
    for l, nueva in lut.items():
        salida[arr == l] = nueva
    traducida = sitk.GetImageFromArray(salida)
    traducida.CopyInformation(mascara)
    vox_discos = [voxeles[l] for l in etiquetas if tipo[l] == "disco"]
    mediana_discos = float(np.median(vox_discos)) if vox_discos else np.nan
    tabla = [{"etiqueta_original": l, "tipo": tipo[l], "etiqueta_spider": lut.get(l, 0),
              "altura_mm": round(alturas[l], 2), "voxeles": int(voxeles[l]),
              "disco_pequeno": bool(tipo[l] == "disco" and voxeles[l] < 0.25 * mediana_discos)}
             for l in etiquetas]
    return traducida, tabla
