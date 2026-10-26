# Architecture and engineering boundaries

## Implemented

```text
Browser: coverage / studio / fan preview / impact
              │ same-origin JSON, loopback only
Python HTTP API ── Engine ── SQLite
                    │
Permission → source record → language template
                    │
               editor approval
                    │ permission rechecked
              browser fan preview → intent event → evidence export
```

No external dependencies at runtime. Static assets are bundled; generation is deterministic. SQLite transactions serialize permission checks with draft/approval mutations. Approval is idempotent. Revocation marks all of the athlete’s stories withdrawn, and renewed permission cannot silently reactivate them. Imports are validated completely before atomically replacing the demo dataset. The event trail persists but is not tamper-evident.

The Fan view now renders a publication-shaped article with original illustrative art, scorecard figures, source disclosure and editorial/demo labels. In Python/SQLite mode, approved stories also have a standalone preview page. Its read endpoint returns only display facts and checks current permission on every request; drafts and withdrawn stories return 404. The server still binds loopback and has no public authentication, so this is not a production publishing service. `web/approved-media.json` can opt an athlete into a same-site image only when path, credit, alt text, licence reference and future expiry are present. The shipped manifest is empty. This client-side gate is a display safeguard, not legal verification or secure rights enforcement. See `LIVE_DATA_AND_MEDIA.md`.

## Contracts

| Method / route | Request | Result |
|---|---|---|
| GET `/api/state` | none | athletes, coverage, stories, events, metrics, mode |
| GET `/api/rank?weight=65` | finite 0–100 weight | ranked athletes and formula |
| POST `/api/story` | athlete_id, language: en/ar/hi | draft with source ID, facts and trace |
| POST `/api/approve` | story_id | approved locally; current permission checked |
| POST `/api/consent` | athlete_id, consent: boolean | state; revocation withdraws stories |
| POST `/api/event` | story_id, action: follow/learn/watch | demo event count |
| POST `/api/import` | athletes: array | replaced demo state |
| POST `/api/reset` | empty object | synthetic starting state |
| GET `/api/export` | none | downloadable state JSON |
| GET `/api/public/story/{id}` | approved story ID | limited article data if permission remains active; otherwise 404 |
| GET `/article.html?story={id}` | approved story ID | standalone preview in Python/SQLite mode only |

Invalid JSON/values receive 400; cross-origin writes and non-loopback Host receive 403; non-JSON writes 415; empty/oversized writes 413. Runtime errors are not a production-grade observability system. Browser fetch has a 45-second timeout and visible errors. No paid inference calls means no inference charges; this does not imply zero hosting or staff costs.

## Ranking, explicit and contestable

For athlete i, Pᵢ = runs + 20 × wickets. Performance share pᵢ = Pᵢ / ΣP; exposure share eᵢ = impressions / Σimpressions. Gap in percentage points = 100(pᵢ − eᵢ). Undercoverage Uᵢ = max(0, 1 − eᵢ / pᵢ). Priority = (1 − w) × 100Pᵢ/max(P) + 100wUᵢ, w in [0,1]. Implementation rounds shares before U; guards zero denominators. Permission-off records are always sorted last and cannot create stories. Scores are not probabilities.

The “20” wicket coefficient is a demonstrator assumption, not a calibrated value. The proxy omits fielding, match context, opposition, playing opportunity and athlete narratives beyond the scorecard. It can disadvantage roles and zero-score performances. Impression comparability, bot filtering and observation windows are unresolved in the demo. Use role-normalized models, contextual features and an athlete/editor advisory process before any production allocation. Do not interpret a within-cohort gap as proof of discrimination. Existing popularity is not athlete worth. An editor makes the final choice.

## Data and safety

- Fictional names and original field illustration; no ICC logos, footage, photos, proprietary datasets or biometric/medical data are shipped.
- Imported names/body content are HTML-escaped; SQL data values are parameterized. There is no model prompt surface or model tool execution.
- Loopback bind and Host/Origin checks reduce accidental remote use; no user authentication, role separation, encryption-at-rest, signed consent or legal rights management. Anyone with access to the same machine can change demo consent. Do not use for real athlete records.
- Fan events are anonymous demo clicks, not distinct humans, verified engagement or retention. No third-party trackers.
- Consent revocation removes content from the browser preview, not existing exports, downloaded copies or an external platform.
- Accessibility intent: semantic headings/forms, focus styling, keyboard operations, no animation dependency, Arabic direction support. Full WCAG audit and fluent language review are not completed.

## Proposed production architecture — not implemented

Ingest licensed scorecards and comparable owned-channel analytics through tenant-scoped adapters. Store immutable source versions and athlete permissions with purpose, channel, duration and withdrawal mechanism. Editors select a story opportunity; a bounded generation service retrieves only allowlisted records, treats retrieved text as untrusted data, and produces JSON claims mapped to source IDs. Validate numbers deterministically, prohibit invented quotes or sensitive inferences, and route unsupported claims to manual drafting. Permission, factual review, language review and human approval gate every publishing operation.

Use an authenticated editor service, Postgres tenant isolation, queued jobs, per-tenant quotas, bounded retries, cached approved translations and a transactional publish outbox. Check permission again at dispatch; support takedown hooks and record failures. Keep model credentials server-side. Add audit retention, encryption, backup recovery and data access controls before any real pilot. No autonomous social publishing. Vendor/model choice is deliberately deferred; the user requested a keyless prototype.

## Proposed evaluation and efficiency

Version templates, source snapshots and evaluation cases. Require zero numeric mismatches in a fixed regression set, no unauthorized publishing in revocation/race tests, and human language approval before pilot release. Record rejection rates by language and role; do not use a single quality average to hide failures. Test source tampering, missing facts, prompt injection if an LLM is introduced, timeouts and partial publication failures.

Run cheap deterministic ranking first, generate only selected drafts, reuse approved artifacts, and avoid video generation in the default workflow. Measure processing time, bytes transferred and infrastructure/model usage per approved story; no carbon-saving claim is made. Cross-sport portability requires new sport-specific schemas and calibrated ranking—not merely relabeling cricket runs.
