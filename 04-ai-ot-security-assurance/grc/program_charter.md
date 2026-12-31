# Cybersecurity program charter
**Document:** GRC-01 | proposed version 1.0 | scenario owner: executive sponsor | approval: NOT GRANTED
 
## Organization and risk context
Fulfillment Shield is a fictional automated distribution operator with one site, warehouse workflows, operational technology (OT), a mediated telemetry collector, analytics and a worker reporting workflow. The critical objectives are safe operations, continuity, trustworthy alerting and accountable handling of records. No real company size, revenue or workers are assumed. The program covers the eight virtual inventory assets, the offline application, supporting synthetic datasets, proposed governance processes and one fictional candidate vendor. Real enterprise/cloud services, PLC commands, safety instrumented functions and legal determinations are excluded. The diagram in [architecture](../docs/architecture.md) is a conceptual data path, not a network configuration.
 
## Accountability
| Role | Accountable for | Required independent challenge |
|---|---|---|
| Executive sponsor | Risk appetite, resources, any real deployment decision | Governance committee + HSE/OT and security approvals |
| GRC lead | Risk register, profile, policy cadence, evidence collection | Control owner confirms implementation; reviewer assesses evidence |
| OT engineering | Inventory, written boundary design, approved changes | Security engineering and competent safety reviewer |
| Security operations | Triage, logging, identity control evidence | OT/HSE review when operational or safety impact possible |
| AI assurance | Model card, data provenance, threshold validation and limits | Separate model risk reviewer |
| HSE lead | Hazard consultation and safety/environment review | Qualified site personnel, worker participation |
| Operations owner | Recovery objectives, corrective action ownership | Independent verifier; HSE/OT approval |
| Procurement / privacy | Supplier evidence, contract, retention and exit | Security, legal/privacy and OT reviewers |
 
Example decision rights (proposed): GRC records; control owners perform; independent reviewers challenge; executives accept residual risk within delegated authority. Safety/environmental clearance cannot be granted by an AI tool or by a risk acceptance waiver. Stop/escalate any proposed real control change to qualified site owners.
 
## Risk method
Likelihood and impact range from 1 to 5 (rare to frequent, negligible to severe). Multiply to prioritize; 1–4 low, 5–9 moderate, 10–14 high, 15–25 critical. The matrix is illustrative, not incident frequency data; use highest material impact across safety, privacy, operations and security. The technical register's inherent scores are preserved. In the supplement, residual values remain **not assessed** because actual controls are unverified. Owners document treatment, dependencies and evidence before proposing residual scores. Critical/high risk must be escalated; no real operational risk accepted here. Review on major system, data or supplier change and proposed monthly.
 
## Reporting
Track open critical/high risks, overdue actions, authenticated-control evidence, model metrics by approved regime, alert volume and documented review status. Never substitute lab pass rates for organizational compliance. See [POA&M](poam.csv).
