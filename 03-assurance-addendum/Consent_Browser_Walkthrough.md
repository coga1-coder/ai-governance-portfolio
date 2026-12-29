# Consent prototype | browser acceptance walkthrough
**Independent portfolio exercise — 29 December 2026**  
**Full browser execution: NOT RUN / open acceptance gate.**

## Scope and evidence
Open the standalone `Consent_Prototype_Offline.html` in your own browser. It is the same original fictional consent UI and state machine with the local JavaScript embedded, not a Sony interface or a production enforcement system. No account, network, personal data or storage is needed. If a mobile file preview does not execute JavaScript, record the environment as unsupported/not run; do not mark a pass.

Automated Node unit tests and mock-DOM tests are separate evidence, not evidence of rendering, device compatibility, accessibility, or a real browser interaction. The available execution workspace lacked a browser executable and the cloud browser blocked opening the local HTML file. No browser acceptance results or screenshots have been fabricated.

## Record the test environment
- Tester/date:
- Desktop browser/version/OS:
- Desktop window size:
- Mobile browser/version/device:
- Evidence folder/screenshot IDs:
- Result options: PASS / FAIL / NOT RUN; mark each environment separately.

## Functional checks
Start from a reload and perform these in order in both environments; save evidence of each meaningful state transition. All begin NOT RUN. The status and receipt display **saved**, not unsaved, settings.

| ID | Action | Expected result | Desktop / Mobile |
|---|---|---|---|
| B01 | Open the page. | Three optional/simulation switches off; training blocked; no saved changes. Essential data labeled separately. | NOT RUN / NOT RUN |
| B02 | Turn on optional recommendations, then Save. | Training stays blocked; receipt records personalization true and telemetryTraining false. | NOT RUN / NOT RUN |
| B03 | Turn on optional AI training, without saving. | Checkbox on, but saved state remains blocked. | NOT RUN / NOT RUN |
| B04 | Save adult AI training. | Saved state permits approved telemetry; receipt telemetryTraining true and minor false. | NOT RUN / NOT RUN |
| B05 | Turn off training, then Save. | Saved state becomes blocked; receipt telemetryTraining false; recommendation choice unchanged. | NOT RUN / NOT RUN |
| B06 | Enable training again, Save, then turn on child simulation. | Draft training checkbox clears and is disabled; saved state still describes prior adult choice until Save. | NOT RUN / NOT RUN |
| B07 | Save child simulation; attempt to turn training on again. | Training blocked, disabled checkbox cannot be toggled; receipt minor true and telemetryTraining false. | NOT RUN / NOT RUN |
| B08 | Turn child simulation off and Save. | Training stays off and blocked; no automatic reenrollment. | NOT RUN / NOT RUN |
| B09 | Enable both optional choices, Save, then Reject all optional uses. | Both optional boxes off; saved state immediately blocked; receipt both false. | NOT RUN / NOT RUN |
| B10 | Reload. | Demo resets in memory to defaults and no saved receipt. No persistence is claimed. | NOT RUN / NOT RUN |

B06 identifies a limitation of the staged demo: age simulation changes become effective only on save. A real age restriction should be enforced immediately at the authoritative backend and must not depend on a user saving a draft configuration. This is a production-blocking control gap, not a claim of immediate age enforcement.

## Visual and accessibility checks

| ID | Action | Expected result | Desktop / Mobile |
|---|---|---|---|
| B11 | Review initial page at normal size and 200% zoom where supported. | Text and action labels readable; no clipping or overlap; content scrolls vertically as needed. | NOT RUN / NOT RUN |
| B12 | Use a narrow phone-width viewport, portrait and landscape. | All content and controls visible via vertical scrolling; receipt wraps; no unintended horizontal scroll. | NOT RUN / NOT RUN |
| B13 | Use Tab and Shift+Tab on a keyboard-equipped device. | Logical order, visible focus; disabled training skipped in child mode. | NOT RUN / NOT RUN |
| B14 | Use Space on checkboxes, Enter/Space on buttons. | Same outcomes as pointer interaction; no focus trap. | NOT RUN / NOT RUN |
| B15 | Use available assistive technology (e.g. VoiceOver or NVDA). | Purpose labels read correctly, disabled state exposed, saved-state updates announced; record exact behavior. | NOT RUN / NOT RUN |
| B16 | Visually compare all saved/unsaved and child-mode states. | Labels, notices, receipts and controls remain readable, visible and consistent. | NOT RUN / NOT RUN |
| B17 | On desktop where browser developer tools are available, inspect console/network while interacting. | No runtime errors and no network requests from the offline prototype. | NOT RUN / NOT RUN |

## Evidence and disposition
For each failure record steps, expected/observed result, severity, screenshot, browser, and retest outcome. If a check is not possible on a given device, mark it NOT RUN with why, not PASS. Collect at least initial, saved opt-in, saved withdrawal, child lock, and narrow-width screenshots. Close the browser gate only after targeted browser/device tests pass or documented exceptions are justified. A browser pass would still not establish legal compliance, backend enforcement, deletion/unlearning, accessibility conformance, or ISO certification. Production readiness remains HOLD.

Tester verdict: ___________________  
Open issues / next steps: ___________________  
