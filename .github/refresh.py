#!/usr/bin/env python3
"""Point the site at the latest Yajes Plus release.

Reads the latest release of samie3/YajesPlus- (its update.json and .msi asset), then rewrites
release.json and every data-rel marker in the site's HTML. Run from the site root. No arguments.
Used by .github/workflows/pages.yml before each deploy, so the download button always serves
the newest installer.
"""
import json, os, re, sys, urllib.request

API = "https://api.github.com/repos/samie3/YajesPlus-/releases/latest"

def get(url):
    h = {"User-Agent": "yajes-plus-site", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN") and url.startswith("https://api.github.com"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
        return r.read()

rel = json.loads(get(API))
msi = next(a for a in rel["assets"] if a["name"].lower().endswith(".msi"))
upd = next((a for a in rel["assets"] if a["name"] == "update.json"), None)
sha = ""
version = rel["tag_name"].lstrip("v")
if upd:
    u = json.loads(get(upd["browser_download_url"]))
    if u.get("url") == msi["browser_download_url"]:
        sha = u.get("sha256", "")
    version = u.get("version", version)
new = {"version": version, "msi_name": msi["name"], "msi_url": msi["browser_download_url"],
       "size": msi["size"], "sha256": sha, "published": rel["published_at"]}
old = json.load(open("release.json"))
if not re.fullmatch(r"\d+(\.\d+){1,3}", new["version"]) or new["size"] < 1_000_000:
    sys.exit("refusing suspicious release data: %r" % new)

mb = new["size"] / 1048576
subs = [
    (r'(data-rel="version">)[^<]*(<)', r"\g<1>%s\g<2>" % new["version"]),
    (r'(data-rel="size-en">)[^<]*(<)', r"\g<1>%.1f MB\g<2>" % mb),
    (r'(data-rel="size-ar">)[^<]*(<)', r"\g<1>%.1f ميجابايت\g<2>" % mb),
    (r'(data-rel="sha256">)[^<]*(<)', r"\g<1>%s\g<2>" % new["sha256"]),
    (r'("softwareVersion": ")[^"]*(")', r"\g<1>%s\g<2>" % new["version"]),
]
changed = 0
for root, _, files in os.walk("."):
    if root.startswith("./.git"):
        continue
    for f in files:
        if not f.endswith(".html"):
            continue
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8").read()
        t = s.replace(old["msi_url"], new["msi_url"])
        for a, b in subs:
            t = re.sub(a, b, t)
        if t != s:
            open(p, "w", encoding="utf-8").write(t)
            changed += 1
json.dump(new, open("release.json", "w"), indent=1)
print("release", new["version"], new["msi_name"], new["size"], "files changed:", changed)
