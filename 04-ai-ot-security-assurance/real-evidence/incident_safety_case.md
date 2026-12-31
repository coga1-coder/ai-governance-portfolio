# Real incident assurance case: TRITON & industrial safety

## Established public evidence
CISA's AA22-083A and incident-response reporting from Mandiant document a 2017 energy-sector incident involving industrial safety systems. The case illustrates how a cyber compromise can affect machinery and the ability to reach a safe condition. Public reporting describes a process shutdown. These sources do not establish this project's access to the plant, current controls, actual injuries, or independent investigation results.

## Assurance question
Can a monitoring and governance program identify departures from expected process behavior, triage cyber evidence, and support qualified operators without transferring safety authority to an AI model?

| Risk pathway | Preventive assurance response | Required real-world evidence |
|---|---|---|
| Unauthorized changes to industrial safety systems | Separate protective systems and operational monitoring; controlled access and approved change management | Authorized architecture baseline, change logs, owner sign-off, independently validated safety design |
| Untrusted sensor data or operating-mode changes | Use provenance, time integrity, operating-state context, and separate commissioning; route uncertainty for human review | Timestamp validation, source identity, calibration record, independent anomaly validation |
| Excessive nuisance alarms | Review measured false alarms, alarm management and workload with operators; do not suppress independent alarms | Alarm log, operator feedback, workload study, approved acceptance criteria |
| Vulnerability discovery affecting industrial assets | Match actual inventory and versions; assess exposure, maintenance and safety impact before approved fixes | Authoritative inventory, vendor mitigation advice, compensating-control validation and change approval |
| Physical or environmental consequences from unsafe decisions | Conduct site-specific hazard assessments with workers and qualified OT/HSE personnel; enforce independent safety protections | Hazard study and qualified approval; emergency arrangements; independent proof of safety functions |

## Program decision
The SKAB benchmark establishes the behavior of two monitoring methods against physical sensor test data, **not an attack detector for TRITON**. It failed the stipulated false-positive limit, so a production monitoring gate remains closed. The CISA KEV watchlist establishes that relevant vendors have publicly documented known-exploited vulnerabilities, not that the SKAB testbed, a facility or any employer uses affected devices.

There is no real control deployment, authorized plant test, proof of safety integrity, company investigation, or incident recovery exercise. The next steps are approved asset inventory, a separate cyber-labeled benchmark, independent site hazard review and safety-aware change authorization. This is a public-source defensive assurance case, not instructions to operate or alter industrial equipment.

Sources: [S3–S8](sources.md).
