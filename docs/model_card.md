# Model card

## Purpose
Warn an operations team, two hours before departure, that a flight may leave 15 minutes late or more.

## Data
US domestic flights, November 2025 to October 2026 (Bureau of Transportation Statistics).
Training: November to June. Validation: July and August. Test: September and October, opened once.

## Results on the test months
| | Average error | PR-AUC | Precision | Recall |
| --- | --- | --- | --- | --- |
| Always zero | 13.21 min | 0.202 | - | - |
| Simple rule | 11.05 min | 0.499 | 0.906 | 0.263 |
| LightGBM | 10.16 min | 0.683 | 0.816 | 0.431 |

![Calibration](calibration_test.png)

## Limits
- It covers 95.6% of completed flights. Broken aircraft chains and impossible stops are excluded.
- The data shows the aircraft that really flew, not the one planned two hours before.
- It does not know the weather forecast, the crews or the passengers.
- It has only been tested over two calm months (September and October); we therefore do not know how it performs during winter storms.