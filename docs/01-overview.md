# 01 — System overview

## The unit

Recent Citroën C4 / C4 X (and sibling Peugeot / Opel / DS models in the same
generation) ship an infotainment head unit that Stellantis markets as
**MyCitroën Play** (no built-in navigation) or **MyCitroën Drive Plus** (with
navigation, widgets, profiles). The underlying hardware is a **Bosch "PSA AIO"
(All-In-One)** unit — a different product line from the **Continental NAC/RCC**
units that most PSA/Stellantis reverse-engineering projects target.

> **Do not conflate IVI / NAC / RCC / AIO.** NAC and RCC are Continental. AIO is
> Bosch. Tooling and firmware for NAC (e.g. community rooting tools) does **not**
> apply to the Bosch AIO. See [06-source-boundary-psa-aio.md](06-source-boundary-psa-aio.md).

Observed characteristics of the lower-trim (MyCitroën Play) unit:

- Physical panel: **~1280×480** (wide bar).
- Apple CarPlay renders in a **centered ~800×480 area**, with HMI menu columns on
  both sides (measured proportions ≈ 245 / 792 / 244 px). It is **not** full width.
- Higher-trim Drive Plus systems appear to render CarPlay across (nearly) the full
  panel width. This is a **different software family on the same hardware class**,
  not a hidden toggle.

## The software stack (as seen in public Bosch "G3" OSS)

The CarPlay display path spans three layers:

```
┌───────────────────────────────────────────────────────────────┐
│ HMI (AppHmi_SPI)   ai_inf4cv_hmi                                │
│   decides the CarPlay layer size on device connect             │
└───────────────┬───────────────────────────────────────────────┘
                │  SetDisplayAttributes (Franca/FI IPC)
┌───────────────▼───────────────────────────────────────────────┐
│ SPI middleware (Smartphone Integration)   ai_spi               │
│   stores the config, maps it to the DiPo (CarPlay) adapter,    │
│   reports a single "Primary" display to Apple over iAP2        │
└───────────────┬───────────────────────────────────────────────┘
                │  surface/layer IDs + rectangles
┌───────────────▼───────────────────────────────────────────────┐
│ Compositor (ScreenBroker + GENIVI ILM)   ai_hmi_base           │
│   places the CarPlay surface onto the physical panel           │
└───────────────────────────────────────────────────────────────┘
```

Key vocabulary:

- **DiPo** — Bosch's internal name for **Apple CarPlay** (`e8DEV_TYPE_DIPO`).
- **SPI** — Smartphone Integration (the middleware handling CarPlay, Android Auto,
  MirrorLink, mySPIN, Baidu CarLife).
- **ILM** — GENIVI Layer Manager; the Wayland-side compositor API.
- **Datapool** — a persistent binary key/value store written at end-of-line (EOL).

## What this project is

Public-source research into **where the CarPlay display size is decided** and
**what would have to change for native full-width CarPlay**. It is based only on
publicly distributed source, Apple's public documentation, and an independent
simulator. **No vehicle was modified and no firmware protection was bypassed.**

It is **not** a modding guide. The firmware is signed and encrypted (hash-chained
update manifest, per-unit keys, secure boot), and this repository does not attempt
to defeat any of that.
