# Draft Data Protection Impact Assessment (DPIA)
Reference DPIA-01 | EEA scenario | 29 December 2026 | **Draft / not approved**

This is a public-document educational assessment, not a DPIA performed for Sony. See the case study and evidence log for sources S1–S8. The GDPR obligations discussed are conditional on actual processing, controller role and scope.

## 1. Processing description (Article 35(7)(a))
| Question | Draft assessment |
|---|---|
| Controller | The policy identifies SIE European entities for European accounts. Confirm actual controller(s), joint arrangements and processors for the selected AI system. |
| Objectives | Proposed study focuses on improving gameplay experience using AI models, not every AI application mentioned in the policy. Specific use cases and outputs unknown. |
| People | EEA adult and child players; people whose information may appear in player communications. |
| Potential inputs | Gameplay/device events, account-linked data and other collected information listed in S1/S2. Actual training inputs unknown. Proposed allowlist: minimized gameplay telemetry only. |
| Exclusions | Proposed default: no credentials, payments, raw voice/chat, sensitive/free text, or child-related data in optional training. |
| Flow | Collection → purpose and eligibility gate → approved training table → versioned dataset → model → monitored deployment → rights and retirement workflows. Hypothetical, not verified architecture. |
| Recipients and geography | Request controller/processor roles, authorized access, transfer mechanisms, locations and subprocessors. |
| Retention | Ask for source, dataset, checkpoint, model and backup schedules with deletion triggers, exceptions and evidence. No actual training duration known. |

## 2. Necessity and proportionality (Article 35(7)(b))
- Specify a measurable product-improvement objective; compare synthetic data, genuinely anonymous aggregates, and minimized pseudonymous telemetry. Measure model utility and privacy tradeoffs in a controlled test.
- Determine whether secondary use is compatible with original purposes and document the lawful basis per purpose. If consent is selected, demonstrate informed, freely given, specific choice and easy withdrawal. If legitimate interests is selected, document purpose, necessity, balancing and applicable objections. Contract necessity must be substantiated rather than inferred from policy acceptance.
- Assess actual special-category processing (Article 9), child context (including Article 8 where applicable), data minimization, transparent notice, access/erasure/restriction/objection procedures and security. Identify and validate applicable international-transfer safeguards.
- No evidence establishes that identifiable data is necessary. Recommended gate: do not approve new optional identifiable-data enrollment until the above is supported.

## 3. Rights and freedoms (Article 35(7)(c))
Use P1–P7 in the attached risk register, where risks are prioritized by scenario likelihood × potential impact. Harm examples include unexpected secondary use, exclusion from meaningful choice, child profiling, exposure of communications, extraction of personal information and inability to act on rights requests. Current scores are analytic assumptions, not measured Sony risks.

## 4. Measures and accountability (Article 35(7)(d))
Risk owners, proposed mitigations, target risk and evidence requirements appear in the risk register. The demo implements opt-in/withdrawal state transitions but no backend. Request test-environment evidence that preference changes propagate to all enrollment services, training dataset manifests, stored source records and processors, with timing and exceptions logged. Evaluate treatment of already-trained models based on technical feasibility and applicable law; do not promise automatic unlearning.

## 5. Consultation and approval
| Role | Needed contribution | Status |
|---|---|---|
| DPO/privacy counsel | Confirm threshold, scope, legal basis, rights and DPIA conclusion | Not consulted |
| Data/ML and security owners | Verify data flow, necessity, retention, tests and controls | Not consulted |
| Trust & safety | Validate child exclusion and harmful-data handling | Not consulted |
| Player representatives | Evaluate clarity, choice and barriers; seek views where appropriate | Not consulted |
| Accountable controller | Accept verified residual risk or reject/propose changes | Not approved |

Decision: HOLD any proposed expansion of the assessed activity while required evidence is absent. If a completed assessment finds unresolved high risk that cannot be sufficiently mitigated, consult the supervisory authority prior to processing where Article 36 requires it. Schedule review on material changes in purpose, data sources, model, recipients or risk, and periodic review using a documented cadence.
