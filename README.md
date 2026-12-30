# Bosch PSA AIO — CarPlay display architecture

Public-source research into **how Apple CarPlay is sized and placed on the screen**
of the **Bosch "PSA AIO" (All-In-One)** infotainment head unit used in recent
Stellantis cars (Citroën C4 / C4 X "MyCitroën Play", and sibling Peugeot / Opel / DS
models), and **what would have to change for native full-width CarPlay**.

The practical question that started it: on the lower-trim unit, CarPlay opens in a
**centered ~800×480 box** with menu columns on both sides, not full width. This repo
traces, from published source, exactly **which software components decide that**.

![measured layout](diagrams/measured_layout.png)

*The real, measured on-screen layout (≈245 / 792 / 244 px on a 1280-wide panel),
drawn as an original diagram. No vendor/press/dealer photos are included: they are
copyrighted, and the dealer listing photo we measured also shows a license plate.
If you have your own screen photo (no plate or personal data in frame), it can be
added here.*

> [!IMPORTANT]
> **Scope and ethics.** This is independent research using only (a) publicly
> distributed source code, (b) Apple's public documentation, and (c) an original
> simulator. **No vehicle was modified and no firmware protection was bypassed.**
> It is **not** a modding guide. The unit's firmware is signed and encrypted
> (per-unit keys, SHA-256 hash-chained update manifest, secure boot); this project
> does not attempt to defeat any of that. Not affiliated with or endorsed by Bosch,
> Stellantis, Citroën, Peugeot, Opel, DS, Nissan, Renault, or Apple. All trademarks
> belong to their owners.

## TL;DR

- CarPlay size is **data-driven**, not a compiled constant. It flows
  **HMI → SPI middleware → DiPo (CarPlay) adapter → iAP2**, with priority
  **HMI > datapool > compiled default**.
- In the only public HMI source (Nissan **INF4CV**), the HMI hard-codes the CarPlay
  layer at **800×480**. On an 800-wide panel that is full width; on the **1280-wide**
  AIO panel the same value shows **centered** — matching the observed car. *(strong
  inference; the AIO's own HMI source is not public — see
  [docs/06](docs/06-source-boundary-psa-aio.md).)*
- The compositor (GENIVI **ILM**) keeps **source (crop)** and **destination
  (placement)** rectangles independent, and reports **one "Primary" display** to Apple
  (no `ViewArea`/`SafeArea`/dynamic multi-area in the DiPo glue).
- **800×480 is an Apple standard CarPlay size; 1280×480 is not** — so the real question
  is which Apple-supported configuration the product targets, not "flip one byte".
- Verified defect: the published DiPo **touch transform uses integer division**, which
  collapses in-range touches to the left edge (`tests/`). *(present in the OSS drop;
  unknown whether patched in the shipped binary.)*
- **No PSA AIO HMI/SPI source is public anywhere.** All evidence is INF4CV/Nissan. The
  public PSA RE community targets **NAC/Continental**, a different unit — don't conflate.

See **[docs/07-findings-and-open-questions.md](docs/07-findings-and-open-questions.md)**
for the full list, corrections, and open questions.

## Repository layout

```
docs/            technical write-up (start here)
  01-overview.md
  02-display-dataflow.md
  03-screenbroker-ilm.md
  04-touch-input.md
  05-apple-carplay-model.md
  06-source-boundary-psa-aio.md     <- the critical caveat
  07-findings-and-open-questions.md
diagrams/        display_callgraph.svg, hmi_layer_architecture.svg, scenarios/*.png
data/            display_dataflow.csv, product_comparison.csv
evidence/        CITATIONS.md (file:line anchors + short quotes)
simulator/       carplay_layout_sim.py (independent teaching tool)
tests/           touch_math_test.cpp, test_touch_map.py
```

## Run it

```bash
# Simulator: renders scenarios A–D (centered / stretched / native-wide / wide+HMI)
python3 simulator/carplay_layout_sim.py      # needs Pillow; writes diagrams/scenarios/

# Touch-math unit test (reproduces the integer-division defect)
g++ -O0 -Wall -o tests/touch_math_test tests/touch_math_test.cpp && ./tests/touch_math_test

# Simulator boundary tests
python3 tests/test_touch_map.py
```

![scenarios](diagrams/scenarios/comparison.png)

A = 800→800 centered (this car) · B = 800→1280 stretched (distorted) ·
C = 1280→1280 native wide · D = 1280×420 with top HMI bar.

## Evidence conventions

Every claim is anchored to `file:line` in the public Bosch "G3" tree
([evidence/CITATIONS.md](evidence/CITATIONS.md)) and tagged **CONFIRMED** /
**STRONG INFERENCE** / **HYPOTHESIS** / **UNKNOWN**. This repo does **not**
redistribute the vendor source; it quotes a few lines for commentary and verification.

## How to continue (contributors welcome)

The highest-value next steps are **AIO-specific** and need things this public-source
work cannot reach:

1. **Static analysis of the AIO binary** (e.g. Ghidra) to find where the AIO HMI sets
   the DiPo layer width and to what value.
2. **Measurements on a Drive Plus car**: is its wide CarPlay native or stretched?
3. **Confirm/deny the touch integer-division defect** in a shipped binary.
4. **Any sanctioned configuration path** (official update / dealer coding) for the
   display mode — currently unknown.

Please keep the evidence-level discipline: cite `file:line`, label confidence, and
never present an inference as a confirmed fact. Issues and PRs welcome.

## Call for collaboration

**If you have ideas, corrections, or data on this, please open a GitHub issue — let's
compare notes.** This started as one person's attempt to understand a centered CarPlay
box and turned into a documented map of the display path; it is deliberately published
so others can pick it up and take it further.

Especially useful contributions:

- You own a Bosch PSA AIO car (any trim) and can **photograph/measure** the CarPlay
  layout — standard vs. Drive Plus wide. (No license plates or personal data, please.)
- You have done **static analysis of the AIO firmware binary** and can confirm where/how
  the AIO HMI sets the CarPlay layer size.
- You can **correct or sharpen** any claim here — the source-boundary caveat in
  [docs/06](docs/06-source-boundary-psa-aio.md) matters most: all current evidence is
  Nissan **INF4CV**, not the AIO's own (non-public) HMI.
- You know of a **sanctioned configuration path** (official update / dealer coding) that
  changes the display mode.

Open an issue titled with your topic, attach what you have, and tag the confidence level
you are claiming. All discussion stays within the ethics/scope note above: public-source
research only, no firmware-protection bypass, no vehicle modification.

## License

Original work in this repo (docs, diagrams, simulator, tests, data) — see
[LICENSE](LICENSE). Quoted source snippets remain under their original owner's terms;
see [evidence/CITATIONS.md](evidence/CITATIONS.md).
