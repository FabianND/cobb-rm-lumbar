"""Inclinación coronal de una cara de disco a partir de su normal unitaria n = (nx, ny, nz).

Sistema del script: x lateral, y anteroposterior, z craneocaudal (vóxeles de 0,5 mm, orientación LPS).
- eje lateral proyectado: arctan(nx·nz / (1 − nx²)), la recta entre los extremos laterales de la cara vista de frente
  (fórmula principal del proyecto desde el cuaderno 07);
- arctan(nx/nz): traza del plano en un corte coronal (fórmula del método publicado);
- arcsen(nx): ángulo tridimensional entre la dirección lateral del plano y el eje lateral.
"""
import numpy as np
import pandas as pd

FORMULAS = {"eje_lateral": "eje lateral proyectado", "arctan": "arctan(nx/nz)", "arcsen": "arcsen(nx)"}


def formulas_de(nx, ny, nz):
    "Las tres inclinaciones (grados). Admite números o arreglos; la normal debe estar normalizada."
    nx, nz = np.asarray(nx, dtype=float), np.asarray(nz, dtype=float)
    return {"arctan": np.degrees(np.arctan(nx / nz)),
            "arcsen": np.degrees(np.arcsin(np.clip(nx, -1, 1))),
            "eje_lateral": np.degrees(np.arctan(nx * nz / (1 - nx ** 2)))}


def inclinacion_sagital(ny, nz):
    "Inclinación sagital de la cara (grados): arctan(ny/nz)."
    return np.degrees(np.arctan(np.asarray(ny, dtype=float) / np.asarray(nz, dtype=float)))


def con_formulas(df: pd.DataFrame) -> pd.DataFrame:
    "Añade incl_eje_lateral, incl_arctan, incl_arcsen e incl_sagital a una tabla con nx, ny, nz (normaliza antes)."
    u = df[["nx", "ny", "nz"]].to_numpy(float)
    u = u / np.linalg.norm(u, axis=1, keepdims=True)
    f = formulas_de(u[:, 0], u[:, 1], u[:, 2])
    return df.assign(**{f"incl_{k}": v for k, v in f.items()}, incl_sagital=inclinacion_sagital(u[:, 1], u[:, 2]))
