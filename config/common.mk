#
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
# ATHENA product config. A device inherits it after its Lineage product:
#
#   $(call inherit-product, device/<vendor>/<device>/lineage_<device>.mk)
#   $(call inherit-product, vendor/athena/config/common.mk)
#   PRODUCT_NAME := athena_<device>
#
# vendor/lineage (the ZeroOne fork) stays the build base; this adds ATHENA.

ATHENA_VENDOR := vendor/athena

$(call inherit-product, $(ATHENA_VENDOR)/config/version.mk)

PRODUCT_PACKAGE_OVERLAYS += $(ATHENA_VENDOR)/overlay/common

# ATHENA's name in place of ZeroOne's (Settings, ZeroOne Hub, LineageParts, lineage-sdk),
# made by tools/gen_athena_branding.py. It has to come before vendor/lineage's overlays,
# which already rename LineageOS to ZeroOne, so the device's product makefile lists it
# itself, before inheriting anything (its own overlays win over inherited ones):
#
#   PRODUCT_PACKAGE_OVERLAYS += vendor/athena/overlay/branding
#
# Devices also set ZEROONE_BOOTANIMATION_STYLES := (empty): ZeroOne Hub's extra boot
# animation styles carry ZeroOne's logo; ATHENA's own animation replaces the default one.

# ATHENA apps
PRODUCT_PACKAGES += \
    AthenaCenter

# ATHENA look: default wallpaper. The boot animations in bootanimation/ are
# picked up by vendor/lineage's bootanimation/zeroone/Android.mk in place of
# ZeroOne's (keep ZEROONE_BOOTANIMATION at its default, true).
PRODUCT_PACKAGES += \
    AthenaFrameworkOverlay

# From Infinity X: needs nothing from Infinity's framework
PRODUCT_PACKAGES += \
    OmniStyle

# Weather (OmniJaws, Infinity X) and Lunaris's OptimizationEngine. Both need
# frameworks/base changes (AthenaOs-onyx/android_frameworks_base#3).
ifeq ($(ATHENA_INCLUDE_WEATHER),true)
PRODUCT_PACKAGES += \
    OmniJaws
endif
ifeq ($(ATHENA_INCLUDE_OPTIMIZER),true)
PRODUCT_PACKAGES += \
    OptimizationEngine
endif

# QuickLook (Infinity X's AxQuickLook): OmniJawsClient is in frameworks/base,
# ax_compose in vendor/cloax, ax_platform_hooks in sdk/.
ifeq ($(ATHENA_INCLUDE_QUICKLOOK),true)
PRODUCT_PACKAGES += \
    AxQuickLook
endif

# From Infinity X: needs snippets/athena-infinity.xml in the manifest and
# Infinity's framework changes ported into your frameworks/base fork.
ifeq ($(ATHENA_INCLUDE_INFINITY),true)
PRODUCT_PACKAGES += \
    AxThemeStore
include packages/overlays/Themes/themes.mk
endif

# Pentas (Yasvara's game sidebar, AOSPA ShadeDark's version). Needs
# snippets/athena-pentas.xml in the manifest and GameSpace in frameworks/base;
# devices set TARGET_INCLUDE_PENTAS := true and include
# packages/apps/Pentas/sepolicy/sepolicy.mk from BoardConfig.
ifeq ($(ATHENA_INCLUDE_LOCKSTYLES),true)
# Lunaris's lock screen clock styles; needs the LockStyles changes in frameworks/base
# and snippets/athena-lockstyles.xml in the manifest (LockStyles app, TensorFlow Lite JNI).
PRODUCT_PACKAGES += \
    LunarisLockStyles
endif

ifeq ($(TARGET_INCLUDE_PENTAS),true)
PRODUCT_PACKAGES += \
    Pentas
endif

# From Lunaris (16.2): call recording (BCR), an on-device log reader (Matlog) and
# extra Bluetooth headset settings (BtHelper). They need snippets/athena-lunaris.xml
# in the manifest (each is skipped while its project is missing); BtHelper links
# sdk/hiddenapibypass.
ifeq ($(ATHENA_INCLUDE_BCR),true)
$(call inherit-product-if-exists, vendor/bcr/bcr.mk)
endif
ifeq ($(ATHENA_INCLUDE_MATLOG),true)
ifneq ($(wildcard packages/apps/Matlog/Android.bp),)
PRODUCT_PACKAGES += \
    MatLog
endif
endif
ifeq ($(ATHENA_INCLUDE_BTHELPER),true)
ifneq ($(wildcard packages/apps/BtHelper/Android.bp),)
PRODUCT_PACKAGES += \
    BtHelper
endif
endif
