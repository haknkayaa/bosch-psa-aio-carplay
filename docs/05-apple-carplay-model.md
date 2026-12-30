# 05 — Apple CarPlay display model

From Apple's public documentation (Human Interface Guidelines — CarPlay; CarPlay
Developer Guide, Oct 2026).

## Documented standard sizes

| Size | Aspect | Note |
|------|--------|------|
| **800×480** | 5:3 (1.67) | Standard — **matches this car's CarPlay area** |
| 960×540 | 16:9 | Standard |
| 1280×720 | 16:9 | Standard |
| 1920×720 | 8:3 (2.67) | Widescreen standard |
| 748×456 | — | Minimum |
| 900×1200 | — | Portrait example |

Apple also states CarPlay supports landscape and portrait, scales 2×–3× by density,
and supports "extra-wide" screens; it recommends supporting **dynamic screen
resizing** so people can switch layouts.

## Why this matters here

- The car's CarPlay area is **800×480 — exactly an Apple standard size**. So the
  MyCitroën Play unit choosing 800×480 is plausibly a deliberate "target a standard
  CarPlay size" decision, not merely a leftover default.
- **1280×480 is *not* one of Apple's named standard sizes** (it would be an 8:3 wide
  at lower resolution; Apple's 8:3 standard is 1920×720). A native 1280×480 CarPlay is
  *technically* reachable via Apple's "extra-wide + scaling" support — and the
  Drive-Plus-style wide layout on these cars appears to do something close to it — but
  it is not a documented standard resolution.
- **1280×420 (~3.05:1)** is further from any standard and would be unusual.

## Reframing the full-screen question

The useful question is therefore **not** "flip one 800→1280 byte", but **"which
Apple-supported display configuration does the product target, and does the whole
chain (HMI size decision → datapool/screen value → DiPo/iAP2 report → ILM 1:1
placement → touch normalization → HMI surface layout) carry a wide configuration
consistently?"** See [07-findings-and-open-questions.md](07-findings-and-open-questions.md).
