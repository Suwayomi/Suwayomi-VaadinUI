"""Preview or stage the latest stable VaadinUI release in a Flathub manifest."""

import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen


APP_ID = "online.hatsune_miku.tachidesk-vaadinui"
UPSTREAM = "Suwayomi/Suwayomi-VaadinUI"
DOWNLOAD = f"https://github.com/{UPSTREAM}/releases/download"
RAW = f"https://raw.githubusercontent.com/{UPSTREAM}/refs/tags"
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
JAR = "Tachidesk-VaadinUI.jar"
METADATA = tuple(f"{APP_ID}.{suffix}" for suffix in ("desktop", "appdata.xml", "png"))


def exactly_one(items, label):
    matches = list(items)
    if len(matches) != 1:
        raise ValueError(f"Expected one {label}; found {len(matches)}")
    return matches[0]


def version_key(version):
    return tuple(map(int, version.split(".")))


def update_manifest(original, release, download_sha256):
    tag = release["tagName"]
    if release["isDraft"] or release["isPrerelease"] or not re.fullmatch(f"v{VERSION}", tag):
        raise ValueError(f"Not a published stable release: {tag}")
    version = tag[1:]
    manifest = json.loads(original)
    if manifest.get("app-id") != APP_ID:
        raise ValueError("Unexpected Flatpak app ID")
    module = exactly_one((m for m in manifest["modules"] if m.get("name") == "Tachidesk-VaadinUI"), "app module")
    sources = {
        name: exactly_one((s for s in module["sources"] if s.get("dest-filename") == name), name)
        for name in (JAR, *METADATA)
    }
    installed = re.fullmatch(
        rf"{re.escape(DOWNLOAD)}/v({VERSION})/Tachidesk-VaadinUI-\1\.jar", sources[JAR]["url"]
    )
    if installed is None or any(s.get("type") != "file" for s in sources.values()):
        raise ValueError("Unexpected manifest source format")
    if version_key(installed[1]) > version_key(version):
        raise ValueError(f"Refusing to downgrade from {installed[1]} to {version}")

    jar_name = f"Tachidesk-VaadinUI-{version}.jar"
    asset = exactly_one((a for a in release["assets"] if a.get("name") == jar_name), "release JAR")
    jar_url = f"{DOWNLOAD}/{tag}/{jar_name}"
    digest = re.fullmatch(r"sha256:([0-9a-f]{64})", asset.get("digest") or "")
    if asset.get("url") != jar_url or asset.get("state") != "uploaded" or digest is None:
        raise ValueError(f"Missing or unexpected asset URL, state, or SHA-256 for {jar_name}")
    sources[JAR].update(url=jar_url, sha256=digest[1])
    for name in METADATA:
        url = f"{RAW}/{tag}/linux/flatpak/{name}"
        sources[name].update(url=url, sha256=download_sha256(url))
    updated = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    # Don't rewrite an already-current manifest merely to reformat it.
    return original if manifest == json.loads(original) else updated


def download_sha256(url):
    with urlopen(url, timeout=30) as response:
        return hashlib.file_digest(response, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--expected-tag", default="", help="Skip if the release event is not for the latest stable tag")
    parser.add_argument("--write", action="store_true", help="Write the local manifest after producing the diff")
    args = parser.parse_args()

    release = json.loads(subprocess.check_output([
        "gh", "release", "view", "--repo", UPSTREAM, "--json", "tagName,isDraft,isPrerelease,assets",
    ]))
    if args.expected_tag and release["tagName"] != args.expected_tag:
        print(f"Skipping {args.expected_tag}: latest release is {release['tagName']}.")
        return
    original = args.manifest.read_text(encoding="utf-8")
    updated = update_manifest(original, release, download_sha256)
    if original == updated:
        print(f"Manifest is already current for {release['tagName']}.")
        return
    print("".join(difflib.unified_diff(original.splitlines(keepends=True), updated.splitlines(keepends=True),
                                      fromfile=f"a/{args.manifest.name}", tofile=f"b/{args.manifest.name}")), end="")
    if args.write:
        args.manifest.write_text(updated, encoding="utf-8", newline="\n")
        if output := os.environ.get("GITHUB_OUTPUT"):
            with open(output, "a", encoding="utf-8") as stream:
                print(f"tag={release['tagName']}", file=stream)


if __name__ == "__main__":
    main()
