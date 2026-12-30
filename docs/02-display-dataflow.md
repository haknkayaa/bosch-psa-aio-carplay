# 02 — CarPlay display-size data flow

The CarPlay display size is **not a compiled constant**. It is a per-device-category
**layer parameter** resolved at runtime. Full citations: [../evidence/CITATIONS.md](../evidence/CITATIONS.md).
Machine-readable table: [../data/display_dataflow.csv](../data/display_dataflow.csv).
Diagram: [../diagrams/display_callgraph.svg](../diagrams/display_callgraph.svg).

## The chain (confirmed from function bodies)

| # | Component | Symbol | File:line | What it does |
|---|-----------|--------|-----------|--------------|
| 1 | HMI | `vHandleDeviceDetails` | ConnectionClientHandler.cpp:703 | On device connect; if Apple → ↓ |
| 2 | HMI | `vSetAppleDisplayAttributes` | :965 | Builds DiPo layer **800×480** |
| 3 | HMI→SPI | `sendSetDisplayAttributesStart` | :1036 | FI message to SPI |
| 4 | SPI | `vOnMSSetDisplayAttributes` | spi_tclService.cpp:4483 | Reads HMI `u16LayerWidth/Height` → `vSetDispAttr` (**override**) |
| 5 | SPI | `vSetDispAttr` | spi_tclCmdInterface.cpp:1580 | Stores + recomputes DiPo video config |
| 6 | SPI | `vGetVideoConfigData` | spi_tclDynamicConfigurationBase.cpp:944 | Selects the DIPO layer |
| 7 | SPI | `vGetDisplayLayerAttributeData` | :780 | `u32ProjScreen_Width = u16LayerWidth` |
| 8 | SPI | `vSetVideoConfigInfo` | spi_tclDiPOControlAdapterImpl.cpp:1068 | `m_rDiPODisplayAttr.u32Width = u32ProjScreen_Width` |
| 9 | SPI→Apple | `m_rDiPODisplayAttr` | :1069 | Resolution reported to Apple over iAP2 at session start |

## Priority order (proven, not inferred from comments)

1. **HMI SetDisplayAttributes (runtime)** — the HMI sends per-layer sizes on connect,
   and `vOnMSSetDisplayAttributes` copies them in and calls `vSetDispAttr`, overwriting
   whatever was seeded at boot.
2. **Datapool persistent record (boot)** — `bReadScreenAttributes` seeds
   `m_rDisplayAttributes` from a binary datapool at startup.
3. **Compiled default 800×480** — `vSetDefaultDisplayAttributes` if the datapool is
   empty/invalid; it sets every layer's `LayerWidth = ScreenWidth`.

A source comment says *"If HMI sets the value / else default is used"*; the bodies
above confirm it independently of the comment.

## Why the car shows a centered 800×480

- In the **INF4CV** HMI, `vSetAppleDisplayAttributes` hard-codes the DiPo layer at
  **800×480**. On the INF4CV panel `ScreenWidth = 800`, so 800 == full width.
- On a **1280-wide** panel, the same 800 value produces a **centered** CarPlay with
  HMI bands on either side — matching the measured behaviour of the MyCitroën Play car.
- **This is a strong inference, not a confirmed fact for the AIO**, because the AIO's
  own HMI source is not public (see [06](06-source-boundary-psa-aio.md)). The INF4CV
  code shows the *mechanism*; it does not prove the AIO uses the same literal value.

## "Config" ≠ an editable text file

The size lives either in the HMI's compiled `vSetAppleDisplayAttributes` or in the
**binary datapool** (`dp_tFiScreenAttr`, written at EOL) — not in a human-readable
`.cfg`. The `.cfg` files in the tree (e.g. `spi_tclDiPOContext.cfg`) only hold
CarPlay's resource/priority rules (when it may take/borrow the screen), **not** the
pixel size.
