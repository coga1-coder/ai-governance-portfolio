# Evidence log (reviewed December 29, 2026)
| ID | Evidence | Specific section | Status |
|---|---|---|---|
| S1 | [PlayStation Ireland privacy policy](https://www.playstation.com/en-ie/legal/privacy-policy/) | Version 10 (2026.08); Personal Information Use > Services; Changes to this Privacy Policy; EEA/UK/Switzerland addendum | Primary; explicit AI training purpose and conditional rights; no dedicated training setting identified in the reviewed text |
| S2 | Same S1 | Personal Information That We Collect or Receive; Children’s Personal Information; Retention; Your Choices and Rights | Primary; broad collection and controls; training inputs, retention and pipeline exclusions not established |
| S3 | [PlayStation privacy settings support](https://www.playstation.com/en-us/support/account/privacy-settings/) | Account, PS5 and child privacy settings | Primary; documented UI options, not a live logged-in test |
| S4 | [The Verge, Dec. 29, 2026](https://www.theverge.com/games/1063188/sony-playstation-policy-update-ai-training) | Reported effective date and late-December notice | Secondary; historical snapshot and notification records not independently verified |
| S5 | [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/) | Articles 5, 6, 7, 8, 9, 12–14, 17, 21, 25, 32, 35–36, 44–49 | Primary law; applicability and legal basis require controller-specific validation |
| S6 | [EDPB Opinion 28/2024](https://www.edpb.europa.eu/system/files/documents/2024-12/edpb_opinion_202428_ai-models_en.pdf) | Anonymity, lawful basis, and consequences of unlawful processing | Primary regulatory guidance; case-specific assessments |
| S7 | [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) | Govern, Map, Measure, Manage | Voluntary framework |
| S8 | [ISO/IEC 42001:2023 public overview](https://www.iso.org/standard/42001) | AIMS management-system objectives | Conceptual alignment only; full standard not reviewed |

## Validation plan
- Request dated prior policies, publication logs, actual notice delivery cohorts, purpose and legal-basis matrix, data inventory, lineage, age controls, retention schedules, model cards, transfer records, and rights-request SLA evidence.
- Walk through account/device settings in the relevant regions using test accounts only; inspect accessibility and behavior after choosing Limited device data and submitting a training objection.
- Ask engineering to trace permitted/denied events into data lake, training snapshot, model artifacts and deletion workflow. Verify in a nonproduction environment.
- No request sent to Sony, no logged-in controls tested, and no internal evidence accessed. Public-document gaps do not prove an absent control or unlawful conduct.
