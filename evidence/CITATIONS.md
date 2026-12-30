# Source citations

Every claim in this repository is anchored to a file path and line number in the
**publicly distributed Bosch "G3" automotive HMI source tree** (the GENIVI-based
`ai_*` components that ship inside Nissan/Renault "INF4CV / AIVI" open-source
releases). This repo does **not** redistribute that source. The short snippets
below are quoted for commentary and verification only, and are trimmed to a few
lines. Developer names that appeared in original comment headers have been removed.

Line numbers are from the tree we examined and may drift between OSS releases;
match by symbol name if a line does not line up with your copy.

> **Scope boundary.** All of these paths are in the `ai_spi` (Smartphone
> Integration) and `ai_inf4cv_hmi` (Nissan INF4CV) projects. **No PSA AIO HMI/SPI
> project exists in any public source we could find.** See `docs/06-source-boundary-psa-aio.md`.

---

## A. CarPlay (DiPo) size data flow

**A1 — HMI builds the DiPo layer at 800x480 and sends it**
`ai_inf4cv_hmi/.../AppHmi_SPI/App/Core/ConnectionClientHandler/ConnectionClientHandler.cpp`
`vSetAppleDisplayAttributes()` ~L965, the Apple branch:
```
/*DeviceCategory*/ ... DEV_TYPE_DIPO,
/*LayerWidth*/     800,
/*LayerHeight*/    480,
...
_smartphoneFIProxy->sendSetDisplayAttributesStart(*this, l_DisplayAttributes); // ~L1036
```
Trigger: `vHandleDeviceDetails()` ~L703 → on Apple device connect → `vSetAppleDisplayAttributes()`.

**A2 — SPI service receives it and overrides the stored config**
`ai_spi/components/framework/CCX/src/spi_tclService.cpp` `vOnMSSetDisplayAttributes()` ~L4483:
```
rDispLayerAttr.u16LayerWidth  = oDispLayerAttr.u16LayerWidth;   // ~L4511
rDispLayerAttr.u16LayerHeight = oDispLayerAttr.u16LayerHeight;
...
m_poSpiCmdIntf->vSetDispAttr(rDispAttr);
```

**A3 — projection size = layer size**
`ai_spi/.../DynamicConfiguration/src/spi_tclDynamicConfigurationBase.cpp`
`vGetDisplayLayerAttributeData()` ~L780:
```
rVideoConfigData.u32ProjScreen_Width  = corfrDispLayerAttr.u16LayerWidth;
rVideoConfigData.u32ProjScreen_Height = corfrDispLayerAttr.u16LayerHeight;
//If HMI sets the value ... //If HMI doesn't set the value, then Default value is used
```

**A4 — the value reported to Apple**
`ai_spi/.../DiPo/AdapterPlugins/src/spi_tclDiPOControlAdapterImpl.cpp` `vSetVideoConfigInfo()` ~L1068:
```
m_rDiPODisplayAttr.u32Width  = rVideoConfigData.u32ProjScreen_Width;
m_rDiPODisplayAttr.u32Height = rVideoConfigData.u32ProjScreen_Height;
```

**A5 — compiled fallback default (datapool empty)**
`ai_spi/components/projects/INF4CV/ConfigReader/src/spi_tclDynamicConfiguration.cpp`:
```
static const t_U16 scou16Width_8Inch  = 800;   // ~L44
static const t_U16 scou16Height_8Inch = 480;   // ~L45
// vSetDefaultDisplayAttributes(): u16LayerWidth = u16ScreenWidth; (all layers) ~L231
```

**A6 — persistent datapool holds per-layer size**
`ai_spi/.../DynamicConfiguration/Datapool/src/Datapool.cpp` `bReadScreenAttributes()` ~L496 and
`bWriteScreenAttributes()` ~L440 read/write per-layer `u16LayerWidth` into a binary datapool
(`dp_tFiScreenAttr`). Default written at "Virgin"/end-of-line.

---

## B. Compositor (ScreenBroker / GENIVI ILM)

`ai_hmi_base/.../ScreenBroker/src/ScreenBrokerPlugins/Shared/IlmAccessor.cpp`:
```
ilm_surfaceSetSourceRectangle(surfaceId, posX, posY, width, height);       // ~L308  (crop of content)
ilm_surfaceSetDestinationRectangle(surfaceId, posX, posY, width, height);  // ~L375  (placement on panel)
ilm_layerSetDestinationRectangle(layerId, ...);                            // ~L1525
ilm_surfaceSetVisibility / ilm_layerSetVisibility                          // ~L712 / ~L1561
```
Source rectangle (content crop) and destination rectangle (placement/scaling) are **independent**.

DiPo surface/layer IDs are hard-coded in the HMI (`ConnectionClientHandler.cpp` ~L1011-1014):
`VideoLayerID=3502, VideoSurfaceID=59, TouchLayerID=3503, TouchSurfaceID=80`. `vEnableSPILayers()`
~L1117 toggles their visibility via ILM. Android Auto shares the same layers.

---

## C. Touch input transform (integer-division defect)

`ai_spi/.../DiPo/AdapterPlugins/src/spi_tclDiPOTouchInputAdapterImpl.cpp` `bSendTouchEvent()` ~L256:
```
t_Float fxCoordinate = static_cast<t_Float>(rfcorTouchCoordinates.s32XCoordinate / m_u32Width);
t_Float fyCoordinate = static_cast<t_Float>(rfcorTouchCoordinates.s32YCoordinate / m_u32Height);
t_U16 u16xCoordinate = (t_U16)(fxCoordinate * (t_Float)u16MaxSixteenBitvalue); // u16MaxSixteenBitvalue = 32767
```
Types (`ai_spi/components/generic/Common/BaseTypes.h`): `t_S32 = int32_t` (L37),
`t_U32 = uint32_t` (L61), `t_Float = float` (L147). `s32XCoordinate` is `t_S32`
(`SPITypes.h` struct `trTouchCoordinates` ~L1916). The division happens **before** the
float cast → integer division. See `tests/touch_math_test.cpp`.

`m_u32Width/m_u32Height` are set by `vSetTouchProperty()` ~L184 to the projection resolution.

---

## D. "Active" dynamic-resize path only stores (Phase-9 correction)

The call `poVideo->vSetScreenAttr(rVideoConfigData, e8DEV_TYPE_DIPO)` in
`ai_spi/.../Interface/src/spi_tclCmdInterface.cpp` `vSetDispAttr()` ~L1596 is **active**
(not commented out). Following it to the end:

```
vSetScreenAttr (spi_tclDiPoVideo.cpp ~L219)
  -> vSetScreenConfig (spi_tclDiPOCmdVideo.cpp ~L91): queues e8VIDEO_CONFIG_MESSAGE
    -> bProcessVideoConfigMsg (spi_tclDiPOStartUp.cpp ~L901)
      -> vSetVideoConfigInfo (spi_tclDiPOControlAdapterImpl.cpp ~L1062): writes m_rDiPODisplayAttr ONLY
```

`vSetVideoConfigInfo` only assigns member variables; **no call re-applies the new size to a
running iAP2/CarPlay session**. The stored values are consumed at session setup
(`spi_tclDiPOResourceMngr.cpp` `vOnSessionMsg` → `vGetPrimaryDisplayConfiguration`, single
"Primary" display). A comment near the call reads *"Currently commented updating carplay
dynamically. this needs to be tested and then released"* — treat as unvalidated, not as proof.

---

## E. Single "Primary" display configuration

`ai_spi/.../DiPo/ResourceMngr/src/spi_tclDiPOResourceMngr.cpp` ~L270 calls
`vGetPrimaryDisplayConfiguration(...)`. The published DiPo glue sends Apple **one** display
configuration (width/height/mm/dpi). No `ViewArea` / `SafeArea` / dynamic multi-area concepts
were found in the DiPo tree.
