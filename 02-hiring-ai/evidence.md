# Evidence and assumptions (reviewed December 29, 2026)
## Primary framework sources
- H1: [NYC DCWP AEDT page](https://www.nyc.gov/site/dca/about/automated-employment-decision-tools.page) - prior bias audit, public summary, notice.
- H2: [NYC DCWP FAQ](https://www.nyc.gov/site/dca/businesses/faq-automated-employment-decision-tools.page) - applicability, independent auditor, selection/impact ratios, notices 10 business days before use.
- H3: [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) - governance, mapping, measurement, management.
- H4: [ISO/IEC 42001:2023 public overview](https://www.iso.org/standard/42001) - AIMS concept; no full-standard audit.

## Synthetic scenario / test design
- Fictional US employer hiring directly for an NYC-office role. A vendor ranker would drive who advances to interview. Assumed substantially assists a hiring decision; confirm actual legal scope before use.
- Scores are a toy rule, not a production model: baseline skill + 20 points for an optional badge; revised skill only. Same selection cutoff (80) for every record and every group. Synthetic audit attributes are excluded from both score functions.
- Each of four illustrative race-group/sex strata has the same fabricated skill distribution (50–99). Badge availability was deliberately varied in the 60–79 score band. No real applicants, actual protected categories beyond toy labels, demographic prevalence, or job-performance labels. This is a controlled demonstration of an access proxy.
- Each selection rate = selected / applicants. Impact ratio = group selection rate / highest selection rate within the same dimension and scenario. Ratios are undefined if every rate is zero. An illustrative internal flag is <0.80, not a legal requirement or finding.
- The revised test selects everyone at the synthetic cutoff, resulting in ratio 1 by construction. It does NOT establish fairness, validity, or production readiness; fewer candidates are advanced and the business tradeoff needs evaluation.
- No independent auditor engaged. No actual vendor diligence, legal sign-off, model, candidates, or hiring decision.

## Further evidence required before live pilot
Actual job analysis and validation; appropriate historical data and group coverage; missing-data and small-cell rules; independent audit and public summary; notices and accommodations; vendor model/version/data documentation and contracts; security, accessibility and appeal testing; reliability/accuracy testing; approval signatures; monitoring and rollback plan.
