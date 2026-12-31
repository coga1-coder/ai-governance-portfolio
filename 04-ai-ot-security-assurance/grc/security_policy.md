# Information security, AI and OT governance policy
**Document:** GRC-02 | proposed draft | approval: not granted | review proposed annually and on material change
 
**Scope:** fictional site and telemetry/HSE workflows only. These controls are proposed organizational requirements; only specifically linked tests establish lab behavior. This document is not a workplace operating or emergency procedure.
 
| ID | Policy requirement | Owner | Verification before real use |
|---|---|---|---|
| P01 | Maintain asset ownership, classification and authorized inventory; reconcile changes before approval. | OT engineering | Physical inventory and approved diagrams |
| P02 | Use least privilege, individually authenticated identities, limited service roles, appropriate MFA and periodic access review. Never infer identity from telemetry fields. | Security engineering | Identity configuration, entitlement review, revocation test |
| P03 | Keep AI read-only; physically and logically separate analytical access from safety/control functions; no direct command or bypass path. | OT engineering / HSE | Qualified safety review and validated isolation |
| P04 | Minimize data collection, restrict exports, define retention/deletion and secure data in transit and at rest. | Privacy / security | Approved data flow, retention schedule and access/crypto evidence |
| P05 | Validate data and model integrity, provenance and authorized profile. Review performance/drift, explicitly approve changes and suspend unsupported classifications. | AI assurance | Independent representative evaluation, model and configuration provenance |
| P06 | Record relevant security decisions and protect audit records from alteration and unauthorized access; review evidence and recovery regularly. | SOC | Independent log anchor, retention and secure restore test |
| P07 | Review and escalate incidents using designated contacts; preserve evidence, protect privacy and coordinate qualified OT/HSE authorities. | SOC / HSE | Incident tabletop and verified communications |
| P08 | Maintain risk ownership, risk treatment and supplier diligence; review exceptions with expiry and documented acceptance authority. | GRC / procurement | Approved risk and vendor records |
| P09 | Maintain tested continuity and recovery plans; validate operational dependency, recovery and safety independently before any return to service. | Operations / OT / HSE | Signed site exercise, verified RTO/RPO and authorized release |
| P10 | Provide role-appropriate security/AI/HSE education and protected worker reporting; review corrective actions separately from creation, with worker participation. | HSE / GRC | Training completion and independent closure evidence |
 
Exceptions require scope, risk, compensating controls, owner, expiry and formal decision. No exception can grant an AI actuator path or bypass required safety clearance. Record suspected violation through a designated channel; do not experiment on live systems. All policy requirements remain proposed unless independently implemented and verified.
