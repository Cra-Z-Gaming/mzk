"""Writes library.json: a list of every audio and image file tracked in this repo.

MZK downloads this one small file instead of asking the GitHub API for the file list,
so a school full of people opening MZK at once can't run into GitHub's rate limit.
Run by .github/workflows/library.yml. You can also run it yourself: python3 .github/scripts/build_library.py
"""
import json
import os
import re
import subprocess
import sys

# keep these in sync with the AUDIO and IMG patterns near the top of MZK's script
AUDIO = re.compile(r"\.(mp3|wav|ogg|flac|m4a|aac|opus|weba)$", re.I)
IMG = re.compile(r"\.(jpe?g|png|webp|gif|avif)$", re.I)

listing = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8")

files = []
for path in filter(None, listing.split("\0")):
    if AUDIO.search(path) or IMG.search(path):
        files.append({"path": path, "size": os.path.getsize(path)})
files.sort(key=lambda f: f["path"])

if not files:
    sys.exit("No audio or image files found - refusing to publish an empty library.json")

with open("library.json", "w", encoding="utf-8", newline="\n") as fh:
    json.dump({"v": 1, "count": len(files), "files": files}, fh, ensure_ascii=False, separators=(",", ":"))
    fh.write("\n")

print(f"library.json: {len(files)} files")
