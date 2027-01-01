# Governance operating model and control traceability

## Boundary and release decision

AgentSentinel evaluates requested actions independently of an AI model. The local executable is a policy reference, not AWS Cedar, AgentCore, a cloud service, or a production security product. Six inventory entries represent one existing portfolio lab (integration not implemented) and five proposed workloads. All requests and records are synthetic. No sensitive or employer data is used. The risk register is scenario-based (not an AWS risk rating).

Proposed architecture: model -> authenticated request adapter -> narrowly scoped gateway -> policy decision -> optional independent human approval -> constrained tool. No client, model, or prompt may assert authentication or approval. Backend enforcement, network restriction and credential separation must prevent bypass of the gateway. Physical OT writes, hiring decisions, identity changes, raw personal-data export and log deletion are outside the authorized tool surface. The reference executes no tools; it returns allow/deny only.

## Lifecycle and responsibility

| Stage | Accountable role | Required artifact / gate |
|---|---|---|
| Discover | AI governance owner | Inventory identity, version, business purpose, data, owner, network path, tools, risk tier |
| Assess | Vendor risk / privacy / security | Vendor questionnaire, threat model, data flow, privacy review and risk treatment |
| Implement | Platform and application security | Least-privilege identity, network and backend enforcement, policy-as-code review |
| Approve | System owner + independent risk owner | Review all mandatory evidence; record decision; no self-approval |
| Operate | SOC / platform / privacy | Alert on denies, drift, unexpected tool grants, anomalous approval volume and revoked identities |
| Retire | System owner | Disable routes, revoke credentials and grants, retain minimized audit evidence per approved policy |

On newly observed agent or tool: deny until inventoried and reviewed. On owner departure, identity compromise, policy drift or unauthorized effect: disable affected route through authorized operations, preserve minimized evidence, triage and independently approve recovery. No real OT action is recommended by this lab; follow site-approved safety procedures.

## Mapping (selected practices; not exhaustive)

| Control | NIST AI RMF function | Local implementation | Evidence and residual gap |
|---|---|---|---|
| C01 inventory and accountability | GOVERN / MAP | agent_inventory.json | six entries; proposed role assignments need actual owner acceptance |
| C02 third-party diligence | GOVERN / MAP | vendor_assessment.csv | public source review; contractual and account evidence pending |
| C03 least privilege | MAP / MEASURE | exact agent/tool/resource checks | policy matrix, cross-identity tests; actual identity adapter pending |
| C04 independent human approval | GOVERN / MANAGE | bound TTL and atomic single use | negative and concurrent replay tests; durable distributed store pending |
| C05 deny unsafe or excessive actions | MEASURE / MANAGE | explicit deny and unknown-route deny | synthetic tests; gateway and backend separation pending |
| C06 enforcement drift | MANAGE | only ENFORCE accepted | LOG_ONLY negative test; cloud drift detection pending |
| C07 monitoring and privacy | GOVERN / MANAGE | proposed redacted monitoring | not implemented; validate logs and retention |
| C08 release and incident response | MANAGE | board brief and release gate | no deployment approval; independent owner review pending |

Design references: NIST AI RMF, GenAI Profile and OWASP excessive agency (see sources.md); not an audit against every framework subcategory.

## Proposed operating indicators

Inventory coverage = owned, reviewed agents / discovered agents (source-of-truth discovery required). Unapproved tool-change count; sensitive denied requests by reason; expired/replayed approval count; enforcement mode exceptions; open mandatory evidence count; incident time to containment. Set thresholds with actual owners. Do not infer operational rates from local cases.

Risk scoring: ordinal impact and likelihood each 1–5, product 1–25; 15+ high, 8–14 medium, 1–7 low. Scores are illustrative inherent scenario estimates. Do not subtract test passes from inherent risk. Production residual likelihood requires deployment evidence and independent review.

## Production prerequisites

1. Build a dedicated authorized AWS sandbox; validate service availability, cost and IAM boundaries.
2. Implement the server identity adapter; deploy reviewed Cedar policies with ENFORCE. Confirm all alternate routes are constrained independently.
3. Use a durable approval store with transactional replay protection and expiry. Bind approvals to immutable action content, not just a resource ID. Implement re-authentication, separation of duties, revocation, and rate controls.
4. Normalize resources, restrict model and tool inputs, enforce downstream authorization, and validate actual tool effects (including idempotency and failures).
5. Capture minimized, integrity-protected decision records; test alerts, lifecycle, data deletion, KMS decisions and incident recovery.
6. Collect V01–V12 evidence, assess legal/contractual terms, and obtain independent sign-off. Until then: HOLD.

No AWS resources were provisioned; no real vendor response, production certification, or operating effectiveness opinion is asserted.
