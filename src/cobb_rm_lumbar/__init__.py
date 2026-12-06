"""Funciones del proyecto Cobb-RM-Lumbar reunidas en un solo lugar.

Reúne, sin cambiar su lógica, las funciones que los cuadernos 05 a 12 copiaban de uno a otro: las tres fórmulas de
inclinación coronal, la regla del artículo, las medidas de acuerdo, la traducción de etiquetas de TotalSpineSeg a la
numeración de SPIDER y el cálculo de planos con ``compute-Cobb-angle.py``. Solo investigación; no es un dispositivo
médico ni está destinado al diagnóstico.
"""
from .formulas import formulas_de, inclinacion_sagital, con_formulas, FORMULAS
from .regla import (tabla_de_caras, maximo_entre_discos, regla_articulo, regla_articulo_vectorizada,
                    angulo_de_serie, angulo_restringido, pares_casi_maximos, DISCOS_LUMBARES_TSS)
from .acuerdo import icc_a1, limites_de_acuerdo, ic_bootstrap
from .etiquetas import NOMBRE_DISCO_TSS, tipo_tss, orden_nivel

__version__ = "0.1.0"
