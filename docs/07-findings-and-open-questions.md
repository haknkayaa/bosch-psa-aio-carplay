# 07 — Findings, corrections, and open questions

## Confirmed findings (from public source)

1. **CarPlay size is data-driven, not a compiled constant.** It flows HMI →
   SPI → DiPo adapter → iAP2, with priority HMI > datapool > compiled default.
   ([02](02-display-dataflow.md))
2. **The HMI decides the size on connect**, before the session renders
   (`vHandleDeviceDetails` → `vSetAppleDisplayAttributes`). ([02](02-display-dataflow.md))
3. **In INF4CV the DiPo layer is hard-coded to 800×480.** On an 800-wide panel that
   is full width; on a 1280-wide panel the same value is centered. ([02](02-display-dataflow.md))
4. **Compositor source and destination rectangles are independent** (ILM). Resolution
   and placement are separate concerns. ([03](03-screenbroker-ilm.md))
5. **Only a single "Primary" display configuration** is reported to Apple. No
   `ViewArea` / `SafeArea` / dynamic multi-area concepts exist in the DiPo glue.
   ([03](03-screenbroker-ilm.md), [05](05-apple-carplay-model.md))
6. **The DiPo touch transform uses integer division**, collapsing in-range touches to
   x=0 in the published source. Verified by unit test. ([04](04-touch-input.md))
7. **No PSA AIO HMI/SPI source is public.** All evidence is INF4CV/Nissan. The public
   PSA RE scene is NAC/Continental, a different unit. ([06](06-source-boundary-psa-aio.md))
8. **800×480 is an Apple standard CarPlay size; 1280×480 is not.** ([05](05-apple-carplay-model.md))

## Corrections to earlier drafts of this research

- **"Dynamic resize is commented out / inactive" was wrong.** The call
  `poVideo->vSetScreenAttr(...)` (`spi_tclCmdInterface.cpp:1596`) is **active**.
  Following it to the end, though, `vSetVideoConfigInfo` **only writes member
  variables** — it does not re-apply a new size to a *running* iAP2 session. So the
  corrected statement is: *the active path stores the config; the stored value is
  applied at the next session/connection; no live mid-session resize was found.*
  ([../evidence/CITATIONS.md](../evidence/CITATIONS.md) §D)
- **Assuming NAC community tooling could apply to the AIO was wrong** — AIO is Bosch,
  NAC is Continental.

## What native full-width CarPlay would require (model)

Native (un-stretched) full-width CarPlay is not one value; the whole chain must carry a
wide configuration **together**:

1. HMI `vSetAppleDisplayAttributes` sets the DiPo layer to the full panel width.
2. The screen/datapool value carries that width into `ProjScreen_Width`.
3. The DiPo adapter reports the wide size to Apple over iAP2 (so CarPlay *produces* a
   wide image — otherwise it produces 800 and the compositor stretches it).
4. ILM places the DiPo surface at full width with a 1:1 source→destination mapping.
5. `vSetTouchProperty` is updated to the new resolution (or touch misaligns).
6. HMI side-menu surfaces are re-placed or hidden.

Stretching 800→1280 at the compositor is **not** the goal (it distorts — see the
simulator's scenario B). The goal is CarPlay producing a wide image, which depends on
the reported display configuration being a wide, Apple-supported one.

## Open questions (good places to continue)

- **AIO-specific**: where does the AIO HMI set the DiPo layer width, and to what value?
  Only answerable from the **AIO binary** (e.g. Ghidra) or the AIO datapool — not from
  public source. ([06](06-source-boundary-psa-aio.md))
- **Does Drive Plus render a genuinely wide CarPlay** (native) or a stretched one?
  Needs measurement on a Drive Plus car.
- **Is the integer-division touch defect present in the shipped binary**, or patched?
- **Is there any sanctioned path** (dealer tool coding / official update) that changes
  the CarPlay display configuration on this unit? Not found; **unknown**.

## Explicitly out of scope

Defeating code signing, secure boot, or the encrypted/hash-chained update manifest;
extracting keys; or modifying a vehicle. The update package integrity model (S/MIME
signed manifest, per-unit encryption, SHA-256 hash chain) means a modified package is
rejected, and this project does not attempt to work around that.
