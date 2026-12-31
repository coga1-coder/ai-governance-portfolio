# Fulfillment Shield — Industrial Cybersecurity, AI & Operational Safety Assurance
**v2.0 evidence extension · Independent, AI-assisted applied research · 31 December 2026**

**Decision: portfolio-ready, production HOLD.** This extension uses external recorded physical laboratory telemetry and a dated real-world cybersecurity vulnerability catalog. It does not claim a customer deployment, company access, professional audit, or production acceptance. The existing v1.1 simulated facility and its test evidence remain unchanged.

## Evidence in action

| Workstream | Verified observation | Decision |
|---|---|---|
| Physical telemetry | 35 SKAB source CSVs: 34 fault experiments and one normal trace; 37,401 evaluation observations; eight measured channels | Real recorded lab telemetry, not an active plant or cyberattack dataset |
| Global detector | 5,299 training and 3,534 calibration observations; isolation forest compared with robust-z baseline | Both failed the prespecified acceptance gate |
| Commissioning follow-up | 33 eligible experiments, 26,721 scoring observations; one rejected for unverified healthy prefix | Exploratory; failure retained |
| Cyber risk | All 1,882 records in pinned CISA KEV snapshot processed; five exact-vendor candidate records routed for inventory review | No actual vulnerable assets established |
| Cyber–HSE case | TRITON documented industrial safety-system incident; preventive control recommendations and evidence requirements | Public-source case analysis, no historical internal evidence or attack recreation |

Explore the [interactive offline replay and evidence dashboard](dashboard.html) (download and open locally; browser acceptance remains pending), [benchmark](evidence/benchmark.json), [experiment results](evidence/experiment_metrics.csv), [commissioning follow-up](evidence/commissioning.json), [KEV triage](evidence/kev_watchlist.csv), [incident and safety case](incident_safety_case.md), and [risk/control decision register](risk_control_register.csv).

## Measured performance — not marketing claims

| Model / evaluation | Point recall | False-positive rate | Precision | Events detected | Gate |
|---|---:|---:|---:|---:|---|
| Global robust-z, all 34 runs | 96.96% | 88.36% | 37.08% | 34/34 | FAIL |
| Global isolation forest, all 34 runs | 73.80% | 73.25% | 35.11% | 34/34 | FAIL |
| Healthy-prefix commissioning, exploratory 33 runs | 66.18% | 20.89% | 74.10% | 30/33 eligible; 30/34 overall | FAIL |

The global models calibrate to about 1% false-positive samples on the normal calibration segment but do not transport to all experimental operating modes. The commissioning follow-up reduced the false-positive rate on a different, conditional evaluation population; the figures are **not a like-for-like independent improvement claim**. All three fail the illustrative 80% recall, 5% FPR, and 90% event coverage gate (commissioning event coverage includes the rejected run). These are project evaluation thresholds, not plant safety requirements.

## Method and safeguards

- Source manifest records exact immutable source commits, Git blob IDs, byte lengths and SHA-256 hashes; all 36 files were verified before execution. No raw source dataset is redistributed.
- Fit and calibration use only a chronologically ordered normal trace before the earliest labeled experiment. Exclude 572 later normal observations to avoid overlap. Labels are used only for evaluation; no evaluation labels are passed into either global detector.
- For the follow-up, first 200 confirmed-normal records fit a local robust baseline and next 100 calibrate. A fixed 99th-percentile threshold and causal three-sample persistence are used. One experiment's prefix is not healthy, so all 780 records are rejected. The follow-up is retrospective and is not a fresh independent test.
- Test experiments overlap in time (718 repeated timestamp observations); 1,993 within-file intervals differ from one second. Report observation counts, not independent samples. No fabricated values, resampling, imputation, or live device commands. The sample-based metrics differ from the project's official leaderboard protocol.
- An anomaly is not proof of a cyberattack, a safety incident, or a root cause. A model cannot authorize shutdown, restart, or overrides.
- CISA KEV triage is an exact vendor-name watchlist, not comprehensive OT classification. Candidate entries are not confirmed exposures or a supplier audit. Vendor identity and product/version would need to be matched against an authorized asset inventory.
- HAI physical/HIL cybersecurity dataset was researched, but its compressed source exceeded the available connector's transport capability. **No HAI data or attack-detection metric is claimed.** A future independent evaluation should use authenticated, accurately labeled OT security telemetry under permission.

## Reproduction

Python 3.12 recommended. On your computer, create a clean virtual environment and run:
```sh
python -m pip install -r requirements.txt
python fetch_sources.py --data ./local_sources
python validate.py --data ./local_sources
python commissioning.py --data ./local_sources
python -m unittest discover -s tests -v
python build_dashboard.py
```
Source fetching is optional if you already obtained the exact files. All source bytes are verified; the validator needs no network. `local_sources/` must stay out of Git. The archived evaluation uses recorded observations, not simulated sensor values or real-time service connections. See the [source register](sources.md), [test output](evidence/test_output.txt), and [reproducibility check](evidence/reproducibility.json).

## Release decision

Portfolio release: permitted as a documented retrospective independent project with reproducible results, including failure. Production: **HOLD** until an independent attack-telemetry evaluation, site-authorized validation, operating-mode commissioning, approved safety risk assessment, and independent review establish fitness. AI remains advisory only.
