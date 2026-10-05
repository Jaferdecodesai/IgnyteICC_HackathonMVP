#!/usr/bin/env python3
"""Verify that a Hostinger deployment is reachable by competition judges."""

import argparse
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

MAX_DECK_BYTES = 15 * 1024 * 1024


def fetch(url, sample_bytes=8192):
    request = Request(
        url,
        headers={
            "User-Agent": "Boundary-Deployment-Check/1.0",
            "Range": f"bytes=0-{sample_bytes - 1}",
        },
    )
    with urlopen(request, timeout=20) as response:
        content_range = response.headers.get("Content-Range")
        total_length = content_range.rsplit("/", 1)[-1] if content_range and "/" in content_range else response.headers.get("Content-Length")
        return {
            "status": response.status,
            "url": response.geturl(),
            "type": response.headers.get_content_type(),
            "length": total_length,
            "data": response.read(sample_bytes),
        }


def same_site(expected, actual):
    left = (urlparse(expected).hostname or "").removeprefix("www.")
    right = (urlparse(actual).hostname or "").removeprefix("www.")
    return left == right


def check(base_url, version=None):
    targets = {
        "site root": ("", "text/html"),
        "prototype": ("web/", "text/html"),
        "browser engine": ("web/static-engine.js", "javascript"),
        "application": ("web/app.js", "javascript"),
        "stylesheet": ("web/styles.css", "text/css"),
        "demo video": ("Boundary-Demo.mp4", "video/mp4"),
        "pitch": ("Boundary-Pitch.pdf", "application/pdf"),
        "editable pitch": ("Boundary-Pitch.html", "text/html"),
        "summary": ("Boundary-Summary.pdf", "application/pdf"),
    }
    failures = []
    results = {}
    for name, (path, expected_type) in targets.items():
        url = urljoin(base_url, path)
        if version:
            url += f"?v={version}"
        try:
            result = fetch(url)
            results[name] = result
            media_type = result["type"]
            type_ok = expected_type in media_type or (
                expected_type == "javascript" and media_type in {"application/javascript", "text/javascript"}
            )
            if result["status"] not in {200, 206}:
                failures.append(f"{name}: HTTP {result['status']}")
            if not same_site(base_url, result["url"]):
                failures.append(f"{name}: redirected off-site to {result['url']}")
            if not type_ok:
                failures.append(f"{name}: expected {expected_type}, received {media_type}")
            print(f"PASS  {name:16} HTTP {result['status']}  {media_type}  {result['url']}")
        except (HTTPError, URLError, TimeoutError) as error:
            failures.append(f"{name}: {error}")
            print(f"FAIL  {name:16} {error}")

    if "site root" in results and b"web/" not in results["site root"]["data"]:
        failures.append("site root: does not point visitors to the web prototype")
    if "prototype" in results and b"Boundary" not in results["prototype"]["data"]:
        failures.append("prototype: Boundary title/content was not found")
    if "browser engine" in results and b"boundary-demo-v1" not in results["browser engine"]["data"]:
        failures.append("browser engine: browser-session API was not found")
    if "demo video" in results and results["demo video"]["data"][4:8] != b"ftyp":
        failures.append("demo video: response does not begin with an MP4 signature")
    for name in ("pitch", "summary"):
        if name in results and not results[name]["data"].startswith(b"%PDF"):
            failures.append(f"{name}: response does not begin with a PDF signature")
    pitch_length = results.get("pitch", {}).get("length")
    if pitch_length and int(pitch_length) > MAX_DECK_BYTES:
        failures.append(f"pitch: {pitch_length} bytes exceeds the verified 15 MB portal limit")

    if failures:
        print("\nDeployment verification failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("\nDeployment verification passed. The prototype, video and submission PDFs are judge-accessible.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="HTTPS site root, for example https://boundary.example.com/")
    parser.add_argument("--version", help="Optional cache-busting release label for every checked URL")
    parser.add_argument("--allow-loopback", action="store_true", help="Allow localhost for repository smoke tests only")
    args = parser.parse_args()
    parsed = urlparse(args.url)
    is_loopback = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (args.allow_loopback and parsed.scheme == "http" and is_loopback):
        parser.error("Use an HTTPS public URL. --allow-loopback permits HTTP only for localhost smoke tests.")
    base_url = args.url if args.url.endswith("/") else args.url + "/"
    sys.exit(check(base_url, args.version))


if __name__ == "__main__":
    main()
