# Data audit - EMOTIC

## Split sizes
| index | images | persons | persons/image |
|---|---|---|---|
| train | 17077 | 23706 | 1.388 |
| val | 2088 | 3334 | 1.597 |
| test | 4389 | 7280 | 1.659 |

## Image overlap between splits (must be 0)
train&val: 383, train&test: 0, val&test: 0

## Annotators per person (0 = unknown)
| split | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 9 | 16 |
|---|---|---|---|---|---|---|---|---|---|
| train | 23706 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| val | 0 | 0 | 0 | 309 | 2967 | 3 | 6 | 48 | 1 |
| test | 0 | 857 | 6362 | 39 | 22 | 0 | 0 | 0 | 0 |

## Label source
| split | combined | single |
|---|---|---|
| train | 0 | 23706 |
| val | 3334 | 0 |
| test | 7280 | 0 |

> Protocol check: multi-annotator ambiguity strata (B-ann) need val/test persons with >= 2 annotators.

## Continuous labels (VAD)
| split | dim | n | min | max | mean | std |
|---|---|---|---|---|---|---|
| train | valence | 23347 | 1.000 | 10.000 | 6.022 | 1.382 |
| train | arousal | 23347 | 1.000 | 10.000 | 5.557 | 2.096 |
| train | dominance | 23347 | 1.000 | 10.000 | 6.569 | 1.858 |
| val | valence | 3334 | 1.000 | 9.000 | 6.066 | 1.027 |
| val | arousal | 3334 | 1.000 | 9.000 | 5.808 | 1.249 |
| val | dominance | 3334 | 2.000 | 9.000 | 6.123 | 0.917 |
| test | valence | 7280 | 1.000 | 10.000 | 5.825 | 1.197 |
| test | arousal | 7280 | 1.000 | 10.000 | 5.705 | 1.518 |
| test | dominance | 7280 | 2.000 | 10.000 | 6.373 | 1.240 |

## Category frequency (persons with the category)
| index | train | val | test |
|---|---|---|---|
| Affection | 1093 | 666 | 977 |
| Anger | 215 | 113 | 178 |
| Annoyance | 380 | 282 | 356 |
| Anticipation | 5393 | 2969 | 3424 |
| Aversion | 176 | 199 | 222 |
| Confidence | 4115 | 1896 | 3453 |
| Disapproval | 337 | 233 | 331 |
| Disconnection | 1543 | 847 | 1131 |
| Disquietment | 495 | 425 | 905 |
| Doubt/Confusion | 681 | 394 | 1057 |
| Embarrassment | 156 | 162 | 137 |
| Engagement | 13021 | 3148 | 5631 |
| Esteem | 880 | 712 | 993 |
| Excitement | 4445 | 1968 | 3490 |
| Fatigue | 548 | 237 | 430 |
| Fear | 183 | 170 | 233 |
| Happiness | 5754 | 2289 | 3491 |
| Pain | 192 | 164 | 143 |
| Peace | 1718 | 634 | 1064 |
| Pleasure | 2149 | 1128 | 2110 |
| Sadness | 424 | 181 | 389 |
| Sensitivity | 365 | 145 | 213 |
| Suffering | 271 | 156 | 255 |
| Surprise | 431 | 301 | 445 |
| Sympathy | 736 | 703 | 616 |
| Yearning | 672 | 405 | 471 |

Categories with < 50 test positives (excluded from calibration averages, protocol N_min): none

## Target boxes
| short side px (median) | short side < 32px | area fraction (median) |
|---|---|---|
| 169.000 | 0.002 | 0.160 |

## gender
| gender | n |
|---|---|
| Male | 22149 |
| Female | 12171 |

## age
| age | n |
|---|---|
| Adult | 27981 |
| Kid | 3204 |
| Teenager | 3135 |

## source_db
| source_db | n |
|---|---|
| mscoco | 20702 |
| framesdb | 10553 |
| emodb_small | 2417 |
| ade20k | 648 |

## Table validation
- 230 boxes extend outside the recorded image size
- 359 rows without valence
- 359 rows without arousal
- 359 rows without dominance
- 1 rows without any category

## Image files (spot check)
- sampled 300 images, found 300, missing 0
- image size mismatches (recorded vs real, (h, w)): 0

## Still to verify manually
- Which EMOTIC version this is (PAMI expected) and its licence / access terms.
- Exact annotation file and its field layout (`python -m ctxemo inspect-mat`).
- Whether VAD scale is 1-10 and whether val/test persons really have several annotators.