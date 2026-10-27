# Boundary

An athlete-permission-led editorial desk that finds overlooked women’s-sport performances, assembles source-linked multilingual stories, requires editorial approval, and records demo fan intent.

**Working competition prototype, deployed as a static browser demo at https://boundary.aqionlabs.com/web/.** All starting athletes, teams, scores, impressions and permissions are fictional. English, Arabic and Hindi drafts use deterministic templates. No ICC feeds, model inference, subscriptions or publishing services are used by the app. The Coverage desk links to ICC's official match centre; it does not copy its data.

## Run

Python 3.10+; no pip/npm installation required for the application.

```sh
cd "/Users/user/Documents/ChatGPT/Ignite Challenges/icc-boundary"
python3 server.py --port 8097
```

Open [Boundary on this computer](http://127.0.0.1:8097). Keep the terminal running. Stop with Ctrl+C. If the port is busy use `--port 8098`. SQLite persists drafts, permissions and events in `boundary.sqlite3`; `--db /path/to/demo.sqlite3` selects another database on this machine. Do not expose this development server to the internet.

For Hostinger, see `HOSTINGER_DEPLOYMENT.md`. Standard Web/Cloud hosting uses the browser-session static fallback in `web/static-engine.js`; each visitor gets an isolated demonstration session in their browser. Hostinger VPS can run the Python/SQLite mode.

## Three-minute evaluation

1. Coverage desk: choose one of three fictional past matches, newest first. The athletes and story shortlist recalculate for that match. Open the performance-calculator explanation, then move the weight slider. The proxy is illustrative, not a validated fairness or talent measure.
2. Story studio: generate a draft, inspect its scorecard source, and edit the headline, standfirst, byline, paragraphs, quote and image caption. You can attach one original supporting image in this browser. Arabic is right-to-left; fluent review is still needed.
3. Fan view: select a draft or approved story and open its standalone, publication-shaped demo article with original fictional-cricketer artwork. An editor must approve a draft before demo fan actions are enabled. On static hosting, each visitor's stories and supporting images stay in that browser; a story URL will not show that browser's draft on another device. This is not public fan delivery or an ICC publication. Follow/learn/watch buttons record demo intent, not real subscriptions.
4. Impact: inspect action counts and export JSON evidence. Repeated clicks are not unique fans or causal impact.
5. Return to the athlete in Story studio and turn demo permission off. Previously approved stories disappear from Fan view. Restoring permission does not revive withdrawn drafts; generate a new one. See [DEMO_WORKFLOW.md](DEMO_WORKFLOW.md) for the full demo boundary.

## Test

```sh
python3 -m unittest -v
node --check web/app.js
node --check web/static-engine.js
```

After Hostinger deployment, run `python3 verify_deployment.py https://your-domain.example/` to confirm the public prototype, direct video and submission PDFs are reachable without login.

Tests use temporary databases; they do not alter your demonstration session. Browser QA captures of the primary flow are in `evidence/`.

## Import

Impact → Import synthetic dataset accepts a JSON array or `{ "athletes": [...] }`. Import replaces the current demo cohort and removes its stories/events after confirmation. Export first if you want to retain that session. Keep inputs synthetic; do not import personal or licensed competition data without authority. Imported figures are uploader-provided, not independently verified. Maximum request body 64 KiB; 2–100 records.

Each record requires `id`, `name`, `team`, `role` strings; `runs`, `balls`, `wickets`, `impressions` nonnegative integers; `consent` boolean. Wickets: 0–10. IDs must be unique letters/numbers/hyphens/underscores. Example in `sample-import.json`.

## Package guide

- `Boundary-Pitch.pdf`: five-slide overview and pitch.
- `Boundary-Pitch.html`: responsive browser presentation with keyboard and touch navigation.
- [Editable Figma Slides deck](https://www.figma.com/slides/3DfcSPFexBgWLw64xd90fs): five-slide design source.
- `Boundary-Summary.pdf`: one-page summary.
- `Boundary-Demo.mp4`: narrated prototype walkthrough, under three minutes.
- `DEMO_SCRIPT.md`: text equivalent and narration.
- `PORTAL_SUBMISSION_COPY.md`: paste-ready entry text with incomplete fields identified.
- `ARCHITECTURE.md`: contracts, formula, limits and production path.
- `LIVE_DATA_AND_MEDIA.md`: ICC website-rights boundary, authorised feed requirements, and photo-manifest workflow.
- `RESEARCH_AND_PILOT.md`: sources, differentiation, proposed validation and business model.
- `SUBMISSION_CHECKLIST.md`: remaining owner-only submission actions.
- `COMPLETION_AUDIT.md`: requirement-by-requirement evidence and unresolved submission gates.
- `build_assets.py`: editable document-generation source; ReportLab/Pillow needed to regenerate PDFs.
- `evidence/`: actual browser captures and visual QA outputs.

No existing Canvas file was available to edit. New submission artifacts are provided. No entry has been uploaded or submitted. The demo video is accessible at https://boundary.aqionlabs.com/Boundary-Demo.mp4; the owner must confirm that this link is acceptable to the Ignyte portal and submit the entry.
