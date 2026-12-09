# sdk

Libraries other ROM projects publish and ATHENA's apps need, kept as they came:

| Module | From | License |
|---|---|---|
| `ax_platform_hooks` | [Lunaris-AOSP/axion-sdk](https://github.com/Lunaris-AOSP/axion-sdk) `16.2` (`ae836d3`), by AxionOS | Apache-2.0 |
| `ax_blur` | the same, by rmp22 (AxionOS) | Apache-2.0 |
| `custom-sdk_org.lsposed.hiddenapibypass_hiddenapibypass` (`hiddenapibypass/`) | [LSPosed/AndroidHiddenApiBypass](https://github.com/LSPosed/AndroidHiddenApiBypass) 6.1, as [Lunaris-AOSP/vendor_extras](https://github.com/Lunaris-AOSP/vendor_extras) `16.2` ships it | Apache-2.0 |

`ax_platform_hooks` is the client AxQuickLook uses to read alarm, Wi-Fi and Bluetooth state from
SystemUI (`com.android.systemui.action.AX_PLATFORM`). Without that service in SystemUI the client
simply gets no data.

`ax_blur` is the blur library SystemUI's LockStyles port uses. It builds against the blur API
(`AxBlurCustomization`, `AxBlurRimPainter`, `BackgroundBlurDrawable` additions) that ATHENA's
frameworks/base gets with the LockStyles work; nothing pulls it in before then. It uses `ax_kt`
from vendor/cloax.
