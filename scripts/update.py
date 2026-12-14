#!/usr/bin/env python3
"""Refresh VPN Gate JP+KR pool. On any failure, old YAML files are kept.

1. Clone erick-hj010/vpngate-auto-sub (or reuse ./vpngate-auto-sub).
2. Try the official VPN Gate list via build_clash.py.
3. If that fails, use the public mirror snapshot and verify its SHA-256
   against the mirror manifest before use.
4. Only replace vpngate-jp-kr.yaml / vpngate-jp-kr-provider.yaml after a
   successful generation containing both JP and KR nodes.
"""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "vpngate-auto-sub"
FULL = ROOT / "vpngate-jp-kr.yaml"
PROVIDER = ROOT / "vpngate-jp-kr-provider.yaml"
TMP_FULL = ROOT / "vpngate-jp-kr.yaml.new"
CSV = ROOT / "vpngate.csv"


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, **kw)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def ensure_skill():
    if (SKILL_DIR / "scripts" / "build_clash.py").exists():
        return
    r = run(["git", "clone", "--depth", "1",
             "https://github.com/erick-hj010/vpngate-auto-sub.git",
             str(SKILL_DIR)])
    if r.returncode != 0:
        sys.exit("failed to clone vpngate-auto-sub; old config kept")


def build(extra_args):
    return run([sys.executable, str(SKILL_DIR / "scripts" / "build_clash.py"),
                "--country", "JP,KR", "--tcp-only", "--no-ur",
                "--out", str(TMP_FULL)] + extra_args)


def build_via_mirror():
    manifest = json.loads(fetch(
        "https://raw.githubusercontent.com/GeorgeXie2333/"
        "vpngate-list-mirror/main/latest.json"))
    commit = manifest["data_commit"]
    expected = manifest["files"]["data/vpngate.csv"]["sha256"]
    data = fetch("https://cdn.jsdelivr.net/gh/GeorgeXie2333/"
                 f"vpngate-list-mirror@{commit}/data/vpngate.csv")
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        sys.exit(f"mirror hash mismatch {actual} != {expected}; old config kept")
    CSV.write_bytes(data)
    print(f"mirror snapshot fetched_at={manifest.get('fetched_at')} "
          f"servers={manifest.get('server_count')} sha256 ok")
    return build(["--csv", str(CSV)])


def main():
    ensure_skill()
    r = build([])
    if r.returncode != 0:
        print("official list fetch failed, trying mirror snapshot")
        r = build_via_mirror()
    if r.returncode != 0 or not TMP_FULL.exists():
        sys.exit("generation failed; old config kept")

    text = TMP_FULL.read_text()
    names = re.findall(r'  - name: "((?:JP|KR)-[^"]+)"', text)
    jp = [n for n in names if n.startswith("JP-")]
    kr = [n for n in names if n.startswith("KR-")]
    if not jp or not kr:
        TMP_FULL.unlink(missing_ok=True)
        sys.exit(f"incomplete pool JP={len(jp)} KR={len(kr)}; old config kept")

    m = re.search(r"\nproxies:\n(.*?)\nproxy-groups:", text, re.S)
    if not m:
        TMP_FULL.unlink(missing_ok=True)
        sys.exit("proxies section not found; old config kept")
    provider_text = ("# VPN Gate JP+KR provider (auto-updated, do not edit)\n"
                     "proxies:\n" + m.group(1).rstrip() + "\n")

    TMP_FULL.replace(FULL)
    PROVIDER.write_text(provider_text)
    CSV.unlink(missing_ok=True)
    print(f"updated: JP={len(jp)} KR={len(kr)} total={len(names)}")


if __name__ == "__main__":
    main()
