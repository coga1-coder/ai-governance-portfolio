# Fulfillment Shield
**AI, IT/OT Cybersecurity & HSE Assurance Lab**  
Independent, AI-assisted portfolio project · December 2026 · v2.0 real-evidence extension; technical v1.1 simulation preserved

## Start here — v2.0 recorded industrial evidence

**[Industrial Cybersecurity, AI & Operational Safety Assurance](real-evidence/README.md)** — 35 external physical-testbed files and a pinned CISA KEV snapshot verified; 37,401 recorded evaluation observations, 34 experiments, 1,882 vulnerability catalog records screened, 5 vendor candidates. Includes a [historical data replay](real-evidence/dashboard.html) (download and open locally), [measured model comparison](real-evidence/evidence/benchmark.json), and [real incident assurance case](real-evidence/incident_safety_case.md).

The global and exploratory commissioning models missed their acceptance thresholds; production remains **HOLD**. This extension uses recorded physical-fault evidence (not attack telemetry) and real public vulnerability and incident evidence. No production deployment or verified asset exposure. The v1.1 simulation below remains unchanged in scope; its results are synthetic.

## v1.1 — enterprise GRC capstone (simulation)
**Portfolio distribution: ready as an offline simulation after package verification. Independent professional review pending. Production deployment: HOLD.**
 
[Executive GRC brief & program index](grc/README.md) · [NIST CSF 2.0 profile (22 categories)](grc/nist_csf_profile.csv) · [Cybersecurity policy](grc/security_policy.md) · [Vendor diligence](grc/vendor_due_diligence.md) · [12-action POA&M](grc/poam.csv) · [Full technical validation report](grc/v1_1_validation_report.md)
 
The v1.1 simulation introduces a fictional organizational context, six supplemental risks (21 total across two registers), a 22-category profile, proposed policy, vendor review, treatment actions and a governance schedule. The original technical release is preserved, including its limits. The profile is category-level and uses a project-specific evidence scale, not a compliance grade or NIST tier. No vendor or organization has been assessed in real life.
 
## Executive decision: HOLD
A fictional automated fulfillment facility needs visibility into anomalous telemetry and workplace hazards without allowing AI to operate machinery or override human safety decisions. This offline lab implements a simple trained ML detector, a deny-by-default application policy, separate HSE reporting and corrective-action review gates, and verifiable evidence. It is not deployed at FedEx or any employer.

| Evidence | Observed result |
|---|---:|
| Synthetic asset inventory | 8 assets |
| ML datasets | 16,800 synthetic observations (2,400 reference / 2,400 train / 4,000 validation / 8,000 evaluation) |
| Held-out recall / false-positive rate | 86.9% / 12.3% |
| Shifted false-positive rate | 13.0% with commissioned profile; 42.4% uncorrected on same set |
| Simulated access cases | 27/27 matched expected outcomes; 23 denied |
| HSE report-routing cases | 12/12 |
| Corrective-action record review cases | 6/6 |
| Automated tests | 66 passed (including targeted v1.1 regressions) |
| Evidence restore integrity | 14 manifest-covered artifacts verified; deliberate modification detected |

**Recommendation:** keep AI review-only in this simulation; do not deploy. The final held-out normal and commissioned shifted cohorts meet the illustrative recall and FPR limits. This is conditional on a separately reviewed normal reference and correctly selected fixed profile, not generic drift immunity. Earlier v1.1 candidate missed the normal recall gate; that evidence is retained separately. Production remains unauthorized pending independent OT/HSE/security review.

## What this demonstrates
- **IT/OT security:** asset inventory, conceptual zones and conduits, role/operation/route allowlists, schema and freshness validation, no control path; canonical pinned policy/inventory validation with structured fail-closed denial.
- **AI assurance:** actual standard-library logistic regression, independent synthetic splits, baseline comparison, separate commissioning references, fixed profile correction and unsupported-drift denial, explicit acceptance criteria and model card.
- **HSE:** hazard and near-miss categorization, severity/likelihood prioritization, independent escalation without an AI override, corrective-action record review, human verification, environmental review and worker feedback.
- **GRC:** combined cyber/AI/HSE risk and control registers, evidence linkage, framework concepts, documented escalation and recovery testing.
- **Evidence:** minimized structured log, hash chain checked against recorded count/head, SHA-256 manifest and copy/restore checks. Local hashes detect tested changes but are not an externally anchored or immutable audit system.

## Explore
- [Offline assurance dashboard](dashboard.html) — download/open locally; GitHub file view is not a live HTML app.
- [Architecture and threat model](docs/architecture.md)
- [Model card and evaluation](docs/model_card.md)
- [Integrated risk register](docs/risk_register.csv)
- [Control and framework traceability](docs/control_traceability.csv)
- [HSE hazard and corrective action register](docs/hse_hazard_register.csv)
- [Incident triage and corrective action tabletop](docs/incident_response.md)
- [Certification skills and role mapping](docs/career_mapping.md)
- [Sources and boundaries](docs/sources.md)
- [Test evidence](evidence/test_output.txt) · [ML metrics](evidence/metrics.json) · [HSE routing](evidence/hse_scenario_results.json) · [Recovery result](evidence/recovery_check.json)

## Reproduce locally
Python 3.10+; no external packages, accounts, credentials, services, network calls, or OT hardware.
```bash
python lab.py run
python -m unittest discover -s tests -v
python lab.py verify
python build_dashboard.py
```
The run rewrites synthetic evidence; make a copy before comparing. Confirm the deployment HOLD and synthetic acceptance result; examine both cohorts. Open dashboard.html in a browser. On Windows use `py` if `python` is unavailable.

## v1.1 change and verification record
- [Model card](docs/model_card.md) contains the tuning history, limitations and new metrics.
- [Initial candidate metrics](evidence/candidate1_metrics.json) preserve the 79% held-out recall failure; this was not a final test pass.
- To reproduce additional independent checks from a fresh copy, run `python verify_release.py PATH_TO_RELEASE_ZIP` (the verifier itself creates a separate JSON report).

## v1.1 simulation boundaries
All scenarios, assets, people/roles and data are fictional. The policy is executable application logic, not authentication, actual network segmentation or physical safety logic. The ML model predicts synthetic data labels, not real failures, accidents or safety risk. HSE routing is a training example, not an emergency response procedure, legal compliance determination or permission to operate/restart machinery. Actual workplaces require qualified personnel, validated site controls, worker consultation, applicable legal review and competent authorization. No clinical, employee or real industrial data; no LLM or industrial protocol traffic; no attack on systems. Framework mappings are illustrative, not audits, certification, or proof of CompTIA competency. 
