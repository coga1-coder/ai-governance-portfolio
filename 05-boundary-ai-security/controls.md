# Control traceability — illustrative
References are thematic links, not full conformance mapping.

| Control | Reference theme | Evidence |
|---|---|---|
| Role-based read/search isolation | OWASP LLM06 excessive agency; CSF Protect | restricted_read, restricted_search, auditor_authorized, role_not_client_supplied |
| No operational write tools | OWASP LLM06; CSF Protect | write_denied_all_roles, auditor_read_only, unknown_tool |
| Separate ML triage and enforcement | NIST AI RMF Measure/Manage | public_benchmark_metrics.json; human_game_gateway_replay.json; benign_score_cannot_grant_access; score_advisory |
| Input and request limits | CSF Protect | invalid_json, body_limit, rate_limit, invalid_host |
| Minimized audit telemetry | CSF Detect; NIST SP 800-61r3 | audit_minimization, audit_operator_denied, audit_unauthenticated |
| Release and residual risk documentation | NIST AI RMF Govern/Map/Measure/Manage | SECURITY.md, risk_register.csv, evidence directory |
