# Hostinger deployment

Boundary supports two private-repository deployment paths. Both avoid an external AI API, analytics service, account system and live ICC feed.

## Recommended for a public prototype: Web or Cloud hosting

This path is static and works with Hostinger's hPanel Git deployment. The workflow runs in the visitor's browser and saves demonstration state in that browser's `localStorage`. Visitors do not share a database. Clearing site data resets the session.

1. In this GitHub repository, open **Settings → Deploy keys → Add deploy key**.
2. In Hostinger hPanel, open **Websites → Manage → Git** and generate/copy the SSH public key for the site.
3. Add that public key to this repository as a read-only deploy key. Do not enable write access.
4. In Hostinger's Git screen, use `git@github.com:Jaferdecodesai/Boundary_ICC_Ignyte_Hackathon.git`, branch `main`, and leave the install path empty so Hostinger deploys to the website root (`public_html`).
5. Deploy. The repository-root `index.html` opens the static app in `web/`.
6. Enable Hostinger auto-deployment only if desired. Treat the webhook URL as a secret.

After deployment, verify: Coverage desk loads; a story can be generated and approved; Fan view records an action; Impact exports `boundary-evidence.json`; refreshing preserves the browser session.

Run the automated judge-accessibility check against the final domain:

```sh
python3 verify_deployment.py https://your-domain.example/
```

It checks the site root, browser-session prototype assets, direct MP4 demo URL, both PDFs, response types, off-site/login redirects and the 15 MB pitch limit. A passing check does not replace the final visual walkthrough or Ignyte submission receipt.

After a Git deployment, Hostinger may serve an older cached response at an unchanged URL. For the October 2026 submission, use `?v=20261005c` on the updated pitch, summary and video links and compare the returned artifact hashes with `DELIVERABLES.md` before submission.

## Full Python/SQLite mode: Hostinger VPS only

Hostinger Web and Cloud plans do not run Python applications. A VPS is required for `server.py`. The included server is a transparent competition prototype, not a hardened multi-tenant production service.

```sh
git clone git@github.com:Jaferdecodesai/Boundary_ICC_Ignyte_Hackathon.git /opt/boundary
sudo install -d -o www-data -g www-data /var/lib/boundary
cd /opt/boundary
python3 -m unittest -v
sudo -u www-data python3 server.py --port 8097 --db /var/lib/boundary/boundary.sqlite3
```

Run it under a service manager and reverse proxy only after configuring the public origin/host checks. Do not expose port 8097 directly. The static deployment above is the safer judge-facing path because it has no shared writable server state.

## Repository contents excluded from hosting

The demonstration SQLite database, Python caches, browser QA evidence, editable narration audio and generated submission ZIP are ignored. The root `.htaccess` allowlist restricts HTTP access to the static prototype assets, pitch, summary and short demo video; the Git checkout still contains source and working documents. Verify the restriction after each deployment. The pitch, summary and video remain accessible for judges.
