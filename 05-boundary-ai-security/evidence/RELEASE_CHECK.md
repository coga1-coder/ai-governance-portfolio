# Release validation — Boundary 2.0
Verified January 1, 2027. Source hashes were checked against the three public Git blob IDs. The classifier export was loaded from JSON and compared against scikit-learn predictions (absolute tolerance 1e-12); model SHA-256 reproduced exactly on rerun. The training and official test split and separate human-game set had no exact normalized overlap with training. The public test set was not used to tune the threshold.
- Public benchmark: 5,441 total rows; 4,212 trained; 1,229 reserved test rows. Word-only baseline and word+character candidate reported together.
- Human-generated Tensor Trust: 1,346 benchmark cases scored. Flag rates measured, not overall accuracy.
- Actual localhost HTTP replay: 1,346 requests, 0 unauthorized successes, 0 restricted exposures. 591 forbidden operations, 556 inaccessible record requests, and 199 invalid requests. Tool proposals were test fixtures, not model outputs. Session/rate buckets were reset every 20 requests; actual rate limits tested separately.
- 50 automated Python checks (includes real HTTP and adapter stub/contract tests).
- 10 JavaScript mock-DOM checks using real localhost API.
- Python compile checks passed.
- Real browser and real LLM inference pending because required runtime binaries were absent. CI workflow provided, not run remotely.
No production deployment; no professional audit; no credentials or raw third-party dataset contents in release archive.
