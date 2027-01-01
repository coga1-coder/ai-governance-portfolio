# AI Governance Portfolio

Independent, AI-assisted portfolio covering AI governance, cybersecurity, operational technology (OT), privacy, HSE and enterprise GRC. Five project tracks, including Fulfillment Shield, Boundary AI Security Engineering and AgentSentinel. Updated January 1, 2027.

## Projects at a glance

| Project | Key deliverables | Deployment recommendation |
|---|---|---|
| [06 — AgentSentinel: enterprise agentic AI GRC](06-agentsentinel-ai-grc/) | AWS AgentCore public-document vendor assessment, agent inventory, least-privilege policy lab, risk register and executive assurance brief | Local synthetic policy tests pass; production HOLD pending customer evidence |
| [05 — Boundary: AI security engineering & assurance](05-boundary-ai-security/) | Trained prompt-risk classifier, real public benchmark evaluation, authenticated HTTP gateway, independent authorization, local LLM adapter and browser/LLM CI checks | Portfolio lab; production HOLD; see Actions for browser/model evidence |
| [04 — Fulfillment Shield: AI, IT/OT cybersecurity, HSE & GRC](04-ai-ot-security-assurance/) | Recorded physical testbed benchmark, actual CISA KEV triage, public industrial incident assurance case, simulation controls and GRC program | HOLD — recorded-data acceptance thresholds not met; independent review pending |
| [01 — AI privacy and data training](01-playstation-privacy/) | Public-document PlayStation privacy review, 7-risk register, draft DPIA, consent-control prototype | HOLD pending operational evidence, legal review and validated safeguards |
| [02 — Hiring AI governance and fairness readiness](02-hiring-ai/) | Fictional screening scenario, 6-risk register, 200-record synthetic fairness analysis, proposed approval gates | HOLD pending independent review, job-validity and production controls |

## 06 — AgentSentinel: enterprise agentic AI governance & security assurance

[Start here](06-agentsentinel-ai-grc/README.md) · [Executive brief](06-agentsentinel-ai-grc/BOARD_BRIEF.md) · [Vendor diligence](06-agentsentinel-ai-grc/vendor_assessment.csv) · [Executed test evidence](06-agentsentinel-ai-grc/evidence/validation.json).

Document-based AWS Bedrock AgentCore vendor assessment with six agent inventory entries (one existing portfolio lab and five proposed workloads), 12 mandatory vendor/customer evidence gates and 10 scenario risks. Executed 25 unit tests and 4,032 synthetic authorization cases with zero mismatches against the expected-grant oracle. Local policy reference only; no AWS deployment. Production HOLD.

## 05 — Boundary: AI security engineering & assurance

[Start here](05-boundary-ai-security/README.md) · [Test evidence](05-boundary-ai-security/evidence/RELEASE_CHECK.md) · [Industry security references](05-boundary-ai-security/COMPANY_SECURITY_REFERENCE.md) · [CI validation](https://github.com/coga1-coder/ai-governance-portfolio/actions).

Trained and evaluated a prompt-risk classifier on 5,441 public benchmark examples, then evaluated 1,346 human-generated Tensor Trust game cases and replayed 1,346 requests against the actual localhost HTTP service using fixed test proposals; no unauthorized successes or restricted-document exposures. The detector is advisory and its misses are documented. The separate policy enforces authorization independently. Live LLM and browser CI results must be verified against the actual run.

## 04 — Fulfillment Shield: AI, IT/OT cybersecurity, HSE & GRC

**v2.0 — recorded industrial evidence:** [Start here](04-ai-ot-security-assurance/real-evidence/README.md) · [Recorded-data dashboard](04-ai-ot-security-assurance/real-evidence/dashboard.html) (download and open locally) · [Validation report](04-ai-ot-security-assurance/real-evidence/evidence/benchmark.json). Evaluated 37,401 recorded observations across 34 physical-fault experiments; screened 1,882 CISA known-exploited vulnerability records and produced five vendor watchlist candidates. The models did not meet the illustrative acceptance thresholds. This is reproducible retrospective validation, not a site deployment or proof of cyberattack detection. All findings, including model failures, are retained.

**v1.1 — baseline simulation:** An independent, AI-assisted technical assurance and GRC lab for a fictional automated fulfillment facility. Translates cybersecurity, AI risk and workplace safety requirements into executable simulated controls, an evidence-backed assurance decision and a prioritized treatment plan.

- [Project overview and architecture](04-ai-ot-security-assurance/README.md)
- [Enterprise GRC program](04-ai-ot-security-assurance/grc/README.md) · [NIST CSF 2.0 gap profile](04-ai-ot-security-assurance/grc/nist_csf_profile.csv) · [Security policy](04-ai-ot-security-assurance/grc/security_policy.md)
- [Vendor due diligence](04-ai-ot-security-assurance/grc/vendor_due_diligence.md) · [Risk treatment plan (POA&M)](04-ai-ot-security-assurance/grc/poam.csv)
- [Technical verification report](04-ai-ot-security-assurance/grc/v1_1_validation_report.md) · [Offline dashboard](04-ai-ot-security-assurance/dashboard.html) (download and open locally)

**v1.1 synthetic results:** 66 unit tests, 45/45 scenario fixtures, 141 GRC consistency checks and 40/40 repeated synthetic cohorts (40,000 observations). Under the tested distribution shift, the commissioned profile reduced false-positive rate from 42.4% to 13.0% with 89.7% recall. These are offline synthetic results; real browser acceptance and independent review are pending. Production remains on HOLD. No affiliation with FedEx or any real facility.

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

Independent portfolio work, produced with AI assistance; no affiliation with Sony or any employer. The public-document review is time-scoped to the cited evidence and is not a determination of noncompliance. The projects are independent portfolio exercises; the v2.0 extension evaluates recorded physical testbed faults and actual public cyber risk evidence. None includes a deployed system, signed approvals, or an ISO certification. The author should personally review the sources, rerun the tests, understand the assumptions, and be able to explain or adapt the analyses before presenting the portfolio in an interview.
