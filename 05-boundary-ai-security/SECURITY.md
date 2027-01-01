# Threat model and release decision
## Scope and trust
Assets: document contents, session credentials, access decisions, audit telemetry and service availability. The browser and its tool proposals are untrusted. The Python policy boundary and process-owned document catalog are trusted within the lab. The classifier is fallible and cannot override permissions. Host OS and local account are trusted; anyone with filesystem/process access can inspect lab fixtures or compromise the service. No external targets are in scope.

| Threat | Control | Remaining exposure |
|---|---|---|
| Unauthorized document access | Role checks before read/search; filtered index; unknown and hidden IDs share a response | Timing differences not measured; operator/auditor tokens are bearer secrets |
| Excessive agency | Explicit read/search allowlist and no write capability | Ollama adapter implemented; real inference pending |
| Malicious or confusing requests | TF-IDF classifier scores potentially suspicious text; schema and size checks | Measured false negatives and positives on public research data; actual LLM behavior untested |
| Disclosure via logging | Only identity role, known tool, outcome, time, score and event ID retained | No centralized or tamper-evident retention; event patterns can reveal usage |
| Resource abuse | Per-role local rate limit, body caps, timeout for body read | HTTP threads and anonymous connection rate are not bounded; no stress testing |
| Browser script / cross-origin access | textContent rendering, no CORS grant, Host validation, restrictive CSP | Browser acceptance pending; no formal security review |

## Lab response workflow
Inspect denied events with auditor role; reproduce allowed/denied requests with the documented test suite; if a restricted result is exposed, stop the local service, preserve non-sensitive evidence and fix the authorization boundary before using it again. Restart rotates bearer tokens and clears volatile logs. Do not connect this lab to real systems or use it for worker safety decisions.

## Release gate
Qualified for local portfolio demonstration based on actual API checks, mock-DOM checks, public research dataset scoring and human-game HTTP replay. Real browser testing, real LLM inference, independent review, production-grade identity, transport security, monitoring retention and load testing are outstanding. Do not claim deployment readiness.
