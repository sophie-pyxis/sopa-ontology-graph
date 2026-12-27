#!/usr/bin/env python3
"""Optional: add the official AWS Architecture Icons to your own copy (aws/* in kb_icons and in diagrams).

    python3 scripts/fetch_aws_icons.py                 find the current package on aws.amazon.com, say its size, ask, download
    python3 scripts/fetch_aws_icons.py --yes           the same, without asking
    python3 scripts/fetch_aws_icons.py --dry-run       only say which file it would download
    python3 scripts/fetch_aws_icons.py --zip FILE      use a package you downloaded yourself

The icons belong to AWS and are not part of this repository. They are written to ~/.sopa/icons/aws.json, on this machine only.
Read the terms first: https://aws.amazon.com/architecture/icons/ . Standard library only."""
import argparse
import io
import json
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
import house  # noqa: E402

PAGE = "https://aws.amazon.com/architecture/icons/"
HOSTS = ("d1.awsstatic.com", "aws.amazon.com")
MAX_BYTES = 200_000_000
LICENCE = "AWS-owned; published by AWS for architecture diagrams: use unmodified, with the product name next to the icon"
# our id -> the name AWS gives the file, without prefixes, separators and size
WANTED = {
    "s3": "SimpleStorageService", "rds": "RDS", "aurora": "Aurora", "secrets-manager": "SecretsManager", "iam": "IdentityandAccessManagement",
    "vpc": "VirtualPrivateCloud", "privatelink": "PrivateLink", "cloudwatch": "CloudWatch", "lambda": "Lambda", "ec2": "EC2", "kms": "KeyManagementService",
    "route53": "Route53", "msk": "ManagedStreamingforApacheKafka", "opensearch": "OpenSearchService", "dms": "DatabaseMigrationService", "glue": "Glue",
    "athena": "Athena", "cloudtrail": "CloudTrail", "organizations": "Organizations", "systems-manager": "SystemsManager", "sqs": "SimpleQueueService",
    "sns": "SimpleNotificationService", "eventbridge": "EventBridge", "step-functions": "StepFunctions", "direct-connect": "DirectConnect",
    "transit-gateway": "TransitGateway", "nat-gateway": "VPCNATGateway", "bedrock": "Bedrock", "cloudformation": "CloudFormation", "account": "AWSAccount",
    "region": "Region", "cloud": "AWSCloud", "cloud-logo": "AWSCloudlogo",
}


def plain(name: str) -> str:
    """Arch_Amazon-Simple-Storage-Service_64.svg -> simplestorageservice"""
    s = re.sub(r"\.svg$", "", name, flags=re.I)
    s = re.sub(r"^(Arch-Category|Arch|Res)_", "", s)
    s = re.sub(r"_(16|32|48|64)(_(Light|Dark))?$|_(Light|Dark)$", "", s)
    s = re.sub(r"[^A-Za-z0-9]", "", s)
    return s.lower()


def package_url() -> str:
    with urllib.request.urlopen(urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0 (icon fetch script)"}), timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    links = [urllib.parse.urljoin(PAGE, x) for x in re.findall(r"""["']([^"']+?\.zip)["']""", page)]
    good = [x for x in links if urllib.parse.urlparse(x).scheme == "https" and urllib.parse.urlparse(x).hostname in HOSTS and re.search(r"icon", x, re.I)]
    if not good:
        sys.exit(f"No icon package found on {PAGE}. Download it there yourself, then run this script with --zip FILE.")
    return good[0]


def read_kit(data: bytes, src: str) -> dict:
    kit, best = {}, {}
    targets = {}
    for ours, theirs in WANTED.items():
        t = theirs.lower()
        for form in {t, "amazon" + t, "aws" + t}:
            targets[form] = ours
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            name = info.filename.rsplit("/", 1)[-1]
            if "__MACOSX" in info.filename or not name.lower().endswith(".svg") or info.file_size > 500_000:
                continue
            ours = targets.get(plain(name))
            if not ours:
                continue
            rank = (0 if "_64" in name or "/64/" in info.filename else 1 if "_48" in name else 2, "Dark" in name, info.filename)
            if ours not in best or rank < best[ours][0]:
                best[ours] = (rank, info)
        for ours, (_, info) in sorted(best.items()):
            svg = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<!DOCTYPE.*?>|<title>.*?</title>", "", z.read(info).decode("utf-8", "replace"), flags=re.S).strip()
            if re.search(r"<script|\son\w+=|javascript:", svg, re.I):
                continue
            kit[f"aws/{ours}"] = {"title": WANTED[ours], "src": src, "license": LICENCE, "svg": svg}
    return kit


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zip")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.zip:
        data, src = Path(a.zip).read_bytes(), f"AWS Architecture Icons, {Path(a.zip).name}"
    else:
        url = package_url()
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            size = int(r.headers.get("Content-Length") or 0)
        print(f"Package: {url}\nSize: {size / 1e6:.1f} MB\nTerms: {PAGE}")
        if a.dry_run:
            return 0
        if not a.yes and input("Download it? [y/N] ").strip().lower() != "y":
            print("Nothing was downloaded.")
            return 1
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            sys.exit("The package is larger than expected: stopped.")
        src = "AWS Architecture Icons, " + url.rsplit("/", 1)[-1]
    kit = read_kit(data, src)
    if not kit:
        sys.exit("No known icon in that package: nothing was written.")
    out = house.data_dir() / "icons/aws.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(kit, ensure_ascii=False), encoding="utf-8")
    missing = sorted(set(WANTED) - {k[4:] for k in kit})
    print(f"{len(kit)} of {len(WANTED)} icons written to {out}" + (f". Not found: {', '.join(missing)}" if missing else "") + "\nRestart your client.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
