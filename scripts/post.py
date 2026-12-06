#!/usr/bin/env python3
"""Publish an image post to Instagram.

The image is committed to this repo under img/ (served by GitHub Pages from the main branch root),
then published via the Instagram API. Secrets come from environment variables only:
  IG_USER_ID, IG_ACCESS_TOKEN, GITHUB_TOKEN, GITHUB_REPO (owner/name), PAGES_BASE_URL

Usage: python scripts/post.py --image work/card.jpg --caption-file work/caption.txt [--dry-run]
"""
import argparse
import base64
import csv
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# System-user tokens from the unified login flow only work on graph.facebook.com
API = "https://graph.facebook.com/v21.0"


def need(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"Missing environment variable {name}")
    return v


def http(method, url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        # print status and a short body, never the request (it may carry tokens)
        sys.exit(f"HTTP {e.code} from {urllib.parse.urlparse(url).netloc}: {e.read()[:300].decode('utf-8', 'replace')}")


def form(url, fields):
    return json.loads(http("POST", url, urllib.parse.urlencode(fields).encode())[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--caption-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    caption = open(a.caption_file, encoding="utf-8").read().strip()
    if len(caption) > 2200:
        sys.exit("Caption longer than 2200 characters")

    name = "img/" + datetime.datetime.utcnow().strftime("%Y%m%d-%H%M%S") + ".jpg"
    base = need("PAGES_BASE_URL").rstrip("/")
    public_url = f"{base}/img/{name.split('/')[-1]}"
    print("Image URL will be:", public_url)
    if a.dry_run:
        print("Dry run: nothing uploaded or posted.")
        return

    ig_id, token = need("IG_USER_ID"), need("IG_ACCESS_TOKEN")
    gh_token, repo = need("GITHUB_TOKEN"), need("GITHUB_REPO")

    # 1) commit the image via the GitHub Contents API
    body = json.dumps({
        "message": f"add {name}",
        "content": base64.b64encode(open(a.image, "rb").read()).decode(),
    }).encode()
    http("PUT", f"https://api.github.com/repos/{repo}/contents/{name}", body, {
        "Authorization": f"Bearer {gh_token}", "User-Agent": "ig-poster",
        "Accept": "application/vnd.github+json", "Content-Type": "application/json",
    })

    # 2) wait until Pages serves it
    for _ in range(40):
        try:
            with urllib.request.urlopen(urllib.request.Request(public_url, method="HEAD"), timeout=20) as r:
                if r.status == 200:
                    break
        except Exception:
            pass
        time.sleep(6)
    else:
        sys.exit("Pages did not serve the image within 4 minutes")

    # 3) create container, wait, publish
    cid = form(f"{API}/{ig_id}/media", {"image_url": public_url, "caption": caption, "access_token": token})["id"]
    for _ in range(20):
        st = json.loads(http("GET", f"{API}/{cid}?fields=status_code&access_token={urllib.parse.quote(token)}")[1])
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            sys.exit("Container processing failed")
        time.sleep(3)
    media_id = form(f"{API}/{ig_id}/media_publish", {"creation_id": cid, "access_token": token})["id"]

    # 4) log (no secrets)
    os.makedirs("data", exist_ok=True)
    log = "data/posts_log.csv"
    new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time_utc", "media_id", "image_url", "caption"])
        w.writerow([datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), media_id, public_url, caption.replace("\n", " / ")])
    print("Published. media id =", media_id)


if __name__ == "__main__":
    main()
