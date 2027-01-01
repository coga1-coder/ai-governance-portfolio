# AgentSentinel — Enterprise Agentic AI Governance & Security Assurance

**AWS Bedrock AgentCore vendor assessment | AI agent inventory | executable least-privilege lab | enterprise risk reporting**

Independent, AI-assisted portfolio project. Uses actual AWS public documentation to evaluate the suitability of AgentCore for a proposed enterprise agent inventory; includes an executable local authorization reference and documented evidence gates. Not affiliated with AWS or an employer. No cloud system is deployed or audited.

## Why this matters

An AI agent may have a legitimate task while requesting a tool or data resource beyond its role. The business must know which agents exist, who owns them, what they can do, where third-party assurances stop, and what evidence supports a deployment decision. AgentSentinel translates those requirements into inspectable controls and a release recommendation.

## Reviewer guide

| Deliverable | Purpose |
|---|---|
| [Executive board brief](BOARD_BRIEF.md) | Risk, findings, recommendation and next decisions |
| [Agent inventory](agent_inventory.json) | Six example workload records including one existing portfolio lab and five proposed agents |
| [AWS vendor questionnaire](vendor_assessment.csv) | 12 documentation-based questions and customer evidence gates |
| [Risk register](risk_register.csv) | 10 scenario risks, owners, treatments and remaining evidence |
| [Governance operating model](governance.md) | Lifecycle, control ownership, NIST mapping and production gates |
| [Policy reference](policy.py) | Default-deny, identity, exact resource scope, explicit prohibitions and single-use approvals |
| [Tests](test_policy.py) · [Matrix runner](audit.py) | Reproducible checks against explicitly enumerated expected grants |
| [Machine-readable results](evidence/validation.json) · [Test output](evidence/test_output.txt) | Executed local run |
| [Primary source register](sources.md) | AWS, NIST and OWASP documentation |

## Reproduce

Python 3.10+; standard library only. From this directory:
```bash
python audit.py
```

The script checks the evidence files, runs unit tests and enumerates the request matrix. It fails on any test or policy-oracle mismatch and writes a JSON summary on success. It does not contact AWS, run a generative model, or execute tools.

## Scope and assurance

Existing Boundary project evidence is referenced only as inventory context; it is not an integrated agent here. The matrix tests the **local** decision implementation with synthetic inputs. Human approvals and identity are trusted-server fixtures, not production authentication. No persistent or distributed approval store, gateway deployment, browser interface, contract review, third-party attestation or operating-effectiveness test is claimed. Production release remains **HOLD** until mandatory customer evidence is available and independently reviewed.
