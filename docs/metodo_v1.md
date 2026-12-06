# Método v1: ángulo coronal lumbar en RM sagital

**Versión:** 1.0 · **Proyecto:** cobb-rm-lumbar · **Autor:** Edwar Fabian Nossa Díaz

Este documento especifica el método de forma que pueda implementarse sin consultar los cuadernos de análisis del proyecto. La versión aquí descrita se fijará y registrará en OSF, junto con su huella SHA-256, antes de compararla con cualquier medición de referencia. Por tanto, únicamente forman parte del método los procedimientos y decisiones que se describen explícitamente en este documento. Estas decisiones se basan en los resultados de los cuadernos 07 a 14, obtenidos sin una referencia clínica; deben entenderse como decisiones de diseño y no como evidencia de la exactitud del método.

## 1. Qué mide y para qué

El método estima un **ángulo coronal lumbar en decúbito a partir de una RM lumbar sagital de rutina**. Esta medida no equivale al ángulo de Cobb radiográfico, que se obtiene en una radiografía con el paciente de pie y, por tanto, en una posición distinta. Los dos valores no deben considerarse intercambiables. El método está destinado exclusivamente a investigación; su aplicación prevista es un estudio de comparación con el Cobb radiográfico medido por especialistas. No está validado para el diagnóstico ni para orientar decisiones clínicas. La población objetivo está constituida por adultos.

## 2. Entradas

El método requiere una serie sagital T1, que se considera la secuencia principal, y, cuando está disponible, una serie sagital T2 del mismo estudio, que se utiliza como repetición. Ambas se leen desde los archivos DICOM y conservan la información geométrica definida en sus cabeceras: espaciado, origen y matriz de dirección. La selección de las series y su conversión a NIfTI se realizan de acuerdo con el procedimiento establecido en el cuaderno 08 del repositorio.

## 3. Segmentación

Cada serie se procesa con TotalSpineSeg. Para el cálculo se utilizan las salidas generadas en su segundo paso (`step2_output`).

| Componente | Versión fijada |
|-|-|
| `totalspineseg` | 20261119 (PyPI) |
| Pesos | release `r20260730`; SHA-256 de `Dataset101_TotalSpineSeg_step1_r20260730.zip`: 781f81e8c94feccd3cef17d819ba5c293b506e9b1f2b106fc5e31b9dd85887b0; de `Dataset102_TotalSpineSeg_step2_r20260730.zip`: 494c640ab8cb25475bd0fc4338c0931d37079af9dd19403879335c3908c06b46 |
| `nnunetv2` | 2.6.2 |
| `kornia` | 0.8.2 |

TotalSpineSeg se instala en un entorno independiente y puede ejecutarse tanto en GPU como en CPU. Cuando se utiliza CPU, se activa la opción `--no-stalling` y se limita la ejecución a un solo proceso, ya que en las pruebas del cuaderno 13 se observaron bloqueos sin esta configuración. En ese mismo cuaderno se compararon las versiones 20261119 y 20260807 —esta última utilizada en los cuadernos anteriores— y las diferencias entre los ángulos obtenidos fueron inferiores a 0,04°. En consecuencia, para los análisis del proyecto, las mediciones producidas con ambas versiones se consideran equivalentes.

## 4. Discos que forman el ángulo

El cálculo considera exclusivamente los discos lumbares identificados por las etiquetas de TotalSpineSeg: 91 (T12-L1), 92 a 95 (L1-L2 a L4-L5), 96 (L5-L6, cuando existe una sexta vértebra lumbar) y 100 (el último disco lumbar, en contacto con el sacro). Los discos torácicos y cervicales incluidos en el campo de visión se descartan.

Se excluye todo disco lumbar cuya máscara alcance el **borde craneal** de la imagen, definido como el último plano en la dirección craneal. Esta exclusión responde a los resultados del cuaderno 13, en el que las caras de los discos con contacto craneal presentaron aproximadamente el doble de error que las demás. Cuando se aplica esta regla, el estudio queda marcado para indicar la exclusión. Aunque en los conjuntos analizados esta situación fue poco frecuente —entre una de cada 400 y una de cada 4.000 series, según el conjunto (cuaderno 14)—, se conserva como medida de salvaguarda. En cambio, el contacto con el borde lateral no da lugar a exclusión ni a una señal de calidad, porque en el cuaderno 13 no se asoció con una menor repetibilidad.

La máscara se renumera según la convención de SPIDER: discos 201, 202, …, ordenados de caudal a craneal según la altura de su centroide. Para ello se utiliza la función `traducir_a_spider` del módulo `cobb_rm_lumbar`. La correspondencia con el nombre anatómico original se conserva a partir de la etiqueta asignada por TotalSpineSeg.

## 5. Plano de cada cara del disco

Las caras superior e inferior de cada disco se calculan mediante `compute-Cobb-angle.py`, del repositorio DIAGNijmegen/cobb-angle-algorithm, fijado en el commit `72c712f31e1f3069aef77b98b20af448bbc5615a` (SHA-256 del archivo: `4b6de7ca4f12b134dfb9fc6b373768a4a3b9a8763d66238b5798c7eaa7c89849`). También se fija la dependencia Tiger en el commit `4c63f6d58ed3f8e7a0cec04b0352949f7b512919`. El código incorpora dos modificaciones respecto del original, ambas destinadas a adaptar o agilizar su ejecución sin cambiar el resultado: la adaptación a NumPy 2, que utiliza la parte real de los valores y vectores propios, y el cálculo de *marching cubes* dentro de la caja delimitadora de cada disco, ampliada con un margen de un vóxel, en lugar de procesar el volumen completo. Las dos modificaciones se encuentran en `cobb_rm_lumbar.planos.codigo_del_script(version="caja")`; el código resultante tiene la huella `4684cde2df797ff87a76b7b6ba5087d111f7875d99c245c53b158bf179522adc`. Para cada cara se utiliza su vector normal unitario **n** = (nx, ny, nz), expresado en el sistema de coordenadas del script: x lateral, y anteroposterior y z craneocaudal.

## 6. Inclinación coronal de cada cara

La fórmula principal es el **eje lateral proyectado**:

inclinación = arctan( nx·nz / (1 − nx²) )

Esta expresión corresponde a la inclinación de la recta que une los extremos laterales de la cara cuando se observa en proyección frontal (cuaderno 12). Además de esta estimación principal, se calculan dos medidas secundarias para comparación: `arctan(nx/nz)`, correspondiente a la fórmula del método publicado, y `arcsen(nx)`. Las tres expresiones están implementadas en `cobb_rm_lumbar.formulas`.

## 7. Ángulo

Sobre los discos lumbares que permanecen después de las exclusiones se aplica la regla descrita por van der Graaf *et al.* (2024). Para cada par de discos, donde *a* representa el disco caudal del par y *b* el craneal, se calcula el valor absoluto de la diferencia entre la inclinación de la cara inferior de *b* y la inclinación de la cara superior de *a*. El ángulo de la serie corresponde al mayor valor obtenido entre todos los pares. Si dos o más pares alcanzan el mismo máximo, se selecciona el primero al recorrerlos en orden caudal a craneal. Esta regla está implementada en `cobb_rm_lumbar.regla.regla_articulo`. Cuando quedan menos de dos discos disponibles, la serie se clasifica como **no medible**.

Para cada serie se registran los siguientes resultados:

- el ángulo calculado con la fórmula principal y con cada una de las dos fórmulas secundarias;
- el **valor con signo**, definido como la inclinación de la cara del disco craneal menos la inclinación de la cara del disco caudal del par seleccionado. Un valor negativo indica convexidad hacia la izquierda del paciente. Esta convención se comprobó mediante columnas sintéticas (cuaderno 10), una prueba de espejo y el análisis de la estenosis foraminal en RSNA (cuaderno 13);
- el par de discos seleccionado, identificado mediante sus nombres anatómicos;
- el **conjunto de pares casi máximos**, formado por los pares cuyo ángulo se encuentra a menos de T(A) grados del valor máximo. El umbral se define como T(A) = 1,96·√(π/2)·(b0 + b1·A), donde A es el ángulo medido y b0 y b1 son las constantes especificadas en la sección 8. Dado que el par que produce el máximo puede cambiar entre secuencias, este conjunto permite representar la incertidumbre sobre la localización anatómica de la curva de forma más informativa que un único par (cuaderno 12).

## 8. Incertidumbre de cada medición

Cada ángulo se acompaña de un intervalo de incertidumbre obtenido mediante simulación. El procedimiento utiliza las constantes fijadas en la tabla de esta sección y se aplica a las inclinaciones de las caras de los discos incluidos en el cálculo:

1. A la inclinación de cada cara de cada disco incluido se le añade un término de error de la forma c·σ(nivel)·z. En esta expresión, σ(nivel) depende del nivel anatómico, *c* es el multiplicador correspondiente al tipo de intervalo que se desea calcular y *z* es una variable aleatoria con distribución t de Student y ν grados de libertad, reescalada para tener varianza 1 mediante el factor √((ν − 2)/ν).
2. Se incorpora la correlación ρ entre las dos caras de un mismo disco. Para ello, a partir de dos valores independientes, z₁ y z₂, se asigna z₁ a la cara superior y ρ·z₁ + √(1 − ρ²)·z₂ a la cara inferior.
3. Se introduce también una correlación φ entre los errores de una misma cara en discos consecutivos, ordenados de caudal a craneal entre los discos incluidos. El error del disco *j* se genera como φ·(error del disco *j* − 1) + √(1 − φ²)·(error independiente del disco *j*). Esta operación se aplica por separado a las caras superiores y a las inferiores, y conserva la varianza de los errores.
4. Se aplica la regla de selección del ángulo descrita en la sección 7 a las inclinaciones perturbadas por el error. Este proceso se repite 2.000 veces para obtener una distribución simulada de ángulos.
5. A cada uno de los 2.000 ángulos simulados se le resta la mediana de la distribución. Así se conserva la dispersión de los resultados y se elimina el desplazamiento que el ruido introduce al seleccionar el máximo.
6. Se calculan los percentiles 2,5 y 97,5 de las desviaciones respecto de la mediana. Estos percentiles se ajustan mediante el factor de magnitud f(A) = máx(b0 + b1·A, 0,05) / máx(b0 + b1·A_ref, 0,05), donde A es el ángulo medido, y se suman al ángulo observado para obtener los límites del intervalo. El límite inferior se restringe a un mínimo de 0°.

El multiplicador *c* depende de la presencia de supresión de grasa, descrita en la sección 9. A cada serie se le asigna un factor *g*: vale 1 cuando no hay supresión y *k* cuando sí la hay. Si la señal no permite determinar el estado de supresión, la serie se trata como si no presentara supresión. Se calculan tres tipos de intervalo según el valor de *c*. Cuando *c = g*, se obtiene el **intervalo de la medición** de la propia serie. Cuando *c = √(g² + 1)*, se obtiene el **intervalo de repetición** esperado frente a otra secuencia sin supresión. Por último, cuando *c = √(g² + k²)*, se estima el intervalo de repetición frente a otra secuencia con supresión de grasa.

Para interpretar los resultados respecto del umbral de 10°, cada medición se asigna a una de tres categorías. Se clasifica **por encima** cuando el límite inferior del intervalo de la medición es igual o superior a 10°; **por debajo** cuando el límite superior es inferior a 10°; y como **indeciso** cuando el intervalo incluye el umbral.

| Constante | Significado | Valor |
|-|-|-|
| σ(nivel) | Error de una cara en una medición sin supresión de grasa, por nivel | T12-L1 0,4368°; L1-L2 0,4111°; L2-L3 0,4371°; L3-L4 0,4284°; L4-L5 0,4224°; L5-L6 0,4074°; L5-S 0,3264° |
| ρ | Correlación entre el error de las dos caras de un disco | 0,55 |
| φ | Correlación del error de una misma cara entre discos consecutivos | 0,1905 |
| ν | Grados de libertad de la distribución del error | 5,862 |
| b0, b1 | Recta del valor esperado de la diferencia absoluta T1–T2 según la magnitud del ángulo | b0 = 0,4249°; b1 = 0,01599 |
| A_ref | Ángulo de referencia del factor de magnitud | 6° |
| k | Factor del error de una secuencia con la grasa suprimida | 1,7759 |

Las constantes se estimaron en el cuaderno 14 a partir de pares de series T1–T2 de 1.801 estudios de Mendeley (490) y RSNA (1.311) cuya secuencia T2 no presenta supresión de grasa. El factor *k* se estimó adicionalmente mediante la comparación con los 678 estudios cuya T2 sí presenta supresión. Los procedimientos de estimación fueron los siguientes. Para cada nivel, σ(nivel) corresponde a la desviación estándar de las diferencias T1–T2 por cara, dividida por √2 y multiplicada por √((n − 1)/χ²₀,₀₅;ₙ₋₁), el factor que la lleva al límite superior de su intervalo de confianza del 95 %. Como L5-L6 cuenta con menos de 30 caras, se utiliza para ese nivel el valor estimado con el conjunto de todos los niveles. La constante ρ es la correlación de Pearson entre las diferencias de las dos caras de un mismo disco, mientras que φ representa la correlación entre las diferencias de una misma cara en discos consecutivos. Los grados de libertad se calculan como ν = 4 + 3/γ, donde γ es la curtosis en exceso de las diferencias estandarizadas por nivel, después de excluir el 0,5 % de valores más extremos. Los parámetros b0 y b1 corresponden a la recta de mínimos cuadrados de |T2 − T1| en función de la media de los dos ángulos, tras excluir el 1 % de pares con las diferencias más altas. Finalmente, *k* se calcula como √(2r − 1), donde *r* es la razón entre la varianza de las diferencias por cara en los estudios con supresión y la varianza correspondiente a los estudios sin supresión, una vez restada a cada estudio su diferencia media.

La combinación de constantes y supuestos de simulación se seleccionó entre 236.196 configuraciones evaluadas mediante validación cruzada en cinco particiones, aplicando una regla de selección definida antes de la evaluación (cuaderno 14). Varias configuraciones mostraron un comportamiento equivalente; entre las que alcanzaron una cobertura compatible con el 95 % esperado dentro de la variabilidad aleatoria, se eligió la que produjo el intervalo más estrecho. En la validación cruzada, el intervalo de repetición incluyó el ángulo de la secuencia complementaria en el 94,9 % de las series de Mendeley sin supresión, el 95,2 % de RSNA sin supresión y el 94,8 % de RSNA con supresión. Como comprobación adicional, en SPIDER —conjunto que no se utilizó para estimar las constantes— el intervalo incluyó el ángulo correspondiente en el 97,4 % de las series de 190 estudios.

El intervalo cuantifica la repetibilidad entre dos secuencias pertenecientes a un mismo estudio y procesadas con el mismo segmentador. No caracteriza la variabilidad entre sesiones diferentes ni el acuerdo con el Cobb radiográfico. Estas dos propiedades requieren datos de referencia específicos y no pueden inferirse de la comparación T1–T2.

## 9. Señales de calidad

Las señales de calidad acompañan cada resultado y se utilizan para contextualizar su interpretación; ninguna de ellas, por sí sola, determina la exclusión de un estudio. La única exclusión prevista en el método es la de los discos que alcanzan el borde craneal de la imagen (sección 4). La detección de supresión de grasa tiene, además, una función cuantitativa, ya que determina el factor *g* utilizado en el cálculo de los intervalos (sección 8).

| Señal | Definición |
|-|-|
| Disco excluido por el borde craneal | Se excluyó al menos un disco lumbar por tocar el borde craneal |
| Cobertura lumbar incompleta | Falta alguno de los discos 91 a 95 o el 100 entre los discos usados |
| Sexta lumbar | Aparece la etiqueta 96 |
| Disco pequeño | Algún disco usado tiene menos del 25 % de los vóxeles de la mediana de los discos de la máscara |
| Inclinación sagital alta | Alguna cara del par elegido tiene una inclinación sagital, arctan(ny/nz), mayor de 30° |
| Numeración distinta entre T1 y T2 | Las dos secuencias del estudio no asignan el mismo nombre anatómico a los mismos discos |
| Supresión de grasa | En una serie T2, la razón log10(percentil 95 del tejido situado a más de 20 mm por detrás del canal / mediana del canal) es menor de −0,091. Las series T1 no se marcan |

La supresión de grasa se identifica a partir de la máscara renumerada (sección 4), utilizando los cinco cortes sagitales centrados en la posición lateral media del canal (etiqueta 100). En cada corte se erosionan en un vóxel las máscaras del canal, las vértebras y los discos, sin aplicar erosión a lo largo del eje lateral. La mediana de intensidad del canal se calcula sobre la máscara erosionada. La región de tejido posterior comprende los vóxeles situados a más de 20 mm del borde posterior del canal, medidos hacia posterior para cada fila en dirección craneocaudal y para cada corte. Se excluyen de esta región los vóxeles cuya intensidad sea inferior al percentil 10 de los valores de los cinco cortes, considerados correspondientes al aire. Si el canal o la región posterior contienen menos de 50 vóxeles, la señal se considera no medible y la serie queda sin clasificar. El umbral de −0,091 se obtuvo mediante el método de Otsu aplicado a las secuencias T2 de RSNA (cuaderno 13).

La presencia de supresión de grasa se incorpora al cálculo del intervalo porque, en los datos analizados, las secuencias con supresión presentaron un error aproximadamente 1,75 veces mayor y un menor acuerdo con T1 (cuadernos 13 y 14). Con la información disponible no es posible distinguir entre una secuencia STIR y una T2 con saturación química de la grasa.

## 10. Qué se informa por estudio

Para cada estudio se registran las versiones del segmentador y de sus dependencias (sección 3), así como la versión del módulo `cobb_rm_lumbar`. Para cada serie se informa la secuencia utilizada, el ángulo calculado con las tres fórmulas, el valor con signo, el par de discos seleccionado y el conjunto de pares casi máximos. También se reportan el estado de supresión de grasa, el intervalo de la medición, el intervalo de repetición frente a una secuencia sin supresión y, cuando corresponda, frente a una secuencia con supresión, la clasificación respecto del umbral de 10°, los discos excluidos y todas las señales de calidad. Cuando el estudio dispone de ambas secuencias, T1 y T2, el resultado principal corresponde a T1.

## 11. Cambios y versiones

- **Actualización de TotalSpineSeg sin cambiar los pesos.** Se permite adoptar una versión nueva después de repetir la comparación descrita en el cuaderno 13 sobre las mismas 50 series de SPIDER. Si las diferencias angulares se mantienen en el orden de las observadas al repetir la segmentación con una misma versión, el procedimiento se considera todavía correspondiente al método v1 y basta con actualizar el registro de versiones.
- **Cambios que definen un método nuevo.** La modificación de los pesos, del segmentador, de la fórmula principal, de la región analizada, de la regla de cálculo o de las constantes da lugar a un método distinto. Antes de aplicarlo a datos con una medición de referencia, debe evaluarse nuevamente su acuerdo y registrarse como una nueva versión (v1.1 o v2).
- **Cambios editoriales.** Las correcciones de redacción que no alteren el cálculo se documentan con su fecha, sin modificar el número de versión.

## 12. Implementación de referencia

El módulo `cobb_rm_lumbar` del repositorio (`src/cobb_rm_lumbar/`, con sus pruebas en `tests/`) implementa las fórmulas, la regla de selección del ángulo, la renumeración de las máscaras y el cálculo de los planos. Los valores de las constantes definidos en la sección 8 se fijan en el cuaderno 14 y se almacenan también en el archivo `constantes_metodo_v1.json`, incluido entre sus resultados. El cuaderno aplica el procedimiento completo a los conjuntos Mendeley, RSNA y SPIDER como comprobación de que la especificación escrita permite reproducir su implementación.

## Referencias

- van der Graaf JW *et al.* Development and validation of AI-based automatic measurement of coronal Cobb angles in degenerative scoliosis using sagittal lumbar MRI. *European Radiology*. 2024;34(9):5748–5757. doi:10.1007/s00330-024-10616-8. Código: DIAGNijmegen/cobb-angle-algorithm.
- TotalSpineSeg: neuropoly/totalspineseg (LGPL-3.0).
- Preregistro del análisis del cuaderno 10: doi:10.17605/OSF.IO/KP5DU.
