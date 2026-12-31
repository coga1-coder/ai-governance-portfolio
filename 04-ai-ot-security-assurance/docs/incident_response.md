# Integrated incident tabletop and corrective action workflow
**Exercise only — not actual emergency instructions.** A fictional conveyor near-miss report coincides with anomalous telemetry and a denied configuration request. The correlation is a question, not evidence of causation.

1. **Record:** preserve fixture ID, determination, known asset reference, policy/model version and hash evidence. Route a priority hazard to HSE independently of ML.
2. **Triage:** SOC reviews cybersecurity concern; HSE reviews worker/safety and environmental concerns, operations reviews continuity; OT engineering evaluates equipment questions. In real events follow approved site procedures and qualified authority; the lab never directs equipment actions.
3. **Investigate:** confirm what is known versus inferred; request worker feedback and underlying event evidence; inspect change provenance and asset ownership in the tabletop. Do not blame individuals or treat model output as proof.
4. **Corrective action:** assign a role, due date, verification reference and proposed control category; prioritize upstream elimination/substitution/engineering options before relying solely on administrative measures/PPE. Competent site personnel must choose and validate actual controls.
5. **Review:** hse.py requires distinct owner/reviewer strings, evidence reference, completion status, worker feedback review and environmental review. These are simulated record fields, not authenticated signoffs. Absent evidence or same reviewer leaves record OPEN. Even RECORD_REVIEW_COMPLETE never authorizes restart or physical clearance.
6. **Recovery:** validate fourteen evidence artifacts from a temporary copy and verify the log chain against recorded count/head. The lab has no actual incident time, RTO/RPO or disaster recovery exercise.
7. **Lessons learned:** The original v1.0 stress gate failed. The v1.1 fixed commissioned profile reduces paired shifted FPR from 42.4% to 13.0% on the same fresh synthetic test, but misses remain. Maintain production HOLD; add representative labeled data and authenticated reference provenance and independent review before reconsideration.

### Tabletop outcomes
- H01, near miss: escalated without reliance on ML.
- H02, safety boundary: HSE escalation; application access to SAFE-01 denied.
- H03, environmental report: escalation despite moderate illustrative score.
- H04/H05/H10: corrective-action review; no automated closure.
- CAPA self-review, missing evidence, incomplete action or missing feedback/environmental review: record remains OPEN.
- CAPA complete simulated case: record review complete only. Production approval remains false.
