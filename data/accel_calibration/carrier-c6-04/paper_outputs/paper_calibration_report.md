# Accelerometer Calibration & Drop-Test Validation Report (carrier-c6-04)

## 1. Static 6-Position Calibration (IEEE Std 1293)

| Axis | Bias (g) | Scale Factor |
| :---: | :---: | :---: |
| X | +0.03507 | 1.00527 |
| Y | -0.02097 | 1.00610 |
| Z | +0.04127 | 1.01831 |

- **Raw 1 g RMSE**: `0.03585 g` (35.85 mg)
- **Calibrated 1 g RMSE**: `0.00128 g` (1.28 mg, **96.4% reduction**)

## 2. Dynamic Drop-Test Validation (ASTM D5276 / ISO 2248)

| Height (cm) | N | Peak G (Mean ± SD) | CV (%) | t_fall Meas / Ref (ms) | ΔV Meas / Ref (m/s) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 5 | 6 | 3.54 ± 0.60 | 16.9% | 75.4 / 101.0 | 0.89 / 0.99 |
| 10 | 8 | 10.73 ± 0.61 | 5.7% | 147.5 / 142.8 | 1.78 / 1.40 |
| 15 | 6 | 12.92 ± 0.86 | 6.7% | 167.1 / 174.9 | 1.98 / 1.72 |
| 20 | 4 | 15.09 ± 0.62 | 4.1% | 183.7 / 202.0 | 2.24 / 1.98 |

- **Peak G vs √h Fit**: $R^2 = 0.9492$
- **Free-Fall Time Accuracy**: MAPE = `10.81%`, $R^2 = 0.7233$
- **Impulse-Momentum ΔV Accuracy**: MAPE = `19.53%`, $R^2 = 0.2498$
- **Mean Repeatability (CV%)**: `8.34%`