# AI Governance Portfolio

Two independent, AI-assisted portfolio case studies covering AI risk management, privacy, responsible AI, and assurance. Reviewed December 29, 2026.

## Projects at a glance

| Project | Key deliverables | Deployment recommendation |
|---|---|---|
| [01 — AI privacy and data training](01-playstation-privacy/) | Public-document PlayStation privacy review, 7-risk register, draft DPIA, consent-control prototype | HOLD pending operational evidence, legal review and validated safeguards |
| [02 — Hiring AI governance and fairness readiness](02-hiring-ai/) | Fictional screening scenario, 6-risk register, 200-record synthetic fairness analysis, proposed approval gates | HOLD pending independent review, job-validity and production controls |

## 01 — AI privacy and data training

**Question:** How could a platform govern the use of identifiable gameplay telemetry for optional AI training while preserving meaningful choices and reducing privacy risk?

- [Case study PDF](01-playstation-privacy/01_PlayStation_AI_Privacy_Case_Study.pdf)
- [Source and evidence register](01-playstation-privacy/evidence.md)
- [Risk register](01-playstation-privacy/risk_register.csv)
- [Draft DPIA](01-playstation-privacy/dpia_draft.md)
- [Offline consent prototype](03-assurance-addendum/Consent_Prototype_Offline.html) — download and open locally in your own browser; GitHub's file preview is not a live demo.
- [Browser acceptance checklist](03-assurance-addendum/Consent_Browser_Walkthrough.md) — 17 checks, all live browser checks NOT RUN.
- [Unit-test output](01-playstation-privacy/test_output.txt) and [mock-DOM test output](01-playstation-privacy/mock_dom_test_output.txt).

The prototype is a fictional design, not a Sony/PlayStation product or setting. There was no Sony internal access, verified data processing, or actual backend deployment.

## 02 — Hiring AI governance and fairness readiness

**Question:** How can a fictional employer assess the risks, proxy effects, and approval gates of an automated screening tool before adoption?

- [Case study PDF](02-hiring-ai/02_Hiring_AI_Governance_Case_Study.pdf)
- [Evidence and assumptions](02-hiring-ai/evidence.md)
- [Risk register](02-hiring-ai/risk_register.csv)
- [Proposed operating controls and monitoring plan](02-hiring-ai/operating_controls.md)
- [Python calculation script](02-hiring-ai/fairness_audit.py)
- [200 synthetic records](02-hiring-ai/synthetic_candidates.csv)
- [Fairness measurement results](02-hiring-ai/fairness_results.csv) and [test output](02-hiring-ai/test_output.txt)

The deliberately constructed toy screening rule produced a minimum intersectional impact ratio of 0.50; removing the artificial badge bonus yielded 1.00 by construction. This is a scenario calculation, not real-world evidence of fairness, an independent bias audit, job-related validity, or legal compliance. No real applicants, vendor, or hiring decisions were involved.

## Cross-project assurance

- [ISO/IEC 42001:2023 traceability PDF](03-assurance-addendum/ISO_42001_Traceability_Matrix.pdf) and [editable matrix](03-assurance-addendum/ISO_42001_Traceability_Matrix.md): 32 leaf clause references and 38 Annex A controls considered for each project (140 project-specific evaluations). This addendum supersedes the earlier conceptual ISO mapping.
- [Backup and reproducibility check](03-assurance-addendum/Portfolio_v2_Backup_Check.md): validation of existing Version 2 archive, calculations and files, not an independent conformity audit.

The projects also apply NIST AI RMF concepts; the privacy case references GDPR and the hiring exercise references NYC AEDT requirements. The mapping is a draft traceability and applicability exercise, not a formal Statement of Applicability or certification.

## Reproduce the tests

From the repository root, with Node.js and Python 3 installed (standard-library code; no additional packages needed):

```sh
node 01-playstation-privacy/test_consent.js
node 01-playstation-privacy/test_mock_dom.cjs
python 02-hiring-ai/fairness_audit.py
```

The Python command regenerates the three synthetic output files in place. The mock-DOM script tests simulated logic and wiring, not visual browser rendering. The manual browser checklist remains outstanding. A production age restriction needs authoritative backend enforcement rather than being contingent on saving a UI draft.

## Scope and limitations

Independent educational portfolio work, produced with AI assistance; no affiliation with Sony or any employer. The public-document review is time-scoped to the cited evidence and is not a determination of noncompliance. Both projects remain illustrative; neither includes a deployed system, signed approvals, or an ISO certification. The author should personally review the sources, rerun the tests, understand the assumptions, and be able to explain or adapt the analyses before presenting the portfolio in an interview.
