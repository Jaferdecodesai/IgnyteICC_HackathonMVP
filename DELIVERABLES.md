# Boundary local submission package

Built and checked on 5 October 2026 (Asia/Dubai).

| Artifact | Purpose | Verified |
|---|---|---|
| `Boundary-Pitch.pdf` | Portal deck; 5 slides | 1,206,127 bytes; all five pages rendered and reviewed; text extracted |
| `Boundary-Summary.pdf` | One-page summary | 44,153 bytes; rendered and reviewed |
| `Boundary-Demo.mp4` | Narrated prototype walkthrough | 100.438 seconds, 2,361,126 bytes; H.264 video + AAC audio; natural Indian-English female narration; key frames visually checked |
| `server.py`, `engine.py`, `web/` | Local working prototype | launched at 127.0.0.1:8097 and exercised in the browser |
| `test_engine.py` | Workflow tests | 8 passed on 5 October 2026 |
| `build_assets.py` | Editable layout source | regenerates PDF pitch, summary and walkthrough frames |
| `evidence/` | Browser screenshots | coverage, draft, approval, fan, impact, Arabic RTL, takedown and mobile |

SHA-256 of final portal artifacts:

```text
0a1b6d61bac8a29decb907ebe2be4ad60d730fb5828ecdf993d07b9eeec6a790  Boundary-Pitch.pdf
245a57e7b666cf66a81414009b5967ed99be67cd5ec663df0839493691d74e75  Boundary-Summary.pdf
2686c36d89ba4bd1d993cec6fc9f1761d2ad7456a2fc14b93d098018f93cf67c  Boundary-Demo.mp4
```

The video is a narrated sequence of actual local screenshots, not a live screen recording. The static prototype and video are judge-accessible at https://boundary.aqionlabs.com/web/ and https://boundary.aqionlabs.com/Boundary-Demo.mp4. The hosted video and PDFs matched the local SHA-256 hashes on 5 October 2026. Source code remains in the private GitHub repository; no Ignyte submission receipt exists. Confirm current portal requirements after sign-in.
