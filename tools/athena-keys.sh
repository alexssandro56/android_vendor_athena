#!/bin/bash
#
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
# Create the keys ATHENA builds are signed with (release-keys), in
# vendor/lineage-priv/keys/, which vendor/lineage/config/common.mk includes.
# Run once from the top of the tree, on your own machine:
#
#   vendor/athena/tools/athena-keys.sh "/C=BR/ST=State/L=City/O=ATHENA/OU=ATHENA/CN=ATHENA"
#
# KEEP THESE KEYS PRIVATE AND BACKED UP. Never commit them to a public repo.
# Anyone with them can sign a build your phone accepts; without them you can
# no longer ship updates that install over your own builds (a new key needs a
# clean flash). The keys have no password, so the build can use them.

set -euo pipefail

if [ ! -x development/tools/make_key ]; then
    echo "Run this from the top of the Android tree (development/tools/make_key not found)." >&2
    exit 1
fi

subject=${1:-}
if [ -z "$subject" ]; then
    echo "usage: $0 \"/C=BR/ST=State/L=City/O=ATHENA/OU=ATHENA/CN=ATHENA\"" >&2
    exit 1
fi

keys=vendor/lineage-priv/keys
if [ -e "$keys/releasekey.pk8" ]; then
    echo "$keys already has keys: not overwriting them." >&2
    exit 1
fi
mkdir -p "$keys"

# The certificates LineageOS signs with (its "Signing builds" guide)
for cert in bluetooth cyngn-app media networkstack nfc platform releasekey sdk_sandbox shared testcert testkey verity; do
    echo "== $cert"
    # make_key asks for a password twice: an empty one
    printf '\n\n' | development/tools/make_key "$keys/$cert" "$subject" || true
    [ -e "$keys/$cert.pk8" ] || { echo "failed to make $cert" >&2; exit 1; }
done

cat > "$keys/keys.mk" <<'EOF'
PRODUCT_DEFAULT_DEV_CERTIFICATE := vendor/lineage-priv/keys/releasekey
EOF

cat > "$keys/BUILD.bazel" <<'EOF'
filegroup(
    name = "android_certificate_directory",
    srcs = glob([
        "*.pk8",
        "*.pem",
    ]),
    visibility = ["//visibility:public"],
)
EOF

chmod 600 "$keys"/*.pk8
echo
echo "Keys are in $keys. Back up that directory somewhere safe and private."
echo "Builds from now on are signed with them (release-keys)."
