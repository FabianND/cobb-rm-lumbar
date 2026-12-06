# Method v1: lumbar coronal angle on sagittal MRI

**Version:** 1.0 · **Project:** cobb-rm-lumbar · **Author:** Edwar Fabian Nossa Díaz

This document specifies the method so that it can be implemented without consulting the project's analysis notebooks. The version described here will be frozen and registered on OSF, together with its SHA-256 hash, before it is compared with any reference measurement. Therefore, only the procedures and decisions explicitly described in this document are part of the method. These decisions are based on the results of notebooks 07 to 14, obtained without a clinical reference; they should be understood as design decisions and not as evidence of the method's accuracy.

This English text is a translation of the Spanish document `docs/metodo_v1.md`. If the two versions differ, the Spanish one prevails.

## 1. What it measures and what for

The method estimates a **supine lumbar coronal angle from a routine sagittal lumbar MRI**. This measure is not equivalent to the radiographic Cobb angle, which is obtained on a radiograph with the patient standing and, therefore, in a different position. The two values should not be considered interchangeable. The method is intended exclusively for research; its planned application is a study comparing it with the radiographic Cobb angle measured by specialists. It is not validated for diagnosis or to guide clinical decisions. The target population consists of adults.

## 2. Inputs

The method requires a sagittal T1 series, which is considered the primary sequence, and, when available, a sagittal T2 series from the same study, which is used as a repetition. Both are read from the DICOM files and keep the geometric information defined in their headers: spacing, origin and direction matrix. Series selection and conversion to NIfTI follow the procedure established in notebook 08 of the repository.

## 3. Segmentation

Each series is processed with TotalSpineSeg. The outputs generated in its second step (`step2_output`) are used for the computation.

| Component | Frozen version |
|-|-|
| `totalspineseg` | 20261119 (PyPI) |
| Weights | release `r20260730`; SHA-256 of `Dataset101_TotalSpineSeg_step1_r20260730.zip`: 781f81e8c94feccd3cef17d819ba5c293b506e9b1f2b106fc5e31b9dd85887b0; of `Dataset102_TotalSpineSeg_step2_r20260730.zip`: 494c640ab8cb25475bd0fc4338c0931d37079af9dd19403879335c3908c06b46 |
| `nnunetv2` | 2.6.2 |
| `kornia` | 0.8.2 |

TotalSpineSeg is installed in a separate environment and can run on either GPU or CPU. When CPU is used, the `--no-stalling` option is enabled and execution is limited to a single process, because stalls were observed without this configuration in the tests of notebook 13. In that same notebook, versions 20261119 and 20260807 (the latter used in the earlier notebooks) were compared, and the differences between the angles obtained were below 0.04°. Consequently, for the project's analyses, measurements produced with both versions are considered equivalent.

## 4. Discs that form the angle

The computation considers only the lumbar discs identified by the TotalSpineSeg labels: 91 (T12-L1), 92 to 95 (L1-L2 to L4-L5), 96 (L5-L6, when there is a sixth lumbar vertebra) and 100 (the last lumbar disc, in contact with the sacrum). Thoracic and cervical discs included in the field of view are discarded.

Any lumbar disc whose mask reaches the **cranial edge** of the image, defined as the last plane in the cranial direction, is excluded. This exclusion follows from the results of notebook 13, in which the faces of discs in contact with the cranial edge showed roughly twice the error of the others. When this rule is applied, the study is flagged to indicate the exclusion. Although this situation was infrequent in the datasets analysed (between one in 400 and one in 4,000 series, depending on the dataset; notebook 14), it is kept as a safeguard. Contact with a lateral edge, in contrast, leads neither to exclusion nor to a quality flag, because in notebook 13 it was not associated with lower repeatability.

The mask is renumbered according to the SPIDER convention: discs 201, 202, …, ordered from caudal to cranial by the height of their centroid. The `traducir_a_spider` function of the `cobb_rm_lumbar` module is used for this. The correspondence with the original anatomical name is kept from the label assigned by TotalSpineSeg.

## 5. Plane of each disc face

The superior and inferior faces of each disc are computed with `compute-Cobb-angle.py`, from the DIAGNijmegen/cobb-angle-algorithm repository, frozen at commit `72c712f31e1f3069aef77b98b20af448bbc5615a` (SHA-256 of the file: `4b6de7ca4f12b134dfb9fc6b373768a4a3b9a8763d66238b5798c7eaa7c89849`). Its Tiger dependency is also frozen at commit `4c63f6d58ed3f8e7a0cec04b0352949f7b512919`. The code includes two modifications with respect to the original, both intended to adapt or speed up its execution without changing the result: the adaptation to NumPy 2, which uses the real part of the eigenvalues and eigenvectors, and the computation of *marching cubes* within the bounding box of each disc, enlarged by a one-voxel margin, instead of processing the whole volume. Both modifications are in `cobb_rm_lumbar.planos.codigo_del_script(version="caja")`; the resulting code has the hash `4684cde2df797ff87a76b7b6ba5087d111f7875d99c245c53b158bf179522adc`. For each face, its unit normal vector **n** = (nx, ny, nz) is used, expressed in the script's coordinate system: x lateral, y anteroposterior and z craniocaudal.

## 6. Coronal inclination of each face

The primary formula is the **projected lateral axis**:

inclination = arctan( nx·nz / (1 − nx²) )

This expression corresponds to the inclination of the line joining the lateral ends of the face when seen in frontal projection (notebook 12). In addition to this primary estimate, two secondary measures are computed for comparison: `arctan(nx/nz)`, which corresponds to the formula of the published method, and `arcsin(nx)`. All three expressions are implemented in `cobb_rm_lumbar.formulas`.

## 7. Angle

The rule described by van der Graaf *et al.* (2024) is applied to the lumbar discs that remain after the exclusions. For each pair of discs, where *a* is the caudal disc of the pair and *b* the cranial one, the absolute value of the difference between the inclination of the inferior face of *b* and the inclination of the superior face of *a* is computed. The angle of the series is the largest value obtained among all pairs. If two or more pairs reach the same maximum, the first one in caudal-to-cranial order is selected. This rule is implemented in `cobb_rm_lumbar.regla.regla_articulo`. When fewer than two discs are available, the series is classified as **not measurable**.

The following results are recorded for each series:

- the angle computed with the primary formula and with each of the two secondary formulas;
- the **signed value**, defined as the inclination of the face of the cranial disc minus the inclination of the face of the caudal disc of the selected pair. A negative value indicates a convexity towards the patient's left. This convention was checked with synthetic spines (notebook 10), a mirror test and the analysis of foraminal stenosis in RSNA (notebook 13);
- the selected pair of discs, identified by their anatomical names;
- the **set of near-maximal pairs**, formed by the pairs whose angle is within T(A) degrees of the maximum. The threshold is defined as T(A) = 1.96·√(π/2)·(b0 + b1·A), where A is the measured angle and b0 and b1 are the constants specified in section 8. Since the pair that produces the maximum can change between sequences, this set represents the uncertainty about the anatomical location of the curve more informatively than a single pair (notebook 12).

## 8. Uncertainty of each measurement

Each angle comes with an uncertainty interval obtained by simulation. The procedure uses the constants fixed in the table of this section and is applied to the inclinations of the faces of the discs included in the computation:

1. An error term of the form c·σ(level)·z is added to the inclination of each face of each included disc. In this expression, σ(level) depends on the anatomical level, *c* is the multiplier for the type of interval being computed and *z* is a random variable with a Student's t distribution with ν degrees of freedom, rescaled to unit variance by the factor √((ν − 2)/ν).
2. The correlation ρ between the two faces of a disc is incorporated. From two independent values, z₁ and z₂, z₁ is assigned to the superior face and ρ·z₁ + √(1 − ρ²)·z₂ to the inferior face.
3. A correlation φ is also introduced between the errors of the same face in consecutive discs, ordered from caudal to cranial among the included discs. The error of disc *j* is generated as φ·(error of disc *j* − 1) + √(1 − φ²)·(independent error of disc *j*). This operation is applied separately to the superior and to the inferior faces, and it preserves the variance of the errors.
4. The angle-selection rule described in section 7 is applied to the inclinations perturbed by the error. This process is repeated 2,000 times to obtain a simulated distribution of angles.
5. The median of the distribution is subtracted from each of the 2,000 simulated angles. This keeps the spread of the results and removes the shift that noise introduces when the maximum is selected.
6. The 2.5th and 97.5th percentiles of the deviations from the median are computed. These percentiles are adjusted by the magnitude factor f(A) = max(b0 + b1·A, 0.05) / max(b0 + b1·A_ref, 0.05), where A is the measured angle, and added to the observed angle to obtain the limits of the interval. The lower limit is restricted to a minimum of 0°.

The multiplier *c* depends on the presence of fat suppression, described in section 9. Each series is assigned a factor *g*: it equals 1 when there is no suppression and *k* when there is. If the signal does not allow the suppression status to be determined, the series is treated as if it had no suppression. Three types of interval are computed according to the value of *c*. When *c = g*, the **measurement interval** of the series itself is obtained. When *c = √(g² + 1)*, the **repetition interval** expected against another sequence without suppression is obtained. Finally, when *c = √(g² + k²)*, the repetition interval against another sequence with fat suppression is estimated.

To interpret the results against the 10° threshold, each measurement is assigned to one of three categories. It is classified as **above** when the lower limit of the measurement interval is 10° or more; **below** when the upper limit is less than 10°; and as **undecided** when the interval includes the threshold.

| Constant | Meaning | Value |
|-|-|-|
| σ(level) | Error of one face in a measurement without fat suppression, by level | T12-L1 0.4368°; L1-L2 0.4111°; L2-L3 0.4371°; L3-L4 0.4284°; L4-L5 0.4224°; L5-L6 0.4074°; L5-S 0.3264° |
| ρ | Correlation between the errors of the two faces of a disc | 0.55 |
| φ | Correlation of the error of the same face between consecutive discs | 0.1905 |
| ν | Degrees of freedom of the error distribution | 5.862 |
| b0, b1 | Line of the expected absolute T1–T2 difference as a function of the angle magnitude | b0 = 0.4249°; b1 = 0.01599 |
| A_ref | Reference angle of the magnitude factor | 6° |
| k | Error factor of a sequence with suppressed fat | 1.7759 |

The constants were estimated in notebook 14 from T1–T2 series pairs of 1,801 studies from Mendeley (490) and RSNA (1,311) whose T2 sequence has no fat suppression. The factor *k* was additionally estimated by comparison with the 678 studies whose T2 does have suppression. The estimation procedures were as follows. For each level, σ(level) is the standard deviation of the per-face T1–T2 differences, divided by √2 and multiplied by √((n − 1)/χ²₀.₀₅;ₙ₋₁), the factor that brings it to the upper limit of its 95 % confidence interval. Since L5-L6 has fewer than 30 faces, the value estimated with all levels together is used for that level. The constant ρ is the Pearson correlation between the differences of the two faces of a disc, while φ represents the correlation between the differences of the same face in consecutive discs. The degrees of freedom are computed as ν = 4 + 3/γ, where γ is the excess kurtosis of the level-standardized differences, after excluding the most extreme 0.5 % of values. The parameters b0 and b1 correspond to the least-squares line of |T2 − T1| as a function of the mean of the two angles, after excluding the 1 % of pairs with the largest differences. Finally, *k* is computed as √(2r − 1), where *r* is the ratio between the variance of the per-face differences in the studies with suppression and the corresponding variance in the studies without suppression, once each study's mean difference has been subtracted.

The combination of constants and simulation assumptions was selected among 236,196 configurations evaluated with five-fold cross-validation, applying a selection rule defined before the evaluation (notebook 14). Several configurations behaved equivalently; among those that reached a coverage compatible with the expected 95 % within random variability, the one producing the narrowest interval was chosen. In cross-validation, the repetition interval included the angle of the complementary sequence in 94.9 % of the Mendeley series without suppression, 95.2 % of RSNA without suppression and 94.8 % of RSNA with suppression. As an additional check, in SPIDER (a dataset not used to estimate the constants) the interval included the corresponding angle in 97.4 % of the series of 190 studies.

The interval quantifies the repeatability between two sequences belonging to the same study and processed with the same segmenter. It does not characterize the variability between different sessions or the agreement with the radiographic Cobb angle. These two properties require specific reference data and cannot be inferred from the T1–T2 comparison.

## 9. Quality flags

Quality flags accompany each result and are used to give context to its interpretation; none of them, on its own, determines the exclusion of a study. The only exclusion foreseen in the method is that of discs reaching the cranial edge of the image (section 4). The detection of fat suppression also has a quantitative role, since it determines the factor *g* used in the computation of the intervals (section 8).

| Flag | Definition |
|-|-|
| Disc excluded at the cranial edge | At least one lumbar disc was excluded for touching the cranial edge |
| Incomplete lumbar coverage | One of discs 91 to 95 or 100 is missing among the discs used |
| Sixth lumbar | Label 96 is present |
| Small disc | A disc used has fewer than 25 % of the voxels of the median disc of the mask |
| High sagittal inclination | A face of the chosen pair has a sagittal inclination, arctan(ny/nz), greater than 30° |
| Different numbering between T1 and T2 | The two sequences of the study do not assign the same anatomical name to the same discs |
| Fat suppression | In a T2 series, the ratio log10(95th percentile of the tissue more than 20 mm behind the canal / median of the canal) is below −0.091. T1 series are not flagged |

Fat suppression is identified from the renumbered mask (section 4), using the five sagittal slices centred on the mean lateral position of the canal (label 100). In each slice, the masks of the canal, vertebrae and discs are eroded by one voxel, without applying erosion along the lateral axis. The median intensity of the canal is computed on the eroded mask. The posterior tissue region comprises the voxels located more than 20 mm from the posterior border of the canal, measured posteriorly for each row in the craniocaudal direction and for each slice. Voxels whose intensity is below the 10th percentile of the values of the five slices, considered to correspond to air, are excluded from this region. If the canal or the posterior region contains fewer than 50 voxels, the signal is considered not measurable and the series remains unclassified. The −0.091 threshold was obtained with Otsu's method applied to the RSNA T2 sequences (notebook 13).

The presence of fat suppression is incorporated into the interval computation because, in the data analysed, sequences with suppression showed an error about 1.75 times larger and lower agreement with T1 (notebooks 13 and 14). With the available information, it is not possible to distinguish a STIR sequence from a T2 with chemical fat saturation.

## 10. What is reported per study

For each study, the versions of the segmenter and its dependencies (section 3) are recorded, as well as the version of the `cobb_rm_lumbar` module. For each series, the following are reported: the sequence used, the angle computed with the three formulas, the signed value, the selected pair of discs and the set of near-maximal pairs. The fat-suppression status, the measurement interval, the repetition interval against a sequence without suppression and, when applicable, against a sequence with suppression, the classification against the 10° threshold, the excluded discs and all quality flags are also reported. When the study has both sequences, T1 and T2, the primary result corresponds to T1.

## 11. Changes and versions

- **Update of TotalSpineSeg without changing the weights.** A new version may be adopted after repeating the comparison described in notebook 13 on the same 50 SPIDER series. If the angle differences remain of the order of those observed when segmentation is repeated with a single version, the procedure is still considered to be method v1 and only the version record needs to be updated.
- **Changes that define a new method.** Modifying the weights, the segmenter, the primary formula, the region analysed, the computation rule or the constants gives rise to a different method. Before it is applied to data with a reference measurement, its agreement must be evaluated again and it must be registered as a new version (v1.1 or v2).
- **Editorial changes.** Wording corrections that do not alter the computation are documented with their date, without changing the version number.

## 12. Reference implementation

The `cobb_rm_lumbar` module of the repository (`src/cobb_rm_lumbar/`, with its tests in `tests/`) implements the formulas, the angle-selection rule, the renumbering of the masks and the plane computation. The values of the constants defined in section 8 are fixed in notebook 14 and are also stored in the file `constantes_metodo_v1.json`, included among its results. The notebook applies the complete procedure to the Mendeley, RSNA and SPIDER datasets as a check that the written specification allows its implementation to be reproduced.

## References

- van der Graaf JW *et al.* Development and validation of AI-based automatic measurement of coronal Cobb angles in degenerative scoliosis using sagittal lumbar MRI. *European Radiology*. 2024;34(9):5748–5757. doi:10.1007/s00330-024-10616-8. Code: DIAGNijmegen/cobb-angle-algorithm.
- TotalSpineSeg: neuropoly/totalspineseg (LGPL-3.0).
- Preregistration of the analysis of notebook 10: doi:10.17605/OSF.IO/KP5DU.
