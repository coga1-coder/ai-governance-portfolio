# Model card | Synthetic telemetry classifier v1.1

**Intended use:** prioritize unusual telemetry for human review. No actuation, physical safety diagnosis, live monitoring or clearance. Version 1.1 uses batch L2 logistic regression with explicit fixed normal and commissioned-shift reference profiles. Scores are not calibrated probabilities.

## Data and calibration
All records are fictional. Six numeric features (event rate, retry percentage, auth failures, jitter, CPU and missing percentage). The fixed shift correction subtracts the mean difference estimated from two separate 1,200-record normal-only synthetic reference cohorts, not from test labels, test batches or a user-provided profile field. Normal reference means/scales and shifted reference means/scales are saved with the model. Training: 1,200 normal-regime + 1,200 corrected shifted-regime records. Validation: 2,000 normal + 2,000 shifted. Final test: 4,000 normal + 4,000 shifted; 30% anomalies in each, disjoint seeds. 16,800 total rows including references; no actual incidents.

Profile selection is trusted lab configuration, not an event field; shifted selection requires explicit simulated approval and at least 200 separate reference observations. A center change greater than 0.35 reference SD or scale ratio outside 0.65–1.5 rejects that profile. These are illustrative criteria, not validated drift limits. Default normal profile represents the precommissioned baseline. No automatic drift detection is claimed for individual default-mode events, normal-reference provenance is not authenticated, and matching the reference is not proof of normal conditions. No auto-retraining or auto-switching. Wrong/unapproved/unsupported profile blocks ML triage, without suppressing independent HSE reporting.

## Tuning history — transparent iteration
1. v1.0: original normal holdout recall 82.8%, shifted FPR 24.8%; failed stress gate. The original release is retained.
2. First v1.1 candidate: separate reference normalization, mixed-regime training, threshold 0.60 from old validation only. New evaluation normal recall 79.0% failed the 80% gate; shifted FPR 8.4%. Metrics retained in evidence/candidate1_metrics.json. These evaluation seeds were retired, not used to train.
3. Second validation: fresh seed pair 3271/3272; attempted 90% minimum recall at 15% maximum FPR, but no threshold met both. Selected threshold maximizing worst-regime recall under tighter 15% FPR cap and unchanged minimum 80% recall, then worst-regime F1 as tie break. Threshold 0.47. Final evaluation seeds 3811/3932 were not consulted for selection. The 90% stretch objective is not a demonstrated pass.

| Method / fresh test | TP | FP | TN | FN | Recall | FPR | Precision |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normal holdout | 1043 | 345 | 2455 | 157 | 86.9% | 12.3% | 75.1% |
| Shift with fixed profile | 1076 | 363 | 2437 | 124 | 89.7% | 13.0% | 74.8% |
| Shift without correction (same model, same rows, same threshold) | 1182 | 1187 | 1613 | 18 | 98.5% | 42.4% | 49.9% |

Recall = TP/(TP+FN), FPR = FP/(FP+TN). False negatives persist. Both final synthetic cohorts reach the unchanged 80% minimum recall and 20% maximum FPR; shifted recall is additionally required now. Compared to no normalization on the same shifted test, profile correction reduced false positives while also decreasing recall. No comparison of performance across v1.0 and v1.1 different holdout distributions is controlled. **Production HOLD remains mandatory**, because representative data, authenticated inputs, qualified OT/HSE review, and independently approved safety/security criteria are absent. Fresh Monte Carlo checks use the same synthetic generator; they are not external validation. Low anomaly prevalence can reduce precision and produce excessive alert workload. Monitor label quality, calibration, confidence intervals, alert volume, subgroup/device outcomes and unknown shifts with qualified human review prior to any deployment. No model score can invalidate a reported hazard.
