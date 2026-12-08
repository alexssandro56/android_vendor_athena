# sdk

Libraries other ROM projects publish and ATHENA's apps need, kept as they came:

| Module | From | License |
|---|---|---|
| `ax_platform_hooks` | [Lunaris-AOSP/axion-sdk](https://github.com/Lunaris-AOSP/axion-sdk) `16.2` (`ae836d3`), by AxionOS | Apache-2.0 |

`ax_platform_hooks` is the client AxQuickLook uses to read alarm, Wi-Fi and Bluetooth state from
SystemUI (`com.android.systemui.action.AX_PLATFORM`). Without that service in SystemUI the client
simply gets no data.
