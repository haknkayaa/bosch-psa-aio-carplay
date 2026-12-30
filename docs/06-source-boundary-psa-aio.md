# 06 — Source boundary: what is (and isn't) PSA AIO

This is the single most important caveat in the project.

## What the public source actually is

All of the CarPlay/HMI evidence here comes from the Bosch **"G3"** automotive HMI
tree, specifically:

- `ai_spi` — the Smartphone Integration middleware (projects: **G3G, INF4CV, RNAIVI**).
- `ai_inf4cv_hmi` — the HMI application layer (product: **INF4CV only**).

**INF4CV is the Nissan unit. RNAIVI is Renault-Nissan AIVI.** There is **no PSA AIO
project** in this tree.

## What we searched for and did not find

Searched (grep over the tree + web): `PSAAIO`, `PSAAIO2`, `AIO_2021_W1`,
`AppHmi_SPI` (PSA variant), `ai_psa_hmi`, `ai_psarcc_hmi`, `PSARCC30`,
`PSAAIO_B_SAMPLE_TEST`, etc.

- The HMI/SPI source tree contains **no `PSAAIO` string** anywhere.
- The only place "PSA AIO" appears in anything we examined is a **u-boot build tag**
  in a *separate* bootloader repo: `BASE_RFS_20.2S2021.48_PSAAIO_B_SAMPLE_TEST`.
- The official OSS portals (opel.com, peugeot.com, DS) publish source for **RCC
  (Connected Radio), NAC (Connected Navigation), and ATB (telematics)** — all
  **Continental** units. **AIO is not listed.** (The Opel OSS page returned HTTP 403
  to automated fetch and could not be read directly; conclusion is from search
  snippets and the Peugeot/DS parallels.)
- The active PSA/Stellantis reverse-engineering community (rooting tools, firmware
  RE repos) targets **NAC / Continental OVIP**, **not** the Bosch AIO.

## Consequence

- Everything labelled "the car does X" at the code level is an **inference** from
  INF4CV, not a confirmed fact about the AIO.
- Community NAC tooling (e.g. ESP32 rooting of NAC) does **not** apply to this Bosch unit.
- AIO-specific certainty can only come from the **AIO binary itself** (static analysis
  with a tool like Ghidra) or the AIO datapool — both outside the scope of
  public-source research.

## Evidence-level convention used throughout

- **CONFIRMED** — verified in a function body in the public source.
- **STRONG INFERENCE** — indirect but consistent across sources.
- **HYPOTHESIS** — plausible, not verified.
- **UNKNOWN** — no evidence found; explicitly marked as such.
