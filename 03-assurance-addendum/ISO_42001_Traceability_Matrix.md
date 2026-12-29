# ISO/IEC 42001:2023 | AIMS traceability and draft applicability review

**Portfolio addendum — 29 December 2026.** Two independent, AI-assisted projects. This is an original evidence crosswalk, not a copy of the standard, formal Statement of Applicability, audit, certification, or claim of conformity.

**Reference basis:** ISO catalogue, Bureau of Indian Standards' identical national adoption, public SIST preview and TÜV SÜD explanation. Clause/control identifiers were checked against the published references. Analyst topic labels and project-specific actions are original paraphrases. This addendum supersedes the earlier high-level ISO mapping in the two project PDFs only; all other report content is preserved.

## Scope and interpretation
- Privacy case: proposed optional model-training activity involving identifiable telemetry for EEA players. Public documents and a fictional front-end only; no Sony internal evidence. Not an assessment of Sony's organization-wide AIMS.
- Hiring case: fictional employer considering a vendor ranker for one NYC role. No actual applicants, deployment, vendor or organization-wide AIMS. The control design uses fabricated data only.
- D = documented design/draft or relevant evidence only; T = simulated testing evidence (not production evidence); G = significant documentation/evidence gap. None is a conformity or implemented-control rating. All 70 reference points have an assessment in each case.
- All 38 Annex A controls have been considered. For the purposes of this exercise, each is a provisional candidate for inclusion (no final exclusions); four development-related controls in the hiring case are conditional on the employer/vendor role. Confirm scope/delegation, residual risk and appropriate additional controls before a formal SoA. Annex A is not an exhaustive universal control list.
- A real SoA records selected controls, rationale to include/exclude each, implementation evidence, risk treatment and authorized acceptance. This draft uses case-specific actions as a rationale for potential inclusion and does not mark any control as implemented.
- Portfolio evidence references mean the original project files. P = privacy risk IDs, H-R = hiring risk IDs, G1–G5 = hiring approval gates. Accountable owners remain proposed.

## 1. Clauses 4–10 (32 leaf-level references)
| Ref | Analyst topic | Privacy case (state / evidence + next action) | Hiring case (state / evidence + next action) |
|---|---|---|---|
| 4.1 | Business context | **D** — DPIA §1; EEA/player scenario. Obtain verified business and technical context. | **D** — Operating controls; NYC hiring scenario. Confirm employer context and actual tool role. |
| 4.2 | Affected people | **D** — DPIA §§1,5; players, children, DPO. Obtain affected-player views and needs. | **D** — Operating controls; applicants, HR, legal. Validate accessibility and stakeholder needs. |
| 4.3 | System boundary | **D** — DPIA §1; optional identifiable telemetry. Confirm enterprise AIMS boundary and interfaces. | **D** — HR-AI-001 intake; single NYC role. Approve AIMS boundary, vendor and locations. |
| 4.4 | Management system design | **D** — Case report roadmap; risk and privacy controls. Establish and document integrated AIMS processes. | **D** — Operating controls workflow; require adopted system, accountability and evidence. |
| 5.1 | Executive accountability | **G** — DPIA §5 lists accountability but no endorsement. Obtain controller leadership commitment/resources. | **G** — HOLD record only; obtain executive mandate, budgets and reporting oversight. |
| 5.2 | Organizational AI policy | **G** — Public privacy notice is not the internal AI policy. Obtain approved AI policy and communication. | **D** — Operating controls outline use limits; formal organization-wide approved policy missing. |
| 5.3 | Assigned decision rights | **D** — Risk register P1–P7 and DPIA §5; verify actual designations and authority. | **D** — Operating controls decision-rights table; confirm authority and delegation. |
| 6.1.1 | Risk and opportunity approach | **D** — Risk method and DPIA necessity; add opportunity register and risk appetite approval. | **D** — Risk register and rationale; document opportunities, appetite and criteria. |
| 6.1.2 | Assessment method | **D** — Risk register P1–P7; 1–5 likelihood/impact. Validate assumptions with evidence. | **D** — Risk register H-R1–6; validate likelihood, affected-party impact and repeatability. |
| 6.1.3 | Treatment and applicability | **D** — Risk register treatments and this draft SoA; confirm selected controls and residual-risk approval. | **D** — Risk register and this draft SoA; approve treatment, supplier coverage and residual risk. |
| 6.1.4 | Impact assessment design | **D** — DPIA §§1–5; extend from privacy to other individual and societal impacts. | **D** — Case report and fairness test; document wider candidate and societal impacts. |
| 6.2 | Measurable objectives | **D** — Roadmap proposes controls; set measurable enrollment-denial, rights and deletion targets. | **D** — Operating controls signals and flags; approve measurable job-validity and oversight objectives. |
| 6.3 | Controlled change | **D** — DPIA §5 change triggers; formalize intake, review, testing and rollback for model/data changes. | **D** — Operating controls version/change review; require approved release and change records. |
| 7.1 | Resources and funding | **G** — DPIA asks for people/data/infrastructure; no actual capacity allocation. Map budgets and staffing. | **G** — Roles proposed; no resources or budget evidence. Document capability and allocation. |
| 7.2 | Competency | **G** — No verified evidence of staff expertise or training. Define DPO, ML and privacy skill needs. | **D** — Reviewer training proposed (H-R2); require competence matrix and evaluation. |
| 7.3 | Staff awareness | **G** — No program evidence. Explain training boundaries and escalation to affected staff. | **D** — Human review and escalation proposed; develop mandatory awareness and assess comprehension. |
| 7.4 | Communications | **D** — P6 and notice plan; define internal and rights-request communication schedules. | **D** — Operating controls notice and complaint route; specify owners, timing and channels. |
| 7.5.1 | Required records | **D** — DPIA, risk register, evidence log and this map; approve record inventory. | **D** — Inventory, risk register, evidence log and test outputs; confirm required records. |
| 7.5.2 | Record versioning | **D** — Dated reports and source log; institute author/reviewer/version approval. | **D** — Versioned case study and reproducible files; adopt review and approval metadata. |
| 7.5.3 | Record protection | **G** — No operational document controls. Define access, revision retention and disposal. | **G** — No real record security. Restrict demographic audit data and govern access/retention. |
| 8.1 | Execution safeguards | **T** — Consent logic tests plus proposed enrollment gate; deploy only after backend, legal and browser checks. | **D** — Operating controls workflow and HOLD; verify gates on actual system before use. |
| 8.2 | Recurring risk review | **D** — DPIA change triggers and risk register; repeat assessment on material change. | **D** — Monitoring plan and risk register; review new model, use and data changes. |
| 8.3 | Execute treatment | **T** — Prototype opt-in, withdrawal and age lock; no real enrollment pipeline; verify P1–P7 treatment. | **T** — Synthetic badge-removal test; actual H-R1–6 treatments unverified. |
| 8.4 | Impact review in practice | **D** — Draft DPIA only; collect actual data and review impacts before launch and on change. | **D** — Synthetic analysis and governance plan; repeat broader impact assessment before actual pilot. |
| 9.1 | Measurement evidence | **T** — Unit checks pass; define real rights/denial/security measures and baseline. | **T** — 200 synthetic records and metrics; define validated real-model indicators and reporting. |
| 9.2.1 | Independent internal checks | **G** — Portfolio QA is not an internal AIMS audit. Assign impartial audit personnel and evidence. | **G** — Synthetic test is not an internal AIMS audit or AEDT independent audit; arrange both where applicable. |
| 9.2.2 | Audit schedule | **G** — Set cadence, scope, criteria, methods, reporting and follow-up; no internal programme verified. | **G** — Plan impartial internal schedule and evidence; distinguish statutory independent audit process. |
| 9.3.1 | Leadership review | **G** — No management review held. Schedule and record accountable review. | **G** — HOLD is analyst recommendation, not management review. Convene authorized management. |
| 9.3.2 | Review evidence | **D** — Risk register, DPIA, evidence log and gaps can inform review; gather operational KPIs and feedback. | **D** — Fairness, risk and monitoring plan can inform review; obtain actual trend and audit evidence. |
| 9.3.3 | Review decisions | **G** — No executive approval/minutes. Document changes, resources and risk disposition. | **G** — HOLD proposed only. Record authorized findings, decisions and corrective actions. |
| 10.1 | Ongoing improvement | **D** — 30/60/90-day roadmap; track realized improvements and lessons. | **D** — Monitoring and rollback plan; measure outcomes and update operating controls. |
| 10.2 | Issue correction | **D** — Prior QA and open risk gaps; establish corrective-action register and efficacy checks. | **D** — H-R1–6 treatment and stop triggers; define investigation, root cause and re-test. |

## 2. Annex A (38 control references, draft applicability)
All candidate inclusions are provisional; hiring development-role controls marked *conditional* require responsibility allocation. The next action and evidence in each row are the case rationale.
| Ref | Analyst topic | Privacy case (state / evidence + next action) | Hiring case (state / evidence + next action) |
|---|---|---|---|
| A.2.2 | AI policy | **G** — Obtain internal AI training/use policy; privacy notice alone is not equivalent. | **D** — Draft operating controls: use limits; adopt written organization policy. |
| A.2.3 | Policy integration | **D** — DPIA §2 and risk register; align privacy, child safety, security and model policies. | **D** — Operating controls; align hiring, accessibility, privacy and procurement policies. |
| A.2.4 | Policy maintenance | **D** — DPIA change triggers; add documented policy owner and periodic approvals. | **D** — Version/monitoring plan; set review date, owner and review evidence. |
| A.3.2 | Responsibility assignment | **D** — DPIA §5 / P1–P7 proposed roles; verify authority. | **D** — Operating controls role matrix; confirm real role holders. |
| A.3.3 | Concern escalation | **D** — DPIA rights plan; internal channel, triage and escalation remain untested. | **D** — Operating controls complaints/incident triggers; establish confidential staff channel. |
| A.4.2 | Resource inventory | **G** — Obtain model, dataset, tool, compute and staffing inventory; record lifecycle owners. | **D** — HR-AI-001 inventory draft; obtain vendor, resources and owner detail. |
| A.4.3 | Data assets | **D** — DPIA potential data categories; obtain actual inventory and dataset provenance. | **D** — Synthetic candidate CSV; actual applicant and audit-data inventory missing. |
| A.4.4 | Tool inventory | **T** — Offline consent prototype and Node test; catalogue production tooling and versions. | **T** — Python script and generated outputs; catalogue actual vendor tools and version/dependencies. |
| A.4.5 | Infrastructure inventory | **G** — No actual training compute, hosting, access or locations verified. | **G** — No production infrastructure verified; obtain security and hosting evidence. |
| A.4.6 | People and expertise | **D** — DPIA consultation roles; identify workforce skills and confirmed responsibilities. | **D** — Role table and reviewer training proposal; verify capability and staffing. |
| A.5.2 | Impact-review method | **D** — DPIA structure; add wider AI impacts, triggers and formal assessment process. | **D** — Risk/fairness methodology; perform broader impact review and governance sign-off. |
| A.5.3 | Impact records | **D** — Draft DPIA; approve retention and versioned assessment results. | **D** — Risk register and report; retain assessment records under approved schedule. |
| A.5.4 | Individual/group effects | **D** — DPIA players, children, communications/rights and data security. | **T** — Synthetic intersectional selection test; assess real candidate harms and accessibility. |
| A.5.5 | Wider social effects | **G** — Assess trust, child safety, surveillance expectations and product access beyond individuals. | **G** — Assess labor-market access, cumulative exclusion and accessibility at societal level. |
| A.6.1.2 | Development goals | **D** — DPIA proposes gameplay improvement with minimized data; set objective/metrics. | **D** (conditional) — Conditional vendor development; request validated goals, limits and job relevance. |
| A.6.1.3 | Development review | **D** — Proposed data eligibility gate; document design reviews and testing. | **D** (conditional) — Conditional vendor development; obtain development process and evidence of reviews. |
| A.6.2.2 | System specifications | **D** — DPIA data allowlist, training purpose and child exclusion; verify actual requirements. | **D** — HR-AI-001 purpose and boundaries; require vendor requirements and use-case specs. |
| A.6.2.3 | Design record | **T** — Prototype code and illustrative data pathway; no actual model architecture. | **T** (conditional) — Toy scoring and evidence log; vendor design and actual model unknown. |
| A.6.2.4 | Validation and testing | **T** — Node/MOCK-DOM tests; real browser, backend and extraction tests pending. | **T** — Python arithmetic/ratio checks; job-validity, holdout, accessibility and independent audit pending. |
| A.6.2.5 | Deployment release | **D** — DPIA HOLD / roadmap; actual release, rollback and approvals not verified. | **D** — G1–G5 gates; pre-live evidence required, no actual release. |
| A.6.2.6 | Live monitoring | **D** — Roadmap proposes rights/security drills and lifecycle checks; real telemetry unavailable. | **D** — Operating controls monitoring triggers and rollback; validate live metrics. |
| A.6.2.7 | Technical information | **D** — DPIA illustrative pathway / demo; request real model cards and technical documentation. | **D** — Vendor diligence requests; obtain model card, intended use, version and limitations. |
| A.6.2.8 | Trace and event records | **T** — Demo receipt shows saved state only (no persistent audit log); require backend audit trail. | **D** — Proposed version registry, reviewer logs and override records; test real logs. |
| A.7.2 | Development data governance | **D** — P1/P3/P4 training-data safeguards; verify real lifecycle and legal basis. | **D** (conditional) — Conditional vendor development; require training data controls, audit-only segregation. |
| A.7.3 | Input acquisition | **D** — DPIA proposed minimized telemetry and data categories; verify sourcing eligibility. | **D** — Synthetic data generation documented; verify lawful applicant and vendor data sourcing. |
| A.7.4 | Data fitness | **D** — Proposed field-level inclusion, age and redaction criteria; test real quality. | **T** — Synthetic dataset counts/coverage; real representativeness, job validity and missing-data tests. |
| A.7.5 | Data lineage | **D** — P4 requires manifests and rights propagation; no verified lineage. | **D** — Synthetic script reproducible; actual data origin and model changes unverified. |
| A.7.6 | Preparation methods | **D** — P3/P4 planned minimization and redaction; test field transformations and retention. | **T** — Toy qualification and badge setup reproduced; validate real preprocessing/proxy checks. |
| A.8.2 | User-facing information | **D** — Public policy and proposed tiered notice; confirm actual language and controls. | **D** — Draft notice; specify validated qualifications, data and accommodation route. |
| A.8.3 | External concern channel | **D** — S1 public rights/contacts; test handling of training-specific concerns. | **D** — Proposed complaint/accommodation routes; establish accessible response and appeal records. |
| A.8.4 | Incident communications | **D** — P5 incident drill proposed; assign recipients, timing and notification obligations. | **D** — Security incident plan proposed; test escalation and impacted-party communications. |
| A.8.5 | Reporting duties | **D** — DPIA rights and regulatory consultation; create obligations register. | **D** — NYC disclosure gate; verify publication contents, dates, notice and other duties. |
| A.9.2 | Responsible-use workflow | **D** — DPIA and proposed eligibility gates; document accountable operator process. | **D** — Operating controls documented; test human override and secure decision workflow. |
| A.9.3 | Use objectives | **D** — Purpose separation and alternative data options; approve measurable objectives. | **D** — Job-related screening scope and high-risk HOLD; approve selection and oversight aims. |
| A.9.4 | Use boundaries | **T** — Simulated eligibility/withdrawal and age lock; test actual system purpose restrictions. | **T** — Toy same threshold and no group input; monitor actual vendor purpose and misuse. |
| A.10.2 | Partner accountability | **D** — P7 requests controller/processor role allocation and data agreements. | **D** — Operating controls and vendor DPA diligence; agree responsibilities contractually. |
| A.10.3 | Supplier oversight | **D** — P7 vendor risk, transfer and processor review; obtain actual diligence. | **D** — Procurement/security questions; verify audit rights, version and incident terms. |
| A.10.4 | Customer expectations | **D** — DPIA player views and meaningful choice; consult users and test effects. | **D** — Candidate/HR consultation and accommodation workflow; validate employer and user needs. |

## 3. Approval and evidence ownership
- Privacy: controller executive / DPO, privacy engineering, data governance, ML security, trust & safety and vendor risk. Produce verified data lineage, lawful basis, rights tests, applicable AIMS scope/policy, model-risk evaluation, supplier agreements and sign-off. No internal access.
- Hiring: talent executive, HR validation, legal, independent audit, security, procurement and model owner. Produce job-related validation, appropriate independent audit/disclosures, notice/accommodation evidence, supplier records and authorized G1–G5 decisions. No actual applicant processing.
- Both: maintain change log, competence program, AIMS audit plan, management-review minutes, corrective-action record and residual-risk approval. State of system: HOLD.

## Sources (reviewed 29 December 2026)
- [ISO official standard catalogue](https://www.iso.org/standard/42001): Edition and AI management-system scope.
- [Bureau of Indian Standards, IS/ISO/IEC 42001:2023](https://www.services.bis.gov.in/tmp/LITD38624566_23072024_2.pdf): National foreword states identical adoption without deviations; clauses 4–10 and Annex A reference IDs were checked. Use the official edition applicable to the organization for formal conformity review.
- [TÜV SÜD overview webinar](https://www.tuvsud.com/en-us/-/media/regions/in/pdf-files/webinar-presentation/tuv-sud-isoiec-42001-webinar-slides.pdf): Corroborating public overview of AIMS structure and 38 controls; slides 22–29.
- [SIST standard sample](https://cdn.standards.iteh.ai/sist-preview/81230/4c1911ebc9a641fcb6ee21aa09c28ad3/ISO-IEC-42001-2023.pdf): Corroborating clause list; contents pages ii–iv.
