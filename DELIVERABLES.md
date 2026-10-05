# Boundary submission package

Built and checked on 5 October 2026 (Asia/Dubai).

| Artifact | Purpose | Verified |
|---|---|---|
| `Boundary-Pitch.pdf` | Portal deck; 5 slides | 1,205,952 bytes; all five pages rendered and reviewed |
| `Boundary-Pitch.html` | Browser presentation source | five responsive slides, keyboard and touch navigation |
| [Figma Slides deck](https://www.figma.com/slides/3DfcSPFexBgWLw64xd90fs) | Editable visual deck | five slides created and visually checked |
| `Boundary-Summary.pdf` | One-page summary | 44,076 bytes; rendered and reviewed |
| `Boundary-Demo.mp4` | Narrated prototype walkthrough | 105.861 seconds, 2,095,674 bytes; H.264 video + AAC audio; Indian-English female narration |
| `server.py`, `engine.py`, `web/` | Working prototype | publicly hosted browser demo; development mode also exercised |
| `test_engine.py` | Workflow tests | 8 passed on 5 October 2026 |
| `build_assets.py` | Editable layout source | regenerates PDF pitch, summary and walkthrough frames |
| `evidence/` | Browser screenshots | coverage, draft, approval, fan, impact, Arabic RTL, takedown and mobile |

SHA-256 of final portal artifacts:

```text
526ec018d53ffd8960927e4b7d1e6f8883089f43d5609061aadc0045105c4c73  Boundary-Pitch.pdf
f0821a566a04083f885cf2250c5095bdc53167da43453a9eb6eef112d9167cd9  Boundary-Summary.pdf
7666c582e2a8900c9decbd052b580bcf9398cfdac44375a17b7861cd8a3fccea  Boundary-Demo.mp4
```

The video is a narrated sequence of actual prototype screenshots, not a live screen recording. The public demo is at https://boundary.aqionlabs.com/web/. After deployment, verify that the hosted video, PDFs and HTML pitch match this package. Source code remains in the private GitHub repository; no Ignyte submission receipt exists. Confirm current portal requirements after sign-in.
