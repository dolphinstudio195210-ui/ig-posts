#!/usr/bin/env python3
"""Publish an image post or a carousel (2-10 images) to Instagram.

Images are committed to this repo under img/ with git (the cloud sandbox proxy blocks API writes)
and served by GitHub Pages. Secrets come from environment variables only:
  IG_USER_ID, IG_ACCESS_TOKEN, PAGES_BASE_URL

Usage: python scripts/post.py --image work/card-1.jpg [work/card-2.jpg ...] --caption-file work/caption.txt
                              [--dry-run] [--no-publish]
  --dry-run     print the planned URLs only
  --no-publish  upload and create the Instagram containers, but do not publish (for testing)
"""
import argparse
import csv
import datetime
import json
import os
import shutil
import subprocess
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


def wait_finished(cid, token):
    for _ in range(30):
        st = json.loads(http("GET", f"{API}/{cid}?fields=status_code&access_token={urllib.parse.quote(token)}")[1])
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") == "ERROR":
            sys.exit("Container processing failed")
        time.sleep(3)
    sys.exit("Container did not finish in time")


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git {args[0]} failed: {(r.stdout + r.stderr)[:300]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True, nargs="+")
    ap.add_argument("--caption-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-publish", action="store_true")
    a = ap.parse_args()

    if not 1 <= len(a.image) <= 10:
        sys.exit("Need 1 to 10 images")
    caption = open(a.caption_file, encoding="utf-8").read().strip()
    if len(caption) > 2200:
        sys.exit("Caption longer than 2200 characters")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    names = [f"img/{stamp}-{i + 1}.jpg" for i in range(len(a.image))]
    base = need("PAGES_BASE_URL").rstrip("/")
    urls = [f"{base}/{n}" for n in names]
    for u in urls:
        print("Image URL will be:", u)
    if a.dry_run:
        print("Dry run: nothing uploaded or posted.")
        return

    ig_id, token = need("IG_USER_ID"), need("IG_ACCESS_TOKEN")

    # 1) commit the images with git and push to main
    os.makedirs("img", exist_ok=True)
    for src, n in zip(a.image, names):
        shutil.copyfile(src, n)
    git("config", "user.email", "ig-poster@users.noreply.github.com")
    git("config", "user.name", "ig-poster")
    git("add", *names)
    git("commit", "-m", f"add images {stamp}")
    git("push", "origin", "HEAD:main")

    # 2) wait until Pages serves every image
    for u in urls:
        for _ in range(40):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=20) as r:
                    if r.status == 200:
                        break
            except Exception:
                pass
            time.sleep(6)
        else:
            sys.exit(f"Pages did not serve {u} within 4 minutes")

    # 3) create container(s)
    if len(urls) == 1:
        cid = form(f"{API}/{ig_id}/media", {"image_url": urls[0], "caption": caption, "access_token": token})["id"]
    else:
        kids = []
        for u in urls:
            k = form(f"{API}/{ig_id}/media", {"image_url": u, "is_carousel_item": "true", "access_token": token})["id"]
            wait_finished(k, token)
            kids.append(k)
        cid = form(f"{API}/{ig_id}/media", {
            "media_type": "CAROUSEL", "children": ",".join(kids), "caption": caption, "access_token": token,
        })["id"]
    wait_finished(cid, token)

    if a.no_publish:
        print("No-publish mode: containers created OK, nothing published. container id =", cid)
        return

    # 4) publish
    media_id = form(f"{API}/{ig_id}/media_publish", {"creation_id": cid, "access_token": token})["id"]

    # 5) log (no secrets)
    os.makedirs("data", exist_ok=True)
    log = "data/posts_log.csv"
    new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time_utc", "media_id", "image_url", "caption"])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), media_id,
                    " ".join(urls), caption.replace("\n", " / ")])
    print("Published. media id =", media_id)

    # best-effort: push the log; the post is already live so a failure here is not fatal
    for cmd in (["git", "add", log], ["git", "commit", "-m", "update posts log"],
                ["git", "pull", "--rebase", "origin", "main"], ["git", "push", "origin", "HEAD:main"]):
        if subprocess.run(cmd, capture_output=True).returncode != 0:
            print("Log push step failed (non-fatal):", " ".join(cmd[:2]))
            break


if __name__ == "__main__":
    main()
