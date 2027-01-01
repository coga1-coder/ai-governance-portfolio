# Public industry reference — AI security controls

This independent review compares published approaches against Boundary's own architecture. It is not an audit of any company, an affiliation, a benchmark of its products, or evidence that their internal controls work. No external company service is targeted or probed.

| Company and public evidence | Relevant design question | Boundary evidence | Remaining gap |
|---|---|---|---|
| Microsoft — [Copilot prompt defense in depth](https://learn.microsoft.com/en-us/copilot/plan/copilot-prompt-defense-in-depth) and [AI Red Teaming Agent](https://learn.microsoft.com/en-ca/azure/foundry/concepts/ai-red-teaming-agent) | Can suspicious prompts be detected separately from authorization, and can adversarial outcomes be measured? | Public benchmarks, gateway replay, denied-tool and document-isolation tests | Broader indirect injection and multistep agent journeys not yet evaluated |
| OpenAI — [Designing AI agents to resist prompt injection](https://openai.com/index/designing-agents-to-resist-prompt-injection/) | What limits the impact of manipulation even when detection misses? | Untrusted structured proposals, separate downstream policy, no write capability | No general-purpose assistant, external connectors or multistep tool execution |
| Google — [Secure AI Framework](https://cloud.google.com/use-cases/secure-ai-framework) | How do access control, monitoring and lifecycle risk management combine? | Local scope, role-based retrieval, advisory triage, minimized audit events, documented risks | No enterprise SIEM, production identity integration or deployment assurance |

These references were selected to contextualize the same security problems in the public industry literature; they are not evidence of implementation at any named company. For assessment use, rerun the local tests and inspect the results rather than inferring equivalence to a commercial product.
