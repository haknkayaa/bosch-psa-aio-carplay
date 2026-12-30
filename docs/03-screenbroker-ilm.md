# 03 — ScreenBroker and GENIVI ILM

The compositor is the GENIVI **Layer Manager (ILM)**, accessed through
`ai_hmi_base/.../ScreenBroker/src/ScreenBrokerPlugins/Shared/IlmAccessor.cpp`.
Diagram: [../diagrams/hmi_layer_architecture.svg](../diagrams/hmi_layer_architecture.svg).

## Source rectangle vs destination rectangle (independent)

`IlmAccessor` wraps two **independent** rectangles per surface/layer:

| ILM call | File:line | Meaning |
|----------|-----------|---------|
| `ilm_surfaceSetSourceRectangle` | IlmAccessor.cpp:308 | **SOURCE**: crop from the content buffer — "what to take" |
| `ilm_surfaceSetDestinationRectangle` | IlmAccessor.cpp:375 | **DESTINATION**: placement + scaling on the panel — "where to put it" |
| `ilm_layerSetSourceRectangle` | :1481 | layer-level source |
| `ilm_layerSetDestinationRectangle` | :1525 | layer-level destination |
| `ilm_surfaceSetVisibility` / `ilm_layerSetVisibility` | :712 / :1561 | visibility |

**Consequence:** the resolution CarPlay produces (source) and the rectangle it is
placed into (destination) are set by different APIs; the compositor scales source
to destination. They are **independent**. This is the technical basis for the
stretch / crop / native differences shown by the simulator — see
[04-touch-input.md](04-touch-input.md) and `simulator/`.

## Layer / surface identity

CarPlay (DiPo) and Android Auto share a fixed set of IDs, **hard-coded in the HMI**:

- `VideoLayerID = 3502`, `VideoSurfaceID = 59`
- `TouchLayerID = 3503`, `TouchSurfaceID = 80`

(`ConnectionClientHandler.cpp:1011-1014`.) These IDs travel HMI → SPI inside
`trDisplayLayerAttributes` (`spi_tclService.cpp:4508-4511`), and `vEnableSPILayers()`
(`ConnectionClientHandler.cpp:1117`) toggles their visibility via ILM.

## Separate surfaces for HMI chrome

The HMI side menus / status bar are drawn on **separate** layers/surfaces from the
CarPlay video surface. That is why the "side bands" can exist independently of the
CarPlay content, and why a full-width layout would require re-placing or hiding those
HMI surfaces — not just enlarging the CarPlay rectangle.
