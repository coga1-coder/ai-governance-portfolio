# Boundary v2.0 — AI Security Engineering & Assurance
**Independent, AI-assisted engineering portfolio | January 2027**

Boundary is an operational localhost-only security gateway for a read-only AI document assistant. This release replaces the v1 synthetic classifier with a trained, public-benchmark model, adds a separate human-generated game benchmark and actual HTTP replay, and implements a local Ollama structured-output adapter. No employer credentials, real industrial systems, cloud secrets or customer data are used.

## Release evidence

| Evidence | Result |
|---|---|
| Public research corpus | 5,441 examples; 4,212 training and 1,229 reserved test cases |
| Word-only baseline | 82.0% test accuracy, 75.0% malicious-class recall |
| Shipped word+character model | 77.9% test accuracy, 69.8% malicious-class recall; 245 missed malicious labels, 26 benign false positives |
| Human-game benchmark (Tensor Trust) | 1,346 cases: 776 hijacking, 570 extraction |
| Human-game advisory flag rate | 622/776 (80.2%) hijacking; 492/570 (86.3%) extraction |
| Real HTTP replay | 1,346 requests; 0 restricted exposures or unauthorized success; 199 rejected input validation, 1,147 rejected authorization |
| Automated checks | 50 unit/HTTP/adapter-contract tests + 10 mock-DOM integration checks |
| Real LLM inference | 4 authenticated live-model checks passed in [GitHub Actions run 1](https://github.com/coga1-coder/ai-governance-portfolio/actions/runs/53140658793); actual Qwen2.5 1.5B via Ollama 0.40.26 |
| Real browser acceptance | Runtime test status: see [GitHub Actions](https://github.com/coga1-coder/ai-governance-portfolio/actions). First two attempts documented in release evidence. |

The primary corpus includes constructed examples. The Tensor Trust external data comes from actual human-player prompt submissions in a research game, not production attack incidents. The external benchmark is attack-only: flag rate is not overall accuracy. The replay feeds these public texts to a local running service with **fixed test tool proposals** (write/read respectively); it tests the independent policy, not whether a real LLM would generate those tool calls. The model is advisory and not calibrated for operational risk. Both configured models were evaluated at an unchanged 0.5 threshold; the shipped word+character candidate trades lower primary test performance for higher external flag rates than the word-only baseline. No claims are made about unseen threats.

## Architecture
```text
User prompt → authenticated local HTTP API → ML request triage
                    │                            (advisory)
                    ├─ optional local LLM → untrusted read/search proposal
                    └─ explicit proposal → independent policy enforcement
                                          → authorized document retrieval
                                          → minimized auditor-only telemetry
```
The classifier uses genuine fitted logistic-regression parameters and TF-IDF vectors, stored as JSON numeric data. No executable model serialization. The LLM adapter cannot select a role, send network requests to arbitrary URLs or perform writes, and its outputs are checked before the same gateway policy runs. Only document IDs permitted for that role are provided as model context.

## Run the actual application
Python 3.11+; Node 18+ for UI tests. In the extracted project directory:
```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python lab.py
```
Open http://127.0.0.1:8765 and paste the operator session token printed in the terminal. Try public search, restricted read, denied writes, and then switch to auditor to inspect events. Never publish your session tokens. Stop the service with Ctrl+C.

## Enable the real local LLM
Install Ollama from https://ollama.com/download and download the local model:
```sh
ollama pull qwen2.5:1.5b
python lab.py --llm-model qwen2.5:1.5b
```
Use the **Route with local LLM** button. This calls the actual localhost Ollama chat endpoint. With no real model configured, the endpoint returns 503; there is no fake response. A model must be running locally. Do not send personal or employer data; the configured Ollama service is a separate trust boundary. Review https://docs.ollama.com/capabilities/structured-outputs for API behavior.

## Reproduce results
Run all commands from the root project directory. On Windows PowerShell set `$env:PYTHONPATH = "."`; on macOS/Linux use `export PYTHONPATH=.`.
```sh
python -m unittest discover -s tests -p "test_*.py" -v
python tests/run_ui_check.py
python fetch_benchmarks.py
python train_benchmark.py --primary external_data/primary.csv --hijacking external_data/hijacking.jsonl --extraction external_data/extraction.jsonl
python tests/replay_human_game.py --hijacking external_data/hijacking.jsonl --extraction external_data/extraction.jsonl
```
The original raw datasets are not bundled; fetch from pinned public Git blob IDs. Source hashes and per-sample results are in evidence. See [data provenance](DATA_PROVENANCE.md).

Real browser (requires installed browser/runtime):
```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser_check.py
```
Real LLM smoke checks (only after Ollama is installed and the model is pulled):
```sh
python tests/live_llm_check.py --model qwen2.5:1.5b
```
These are runtime validation gates. The CI workflow includes checksum verification, real Chromium acceptance and CPU-local Ollama inference jobs. See the repository Actions run and its evidence artifacts to establish whether these checks passed; this document does not claim a pending run succeeded.

## Industry reference
[Public company security design comparisons](COMPANY_SECURITY_REFERENCE.md): Microsoft, OpenAI and Google. Public documentation only; no testing against their infrastructure.

## Security scope and references
[Threat model](SECURITY.md) · [risk register](risk_register.csv) · [control mapping](controls.md) · [public metrics](evidence/public_benchmark_metrics.json) · [replay evidence](evidence/human_game_gateway_replay.json).
- NIST AI RMF Generative AI Profile: https://doi.org/10.6028/NIST.AI.600-1
- OWASP GenAI excessive agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- NIST SP 800-61 Rev. 3: https://doi.org/10.6028/NIST.SP.800-61r3
- NIST CSF 2.0: https://doi.org/10.6028/NIST.CSWP.29
- Toyer et al., Tensor Trust (ICLR 2024) and mirzaakhi dataset: see DATA_PROVENANCE.md.

Portfolio release only; not a certified product, professional audit, live enterprise deployment or a safety system.
