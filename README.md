# PRL — Estimación de la curvatura coronal lumbar a partir de resonancias magnéticas

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24898337.svg)](https://doi.org/10.5281/zenodo.24898337)
[![Método v1 OSF](https://img.shields.io/badge/OSF-m%C3%A9todo%20v1-blue)](https://doi.org/10.17605/OSF.IO/S9YKZ)
[![Preregistro OSF](https://img.shields.io/badge/OSF-preregistered-blue)](https://doi.org/10.17605/OSF.IO/KP5DU)
[![Revisión de alcance OSF](https://img.shields.io/badge/OSF-scoping%20review-blue)](https://doi.org/10.17605/OSF.IO/WXQ5G)
[![Licencia](https://img.shields.io/badge/licencia-Apache--2.0-green)](LICENSE)

> **Investigación abierta · En búsqueda de colaboración institucional para validación clínica.**

**¿Y si una resonancia magnética lumbar que ya se realiza en la práctica clínica pudiera aportar información adicional sobre la curvatura de la columna?**

Cada año se realizan muchísimas resonancias magnéticas lumbares, sobre todo por dolor de espalda. Aunque estas imágenes contienen información sobre la geometría de la columna vertebral, la evaluación de la escoliosis continúa basándose principalmente en radiografías de pie y en la medición del ángulo de Cobb.

El **Proyecto de Radiología Lumbar (PRL)** investiga la curvatura coronal lumbar en resonancia magnética y explora una posibilidad: aprovechar las resonancias magnéticas lumbares sagitales de rutina para estimar automáticamente la curvatura coronal lumbar mediante un procedimiento reproducible, cuantificar su incertidumbre y estudiar hasta dónde puede llegar esta aproximación.

No se trata simplemente de aplicar un algoritmo existente. El trabajo comprende la reproducción independiente de métodos publicados, la evaluación de sus limitaciones, el análisis de su comportamiento en diferentes conjuntos de datos y la construcción de un procedimiento abierto que pueda ser examinado y reproducido por otros investigadores.

---

## ¿Cómo funciona la propuesta?

<p align="center">
  <img src="docs/figuras/procedimiento_rm_a_angulo.png" width="900" alt="De la RM sagital al ángulo: corte sagital original, la misma imagen con la segmentación automática y la vista coronal con las caras de los discos y el ángulo de 20,4°">
</p>

<sub>Una serie real de principio a fin: la RM sagital tal como sale del resonador (1), la segmentación automática de vértebras y discos (2) y la vista coronal reconstruida con la inclinación de cada cara de disco (3). En magenta, el par de caras que define el ángulo, acompañado de su intervalo de repetición; la secuencia T2 del mismo estudio dio 20,6°, dentro de ese intervalo. Imagen: serie 38_t1 del conjunto público SPIDER (van der Graaf <i>et al.</i>, 2024; licencia CC BY 4.0).</sub>

El procedimiento parte de imágenes sagitales de resonancia magnética lumbar. Mediante segmentación automática se identifican las estructuras vertebrales y los discos intervertebrales; posteriormente, se utiliza su geometría para estimar la orientación de los espacios discales y obtener un ángulo coronal lumbar acompañado de una estimación de incertidumbre.

El resultado es una medida experimental que busca caracterizar la curvatura observada en la resonancia, no una medición radiográfica de Cobb equivalente.

## El método en funcionamiento

**PRL | Proyecto de Radiología Lumbar.** Software de investigación que estima el ángulo coronal lumbar, con su intervalo, a partir de resonancias sagitales de rutina. No es un dispositivo médico ni está validado clínicamente. ¿Tienes preguntas, críticas o ideas para validarlo? [Abre un issue](https://github.com/FabianND/cobb-rm-lumbar/issues) y lo conversamos.

https://github.com/user-attachments/assets/fc09ca13-16b0-451e-b8bc-d6835430364c

<sub>Demostración de 2 min 27 s: carga de una resonancia, segmentación y medición automáticas, resultado con su intervalo e informe.  Imágenes: Sudirman, S. <i>et al.</i> (2019). «Lumbar Spine MRI Dataset», Mendeley Data, V2. <a href="https://doi.org/10.17632/k57fr854j2.2">doi:10.17632/k57fr854j2.2</a>. Licencia <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Se muestran con la segmentación y las mediciones que añade el aplicativo.</sub>

El aplicativo del video es un desarrollo cerrado y no se distribuye en este repositorio. El método que utiliza sí está publicado aquí, con su [descripción completa](docs/metodo_v1.md) y su [código](src/). Se puede solicitar el acceso al aplicativo por mensaje directo.

## Lo que se ha conseguido

En lugar de limitarse a una prueba de concepto, el proyecto ha recorrido varias etapas de reproducción, evaluación y consolidación metodológica.

**Reproducción independiente de un método publicado.** Se partió de un procedimiento descrito en *European Radiology* (van der Graaf et al., 2024). Se verificaron sus componentes, se contrastaron decisiones de implementación con los autores originales y se resolvieron discrepancias entre el artículo y el código disponible.

**Evaluación con diferentes fuentes de información.** El procedimiento se ha estudiado utilizando más de 5.000 series de resonancia magnética procedentes de tres conjuntos de datos públicos: SPIDER, RSNA LumbarDISC y Lumbar Spine MRI Dataset de Mendeley. Esto permitió explorar su comportamiento en información procedente de diferentes contextos y condiciones de adquisición.

**Estudio de la reproducibilidad y la incertidumbre.** Se investigó la concordancia entre secuencias T1 y T2, la influencia de las características técnicas de las imágenes, el comportamiento de los segmentadores y las fuentes de variabilidad de la medición. El análisis también permitió incorporar un intervalo de incertidumbre asociado a cada estimación.

<p align="center">
  <img src="salidas/resultados_semana5/10_angulo_coronal_externo/analisis6_panel_pacientes_con_escoliosis.png" width="900" alt="Vista coronal reconstruida de los cinco pacientes de Mendeley cuyo informe menciona escoliosis, en T1 arriba y T2 abajo, con el par de caras que define el ángulo y los centroides vertebrales">
</p>

<sub>Las cinco personas del Lumbar Spine MRI Dataset de Mendeley (licencia CC BY 4.0) cuyo informe radiológico menciona escoliosis, vistas desde la espalda en la reconstrucción coronal: secuencia T1 arriba y T2 abajo. En cian, el par de caras de disco que define el ángulo; en verde, los centroides vertebrales. El ángulo cambia muy poco de una secuencia a otra, y en cuatro de los cinco casos quedó entre los cinco más altos de más de 500 estudios; en el quinto (paciente 197) quedó por encima del percentil 80, pero con el lado contrario al del informe. Con cinco casos no se puede estimar sensibilidad ni especificidad, así que la figura ilustra el comportamiento de la medida y no es una evaluación diagnóstica.</sub>

**Un procedimiento más allá del entorno experimental.** El código se organizó en un módulo reutilizable, se incorporaron pruebas automáticas y se verificó la ejecución del procedimiento completo, incluida la segmentación, en un entorno sin GPU.

**Una fórmula geométrica propia.** El proyecto propuso medir la inclinación de cada disco con el eje lateral proyectado, arctan(n<sub>x</sub>n<sub>z</sub> / (1 − n<sub>x</sub><sup>2</sup>)), que reproduce exactamente la línea que une los extremos laterales del disco vista de frente, aunque el disco esté inclinado hacia adelante o hacia atrás. La geometría explica por qué hacía falta: la fórmula publicada confunde parte de esa inclinación sagital con inclinación coronal.

<p align="center">
  <img src="docs/figuras/formula_geometria.png" width="700" alt="Inclinación coronal medida según la inclinación sagital de la cara del disco, con la fórmula publicada y con el eje lateral proyectado, para 5°, 10° y 20° de inclinación real">
</p>

<sub>Cuando la cara del disco se inclina en el plano sagital, la fórmula publicada, arctan(n<sub>x</sub>/n<sub>z</sub>), sobreestima su inclinación coronal (gris), mientras que el eje lateral proyectado la mantiene en su valor real (magenta). Curvas teóricas para caras con 5°, 10° y 20° de inclinación coronal real.</sub>

Esa diferencia no se quedó en la teoría. Al rotar caras de discos reales y comparar cada fórmula con el borde que se ve en la proyección coronal, el eje lateral proyectado fue el que menos se alejó, sobre todo en los discos más inclinados.

<p align="center">
  <img src="docs/figuras/tres_formulas_spider.png" width="900" alt="Error medio de arctan(nx/nz), arcsen(nx) y el eje lateral proyectado según la inclinación total de la cara del disco, en 58.688 caras de discos reales de SPIDER">
</p>

<sub>Error absoluto medio de cada fórmula frente al borde visible en la proyección coronal, por tramos de inclinación total de la cara, en 58.688 caras de discos reales del conjunto SPIDER (licencia CC BY 4.0) rotadas artificialmente. Por encima de 50°, el error medio es de 16,6° con arctan(n<sub>x</sub>/n<sub>z</sub>), 9,0° con arcsen(n<sub>x</sub>) y 5,0° con el eje lateral proyectado.</sub>

**Cierre de la etapa 1: el método v1.** Todo lo anterior desembocó en la definición del método v1. Quedaron fijados los valores y parámetros que orientarán el protocolo de investigación de la siguiente etapa, el procedimiento se escribió paso a paso en [`docs/metodo_v1.md`](docs/metodo_v1.md) ([versión en inglés](docs/method_v1_english.md)) y se [registró en OSF](https://doi.org/10.17605/OSF.IO/S9YKZ) antes de cualquier comparación con mediciones clínicas. Con la versión [v1.0.0](https://github.com/FabianND/cobb-rm-lumbar/releases/tag/v1.0.0), el proyecto termina su etapa con datos públicos y queda listo para la evaluación con pacientes reales.

Estos avances constituyen una base de investigación reproducible. Sin embargo, todavía queda una pregunta fundamental por responder: ¿qué tan cerca está esta estimación de la medición realizada por un especialista en una radiografía de columna de pie?

---

## El siguiente paso: validación clínica

<p align="center">
  <img src="docs/figuras/etapas_del_proyecto.png" width="900" alt="Etapa 1 completada con datos públicos y etapa 2 en búsqueda de colaboración para comparar con el Cobb radiográfico">
</p>

<sub>Primera etapa: reproducción y evaluación con datos públicos. Siguiente etapa: comparación con mediciones clínicas de referencia.</sub>

Los conjuntos de datos públicos han permitido estudiar la estabilidad, reproducibilidad y comportamiento técnico del procedimiento. No obstante, estas propiedades no demuestran por sí solas su validez clínica.

Para responder esa pregunta se necesita información que actualmente no está disponible en los conjuntos utilizados: **resonancias magnéticas lumbares y radiografías de columna en bipedestación correspondientes a los mismos pacientes**, con mediciones de Cobb realizadas por especialistas o la posibilidad de obtenerlas mediante una colaboración.

Por esta razón, el proyecto se encuentra en búsqueda de colaboración con:

- Hospitales y clínicas con servicios de radiología.
- Radiólogos interesados en investigación musculoesquelética.
- Cirujanos de columna y especialistas en deformidades espinales.
- Grupos de investigación en imágenes médicas, procesamiento de imágenes e inteligencia artificial.

El interés es desarrollar una evaluación retrospectiva con datos clínicos pareados, bajo los correspondientes procedimientos de aprobación ética, protección de datos y acuerdos institucionales.

### ¿Qué puede aportar el proyecto a una colaboración?

- Un procedimiento de investigación documentado y reproducible.
- Código abierto que puede ejecutarse localmente, sin necesidad de GPU.
- Un método definido y [registrado en OSF](https://doi.org/10.17605/OSF.IO/S9YKZ) antes de su evaluación con datos clínicos.
- Una base técnica para estudiar la relación entre la estimación en RM y el Cobb radiográfico.
- La posibilidad de desarrollar conjuntamente una investigación y sus correspondientes publicaciones científicas.

Las condiciones de acceso a los datos, participación institucional, análisis y autoría se establecerían de común acuerdo con cada grupo colaborador.

<sub>El proyecto es independiente y se encuentra abierto a propuestas de colaboración académica, clínica y científica.</sub>

## ¿Te interesa participar?

La siguiente etapa depende de establecer conexiones con instituciones y profesionales que permitan llevar esta investigación hacia una evaluación con pacientes reales.

Si trabajas en radiología, cirugía de columna, investigación clínica o procesamiento de imágenes médicas, tu experiencia y participación podrían contribuir significativamente a este propósito.

**Contacto directo:** [nossadiaz@gmail.com](mailto:nossadiaz@gmail.com)

**Repositorio:** [github.com/FabianND/cobb-rm-lumbar](https://github.com/FabianND/cobb-rm-lumbar)

**ORCID:** [0009-0002-1941-0985](https://orcid.org/0009-0002-1941-0985)

También puedes plantear preguntas técnicas o propuestas de colaboración mediante los [Issues de GitHub](https://github.com/FabianND/cobb-rm-lumbar/issues).

---

## Transparencia y reproducibilidad

PRL es un proyecto de investigación abierta. El desarrollo se ha documentado progresivamente para que sus decisiones, resultados y modificaciones puedan ser examinados por cualquier persona interesada.

**¿Quieres conocer cómo se llegó hasta aquí?**

El README presenta una visión general del proyecto. Para consultar el trabajo en profundidad, cada versión documenta una etapa concreta de su evolución:

**[Consultar todas las versiones y releases del proyecto →](https://github.com/FabianND/cobb-rm-lumbar/releases)**

En ellas se encuentran los análisis, resultados, decisiones metodológicas y materiales correspondientes a cada etapa. Las versiones v0.0.1 a v0.0.6 documentan, semana a semana, la reproducción, las pruebas de robustez y el estudio del error, y la [v1.0.0](https://github.com/FabianND/cobb-rm-lumbar/releases/tag/v1.0.0) cierra la etapa 1 con la definición del método. Cada versión tiene su propio DOI en Zenodo.

### Registros y documentación científica

- **Método v1:** [OSF – S9YKZ](https://doi.org/10.17605/OSF.IO/S9YKZ). Definición escrita del método, con sus constantes e intervalo de incertidumbre, registrada antes de compararlo con mediciones clínicas. Documento: [docs/metodo_v1.md](docs/metodo_v1.md) · [English](docs/method_v1_english.md).
- **Plan de análisis preregistrado:** [OSF – KP5DU](https://doi.org/10.17605/OSF.IO/KP5DU). Plan establecido antes del análisis de los conjuntos externos.
- **Protocolo de revisión de alcance:** [OSF – WXQ5G](https://doi.org/10.17605/OSF.IO/WXQ5G). Revisión sobre métodos automatizados y semiautomatizados para medir la curvatura coronal de la columna y detectar escoliosis mediante RM y TC en adultos.
- **Documentación metodológica:** [docs/](docs/). Incluye la descripción del procedimiento y sus fundamentos.
- **Código fuente:** [src/](src/).
- **Cuadernos de análisis:** [notebooks/](notebooks).
- **Pruebas automáticas:** [tests/](tests/).

### Publicación de referencia

van der Graaf JW et al. (2024). *[Artículo original sobre la medición automática del ángulo de Cobb en resonancia magnética](https://doi.org/10.1007/s00330-024-10616-8).* European Radiology, 34, 5748–5757.

---

## Alcance y limitaciones

**Este proyecto es exclusivamente de investigación.** No constituye un dispositivo médico, no está destinado al diagnóstico y no debe utilizarse para tomar decisiones clínicas.

La medida obtenida se denomina ángulo coronal lumbar estimado en RM sagital para distinguirla del ángulo de Cobb radiográfico. Ambas mediciones se obtienen en condiciones y modalidades de imagen diferentes.

Los resultados actuales permiten estudiar propiedades técnicas del procedimiento, pero todavía no establecen su equivalencia, exactitud ni utilidad clínica frente a la medición radiográfica. Precisamente, esa es la pregunta que se pretende investigar en la siguiente etapa.

## Licencia y uso de los datos

El código desarrollado para este proyecto se distribuye bajo licencia [Apache-2.0](LICENSE).

Los conjuntos de datos externos conservan sus respectivas licencias, condiciones de acceso y restricciones de uso. El repositorio no redistribuye los conjuntos originales; algunas figuras de este README muestran cortes o reconstrucciones derivadas de SPIDER y del Lumbar Spine MRI Dataset de Mendeley, ambos publicados con licencia CC BY 4.0. El video de demostración también muestra imágenes de este último conjunto. De RSNA solo se conservan resultados agregados.

El aplicativo que aparece en el video no forma parte de este repositorio ni está cubierto por su licencia.

---

## English summary

**Could routine lumbar MRI provide additional information about spinal curvature?**

PRL (*Proyecto de Radiología Lumbar*, Lumbar Radiology Project) is an open research project investigating the automatic estimation of lumbar coronal curvature from routine sagittal MRI.

Starting from a method published in *European Radiology* (2024), the project has independently reproduced the approach, examined its technical limitations and evaluated its behaviour using more than 5,000 MRI series from three public datasets: SPIDER, RSNA LumbarDISC and the Mendeley Lumbar Spine MRI Dataset.

The work has progressed beyond initial implementation to include reproducibility analyses, uncertainty estimation, segmentation assessment, automated software tests and a geometric formula of its own for disc inclination. Stage 1 closes with method v1: its values and parameters are fixed, the procedure is written down ([`docs/method_v1_english.md`](docs/method_v1_english.md)) and [registered on OSF](https://doi.org/10.17605/OSF.IO/S9YKZ), and release [v1.0.0](https://github.com/FabianND/cobb-rm-lumbar/releases/tag/v1.0.0) marks that the project is ready for clinical evaluation.

A [demonstration video](#el-método-en-funcionamiento) shows the method running in a desktop application. The application is closed and is not distributed here; the method and its code remain open in this repository.

**The next challenge is clinical validation.**

Public datasets have made it possible to investigate technical reproducibility, but they cannot establish how closely the MRI-based estimate corresponds to the Cobb angle measured on standing spinal radiographs.

We are therefore seeking collaboration with hospitals, radiology departments, spine specialists and medical imaging research groups interested in retrospective studies involving paired lumbar MRI and standing radiographs.

The project offers an open, documented and reproducible research procedure that can run locally without a GPU.

**Interested in collaborating?**

Contact: [nossadiaz@gmail.com](mailto:nossadiaz@gmail.com)

Repository: [github.com/FabianND/cobb-rm-lumbar](https://github.com/FabianND/cobb-rm-lumbar)

Full research progress: [GitHub Releases](https://github.com/FabianND/cobb-rm-lumbar/releases)

*Research only. Not intended for clinical diagnosis or patient management.*
