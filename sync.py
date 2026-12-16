"""Mirror the upstream CPAMP v2 Panel Lite asset without executing it."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

UPSTREAM = "cpamp-hq/cpamp"
MIRROR = "AkkunYo/cpamp-v2-panel"
PANEL = "management.html"
TAG = re.compile(r"v2\.(\d+)\.(\d+)(?:-beta\.(\d+))?", re.ASCII)


def version(tag):
    minor, patch, beta = TAG.fullmatch(tag).groups()
    return int(minor), int(patch), beta is None, int(beta or 0)


def newest(repo):
    # GitHub's /latest excludes upstream betas. Compare numeric versions,
    # including beta.10 > beta.9 and the final release > any same-version beta.
    releases = json.loads(subprocess.check_output([
        "gh", "api", f"repos/{repo}/releases?per_page=100",
    ]))
    candidates = (r for r in releases if not r["draft"] and TAG.fullmatch(r["tag_name"]))
    return max(candidates, key=lambda r: version(r["tag_name"]), default=None)


def asset(release, name):
    matches = [a for a in release["assets"] if a["name"] == name and a["state"] == "uploaded"]
    if len(matches) != 1:
        raise ValueError(f"Missing or ambiguous {name} in {release['tag_name']}")
    return matches[0]


def verify_asset(release, directory, name, max_size):
    entry = asset(release, name)
    path = directory / name
    if not 0 < entry["size"] == path.stat().st_size <= max_size:
        raise ValueError(f"Unexpected size for {name}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if "sha256:" + digest != entry["digest"]:
        raise ValueError(f"GitHub digest mismatch for {name}")
    return digest


def verify(release, directory):
    verify_asset(release, directory, "checksums.txt", 1024 * 1024)
    checksums = (directory / "checksums.txt").read_text(encoding="utf-8")
    digest = verify_asset(release, directory, PANEL, 50 * 1024 * 1024)
    expected = re.findall(r"^([0-9a-f]{64})[ \t]+\*?management\.html\r?$", checksums, re.M)
    if expected != [digest]:
        raise ValueError("Upstream checksums.txt does not uniquely verify management.html")
    return digest


def needs_release(source, current):
    if current is None or version(source["tag_name"]) > version(current["tag_name"]):
        return True
    if source["tag_name"] != current["tag_name"]:
        raise ValueError("Refusing to downgrade the mirror")
    digest = asset(source, PANEL)["digest"]
    if not digest or digest != asset(current, PANEL)["digest"]:
        raise ValueError("Panel changed under an existing tag. Review manually.")
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="Publish new verified versions")
    args = parser.parse_args()
    source = newest(UPSTREAM)
    if source is None:
        raise ValueError("No upstream v2 release found")
    tag = source["tag_name"]
    if args.publish and not needs_release(source, newest(MIRROR)):
        print(f"{tag} already mirrored with matching digest")
        return
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run([
            "gh", "release", "download", tag, "--repo", UPSTREAM, "--dir", directory,
            "--pattern", PANEL, "--pattern", "checksums.txt",
        ], check=True)
        digest = verify(source, Path(directory))
        print(f"Verified {tag}  SHA-256 {digest}", flush=True)
        if args.publish:
            publish(source, Path(directory) / PANEL, digest)


def publish(source, path, digest):
    tag = source["tag_name"]
    channel = "Beta 预发布版" if source["prerelease"] or "-beta." in tag else "正式版"
    notes = (
        f"原样镜像 [CPAMP {tag}](https://github.com/{UPSTREAM}/releases/tag/{tag})"
        f" 的单文件轻量面板。上游版本为 **{channel}**。\n\n"
        "本仓库使用 Latest 标记供 CPA 自动更新。\n\n"
        f"`management.html` SHA-256\n\n`{digest}`\n\n"
        f"[上游 MIT 许可证](https://github.com/{UPSTREAM}/blob/{tag}/LICENSE)"
    )
    subprocess.run([
        "gh", "release", "create", tag, str(path), "--repo", MIRROR,
        "--latest", "--title", f"CPAMP Panel Lite {tag} · {channel}", "--notes", notes,
    ], check=True)


if __name__ == "__main__":
    main()
