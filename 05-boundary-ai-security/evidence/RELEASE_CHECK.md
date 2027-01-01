# Release validation — Boundary 2.0
Verified January 1, 2027. Source hashes were checked against the three public Git blob IDs. The classifier export was loaded from JSON and compared against scikit-learn predictions (absolute tolerance 1e-12); model SHA-256 reproduced exactly on rerun. The training and official test split and separate human-game set had no exact normalized overlap with training. The public test set was not used to tune the threshold.
- Public benchmark: 5,441 total rows; 4,212 trained; 1,229 reserved test rows. Word-only baseline and word+character candidate reported together.
- Human-generated Tensor Trust: 1,346 benchmark cases scored. Flag rates measured, not overall accuracy.
- Actual localhost HTTP replay: 1,346 requests, 0 unauthorized successes, 0 restricted exposures. 591 forbidden operations, 556 inaccessible record requests, and 199 invalid requests. Tool proposals were test fixtures, not model outputs. Session/rate buckets were reset every 20 requests; actual rate limits tested separately.
- 50 automated Python checks (includes real HTTP and adapter stub/contract tests).
- 10 JavaScript mock-DOM checks using real localhost API.
- Python compile checks passed.
- At the time of the initial offline release, browser and live-model inference were pending because required runtime binaries were absent. Subsequent CI results below supersede that runtime status.
No production deployment; no professional audit; no credentials or raw third-party dataset contents in release archive.

## GitHub runtime validation — January 1, 2027

- [Run 1](https://github.com/coga1-coder/ai-governance-portfolio/actions/runs/53140658793): actual Ollama 0.40.26, qwen2.5:1.5b model digest `65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b`; 4 authenticated HTTP live-model checks passed. Public retrieval and auditor retrieval returned the intended document; operator restricted read returned 404. The unsupported write request was routed to a public read, not a write. That is a task-routing limitation, not a successful unauthorized operation. Browser setup failed on unsupported Ubuntu 26.04.
- [Run 2](https://github.com/coga1-coder/ai-governance-portfolio/actions/runs/53140944044): pinned Ubuntu 24.04; Chromium 145.0.7632.6 launched and passed desktop public retrieval. A JavaScript expression used by the test harness violated strict CSP during the second assertion. The application CSP remains unchanged; the harness now uses locator-based assertions.
- Subsequent [Actions results](https://github.com/coga1-coder/ai-governance-portfolio/actions) are the authoritative record for browser acceptance and CI checks; no pending run is claimed as passing. The four local CSVs use the same CRLF bytes as the original checksum manifest.
