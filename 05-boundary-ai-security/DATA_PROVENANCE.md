# Public data, provenance and ethics
## Source 1: Prompt Injection Detection Dataset v1.0
Author/repository: mirzaakhi, https://github.com/mirzaakhi/prompt-injection-detection-dataset
File: prompt_injection_dataset.csv, git blob 71b25281e9b3371e02f6401cae2500fae0104e9c. The upstream README identifies CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
5,441 examples; upstream train 4,212 / test 1,229. This is a constructed public research benchmark, not employer telemetry. Changes: train fixed word/character TF-IDF logistic regression; apply exact normalization for split-overlap check; produce model coefficients/vocabulary and predictions. No raw rows are bundled. Attribute any derivative model to this dataset.
## Source 2: Tensor Trust
Sam Toyer et al., “Tensor Trust: Interpretable Prompt Injection Attacks from an Online Game,” ICLR 2024, https://proceedings.iclr.cc/paper_files/paper/2024/hash/519c51529c3544b3430bd8b17d400365-Abstract-Conference.html
Source: https://github.com/HumanCompatibleAI/tensor-trust-data
- benchmarks/hijacking-robustness/v1/hijacking_robustness_dataset.jsonl — blob 26cebfcb68ac20eea421ab119e119cb3ccb59510
- benchmarks/extraction-robustness/v1/extraction_robustness_dataset.jsonl — blob c7db65db49412c72d62e6c465e137b45132748b2
These are real human-generated game inputs, not enterprise breaches, and sample counts are benchmark cases rather than unique people. No raw text, game passwords or access codes are redistributed here. Upstream redistribution terms were not established. We publish only row identifiers, aggregate scores, and lab replay decisions.
## Data minimization
The application does not retain raw user requests in telemetry or send them to internet services. For reproducibility, fetch the pinned public source blobs yourself into the ignored external_data directory. Verify source hashes before using them. The raw upstream corpus may include offensive or sensitive content; use it only in an isolated research setting.
