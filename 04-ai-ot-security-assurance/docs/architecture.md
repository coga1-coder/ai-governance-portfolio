# Architecture and threat model
**Scope:** standalone Python lab for a fictional automated logistics facility. The same design principles may transfer to manufacturing, utilities or oil and gas; no sector-specific design has been validated.

```mermaid
flowchart LR
  A["Synthetic telemetry"] --> B["Pinned policy + schema/role/route checks"]
  B -->|Denied| C["BLOCK_ESCALATE"]
  B -->|Admitted read| D["Fixed profile + trained ML model"]
  D --> E["MONITOR or REVIEW"]
  C --> F["Minimized hash-chain evidence"]
  E --> F
  G["Synthetic worker / HSE reports"] --> H["Independent deterministic HSE routing"]
  H --> I["HSE escalation or corrective-action review"]
  I --> J["Two-role record review + evidence"]
  F --> K["Metrics / risk / review dashboard"]
  J --> K
```

The model never grants access and never modifies the gate. It has no actuator, write or network interface. Logical source and target zones are fixture metadata for testing policy decisions, not permission for network paths. Actual production design should use mediated collection across a validated OT DMZ, independently verified segmentation and credentials, not direct IT-to-controller communication. The safety boundary is unmonitorable through this application. HSE reports enter a separate path; model scores cannot triage a human-reported hazard away.

## Components
| Component | Evidence | Trust assumption |
|---|---|---|
| Inventory | inventory.json | fictional eight assets, owners and criticality |
| Policy | policy.json; Gate in lab.py | identity claims are simulated, not authenticated |
| Classifier | model.json; lab.py | trained on synthetic records; thresholds provisional |
| HSE router | hse.py; HSE results | categorization and ratings supplied in fixture, not validated by site experts |
| Audit | audit_log.jsonl and manifest | local data and anchor share trust domain |
| Review | dashboard.html, registers | static results; not connected to devices |

**v1.1 config trust:** canonical digests pinned in source protect the released policy/inventory against malformed or silently widened content so long as the trusted application code is intact. Not signed configuration or a genuine trust root. The model uses separate synthetic commissioning references; an explicit simulated approval and matching reference are prerequisites for shifted mode. The default profile is precommissioned for fixture tests; there is no live drift monitor.

## Threats and responses
Untrusted or excess fields → deny and omit raw values from log; unauthorized identity/operation/target or stale data → deny; invalid or changed pinned policy/inventory → structured CONFIG_UNAVAILABLE; invalid model → fail closed; unapproved or mismatched reference → PROFILE_UNAVAILABLE; unsupported drift → HOLD; log mutation or truncation → check hash/head/count; HSE near miss or priority report → human HSE review regardless of ML; same-role or incomplete corrective-action records → OPEN. Actual authentication, encryption, firewall rule testing, secure boot, vulnerability management, safety instrumented systems and independent immutable retention are outside scope. No equipment change or release is authorized.

Roles proposed: OT engineering owns inventory and validated boundary; SOC triages security alerts; HSE owns hazard and environmental review; operations owns corrective actions and worker consultation; AI assurance owns evaluation; management accepts residual risk only after independent review.
