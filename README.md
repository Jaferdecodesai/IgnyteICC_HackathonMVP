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

1. Coverage desk: compare Amina’s 22.69% performance-proxy share with 4.37% exposure share. Move the weight slider; order changes. The proxy is illustrative, not validated fairness or talent measurement.
2. Story studio: generate an English draft for Amina. Inspect source ID and match numbers. Create Arabic/Hindi variants. Arabic is right-to-left; fluent review is still needed.
3. Approve a draft. Fan view shows a publication-shaped article with original cricket artwork, source disclosure, and a performance summary, but it is still a browser preview. In Python/SQLite mode, approved stories also have a standalone preview URL that becomes unavailable on consent withdrawal. This is a loopback-only demonstration, not public fan delivery. Follow/learn/watch buttons record demo intent, not real subscriptions.
4. Impact: inspect action counts and export JSON evidence. Repeated clicks are not unique fans or causal impact.
5. Return to Amina in the studio and turn permission off. Previously approved stories disappear from Fan view. Restoring permission does not revive old drafts; generate a new one.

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
