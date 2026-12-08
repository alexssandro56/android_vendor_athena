#
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
# ATHENA's shortcuts, sourced by build/envsetup.sh:
#
#   athena onyx              lunch athena_onyx-<release>-userdebug
#   athena onyx user         ... with another build variant
#   athena-build onyx        the same, then m athena (the flashable zip)
#
# <release> is the Android release this tree builds (vendor/lineage/vars/aosp_target_release,
# cp2a: Android 17), so the right one is always used.

function athena()
{
    local device=$1
    local variant=${2:-userdebug}
    if [ -z "$device" ]; then
        echo "usage: athena <device> [user|userdebug|eng]" >&2
        return 1
    fi
    source "${ANDROID_BUILD_TOP:-.}/vendor/lineage/vars/aosp_target_release"
    lunch "athena_${device}-${aosp_target_release}-${variant}"
}

function athena-build()
{
    athena "$@" && m athena
}
