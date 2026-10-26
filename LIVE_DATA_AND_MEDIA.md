# Live data and editorial media: release gates

Boundary now links editors to the official [ICC fixtures and results page](https://www.icc-cricket.com/fixtures-results). That link does **not** ingest, cache or republish ICC match data. The current public deployment still uses fictional scorecards and simulated permissions. The fan article is a browser preview, not an ICC publication or cross-device delivery service.

## Why a public webpage is not a data licence

The [ICC website terms](https://www.icc-cricket.com/about/the-icc/legal-notices/website-terms-of-use) reserve rights in site text, data, images and other material. They permit limited personal-use extracts and require a licence for commercial reuse. They also restrict separate use of photos and graphics. Public visibility of a scorecard or athlete photo does not itself authorise Boundary to scrape, store, rehost or republish it. The ICC Online Media Zone has separate terms for eligible users; those terms should not be assumed to cover this product.

## What is implemented now

- The fan preview has a full article hierarchy: headline, byline/date, original illustration, sourced performance figures, source disclosure, editorial note and fan actions. Python/SQLite mode also serves an approved story at a standalone preview URL, withholding it when permission changes. This development server is loopback-only; a public fan URL needs authenticated hosting and a production publishing service.
- `web/approved-media.json` is an empty manifest. If the rights holder provides a licensed image for a named athlete, a developer can place it under `web/approved-media/` and record the relative path, meaningful `alt`, visible `credit`, `rights_id`, and ISO `expires_on` date in the manifest. The browser rejects external URLs and expired or incomplete manifest entries, and falls back to original Boundary artwork. This is a presentation guard, **not** a rights-management service or proof of permission.
- A link opens the current ICC match centre in a new tab. Scores remain on the ICC site.

Example manifest entry after rights clearance:

```json
{
  "athlete-id": {
    "src": "approved-media/athlete-id.webp",
    "alt": "Athlete bowling in a match",
    "credit": "Credit required by the supplied licence",
    "rights_id": "LICENCE-REFERENCE",
    "expires_on": "2027-12-31"
  }
}
```

Do not put an ICC site image in this folder merely because it can be downloaded or hotlinked. A production system must store signed permissions, territory/channel limits, takedown status, and an audit trail server-side; it must revoke delivery and purge caches when rights expire or are withdrawn.

## Required for a genuine ICC pilot

1. An ICC-approved scorecard API/feed or written licence specifying data fields, refresh rate, storage, display, retention and reuse rights. The public website is not a substitute.
2. A documented schema for match ID, source version, update timestamp, innings, player ID, runs, balls, wickets, dismissals, fielding, result and match context. Use an immutable source snapshot per draft; corrected scorecards must trigger review.
3. An authorised audience-exposure feed with consistent channels and time windows. Without it, Boundary can list performances but cannot make a defensible undercoverage comparison.
4. Athlete/asset permission records and approved image files, with licence ID, credit, permitted channels, expiry and withdrawal path.
5. Authenticated editor roles, human fact and language review, ICC-approved publishing integration, public article URLs, analytics consent and takedown operations. Static browser storage is not sufficient.

Until these gates are met, present Boundary as a working **editorial workflow prototype**, not a live ICC-data or photograph-powered product. Do not treat its fictional approval or fan clicks as live engagement.
