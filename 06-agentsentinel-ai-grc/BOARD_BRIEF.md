# Executive assurance brief — AgentSentinel

**Decision requested:** authorize further controlled sandbox validation only; **HOLD production deployment**.  
**Scope:** independent AI-assisted portfolio lab, public AWS AgentCore documentation, synthetic permissions and request data.

## Business exposure
Agentic systems can receive excessive authority over business workflows. Mis-scoped vendor credentials, unreviewed tool grants or missing enforcement may cause inappropriate disclosures, unauthorized operational changes or harmful decisions. The proposed inventory includes industrial operations, HSE and hiring support, but authorizes no physical actuation or automated hiring decision.

## Evidence available today
- 6 inventory records (one existing independent lab, five proposed workloads).
- 12 AWS vendor diligence questions, all mandatory customer-evidence gates still open.
- 10 scenario risks with proposed owners and treatments.
- 25 executed unit tests, 0 failures and 0 errors.
- 4,032 synthetic matrix decisions: 12 allowed, 4,020 denied, 0 unexpected allows and 0 unexpected denies against the fixed expected-grant oracle. The matrix excludes valid approval grants; those are exercised in unit tests.

## Priority actions

| Priority | Business decision | Proposed accountable owner | Required evidence |
|---|---|---|---|
| 1 | Reject unreviewed access and high-impact actions | Identity / OT / HR leads | Actual IAM and backend deny tests |
| 2 | Prevent enforcement drift and direct tool bypass | Cloud security lead | AgentCore ENFORCE configuration, isolated paths and drift alerts |
| 3 | Protect human approval from replay and inappropriate delegation | AppSec lead | Durable transaction, identity and approval tests |
| 4 | Confirm privacy and vendor obligations | Privacy / vendor risk leads | Redacted logging, retention, terms, region and incident contacts |

The observed local outcomes do not establish production control effectiveness, vendor compliance, or actual economic benefit. Resource funding and named risk owners require real organization approval. See [risk register](risk_register.csv), [vendor evidence gates](vendor_assessment.csv) and [machine-readable evidence](evidence/validation.json).
