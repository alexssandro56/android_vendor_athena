#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
"""Write the OTA entry the Updater reads for an ATHENA build.

Run from the top of the tree after `m athena` (or `m bacon`):

    python3 vendor/athena/tools/athena-ota-json.py onyx \\
        <URL where the zip is uploaded>

It reads out/target/product/<device>/ for the newest ATHENA-*.zip and its build.prop, and
prints <device>.json. Commit that file as <device>.json on branch athena-17 of
AthenaOs-onyx/Ota: the Updater fetches
https://raw.githubusercontent.com/AthenaOs-onyx/Ota/athena-17/<device>.json.
The URL is where the zip is uploaded (a GitHub release, for example), named as the zip.
"""

import glob
import hashlib
import json
import os
import sys


def props(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                out[key] = value
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    device, url = sys.argv[1], sys.argv[2]
    product = os.path.join("out", "target", "product", device)

    zips = sorted(glob.glob(os.path.join(product, "ATHENA-*.zip")), key=os.path.getmtime)
    if not zips:
        sys.exit(f"no ATHENA-*.zip in {product}: build with `m athena` first")
    zip_path = zips[-1]

    build = {}
    for name in ("system/build.prop", "system/system/build.prop", "product/etc/build.prop"):
        path = os.path.join(product, name)
        if os.path.exists(path):
            build.update(props(path))

    sha = hashlib.sha256()
    with open(zip_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            sha.update(chunk)

    entry = {
        "datetime": int(build["ro.build.date.utc"]),
        "filename": os.path.basename(zip_path),
        "id": sha.hexdigest(),
        "romtype": build.get("ro.lineage.releasetype", "UNOFFICIAL"),
        "size": os.path.getsize(zip_path),
        "url": url,
        "version": build["ro.lineage.build.version"],
    }
    print(json.dumps({"response": [entry]}, indent=2))


if __name__ == "__main__":
    main()
